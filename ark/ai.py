"""Optional AI answers from a local llama.cpp `llama-server`.

The model only sees passages that search already found, and must cite them.
Tokens are streamed so the first words appear as fast as the hardware allows.
"""
import http.client
import json
import shlex
import subprocess
import threading
import time
from urllib.parse import urlparse

from . import config

SYSTEM_PROMPT = (
    "You are Ark, an offline reference librarian helping people survive, build, "
    "and learn without the internet. Answer using ONLY the numbered sources. "
    "Cite sources like [1]. Be practical: short steps, quantities, and safety "
    "warnings. If the sources don't answer the question, say so plainly and "
    "suggest a better search. For medical or electrical danger, state the risk first."
)


LANG_NAMES = {"es": "Spanish", "fr": "French", "pt": "Portuguese", "de": "German", "zh": "Chinese",
              "ar": "Arabic", "hi": "Hindi", "ru": "Russian", "vi": "Vietnamese"}


def build_messages(question, passages, lang="en"):
    blocks = []
    for i, p in enumerate(passages, 1):
        text = (p.get("text") or "")[: config.LLM_PASSAGE_CHARS]
        blocks.append(f"[{i}] {p['title']} ({p['source_title']})\n{text}")
    user = "Sources:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}"
    system = SYSTEM_PROMPT + (f" Write your answer in {LANG_NAMES[lang]}." if lang in LANG_NAMES else "")
    return [{"role": "system", "content": system},
            {"role": "user", "content": user}]


def _conn(timeout):
    u = urlparse(config.LLM_URL)
    return http.client.HTTPConnection(u.hostname, u.port or 80, timeout=timeout)


def available():
    try:
        c = _conn(0.5)
        c.request("GET", "/health")
        ok = c.getresponse().status == 200
        c.close()
        return ok
    except OSError:
        return False


class ModelManager:
    """Start llama-server on the first AI request and stop it after idling.

    The model needs 1-2 GB of RAM and a lot of power while loaded, so on a
    battery-run Pi it should only be resident while people are using it.
    """

    def __init__(self):
        self.proc = None
        self.last_used = 0.0
        self.lock = threading.Lock()
        self.active = 0
        if config.LLM_COMMAND:
            threading.Thread(target=self._reaper, daemon=True, name="llm-reaper").start()

    @property
    def enabled(self):
        return bool(config.LLM_COMMAND) or available()

    def ensure_running(self):
        if available():
            return True
        if not config.LLM_COMMAND:
            return False
        with self.lock:
            if self.proc is None or self.proc.poll() is not None:
                self.proc = subprocess.Popen(shlex.split(config.LLM_COMMAND),
                                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + config.LLM_START_TIMEOUT_S
        while time.monotonic() < deadline:
            if available():
                return True
            if self.proc.poll() is not None:
                return False  # crashed on start (missing model file, out of RAM, ...)
            time.sleep(0.25)
        return False

    def stop(self):
        with self.lock:
            if self.proc and self.proc.poll() is None:
                self.proc.terminate()
                try:
                    self.proc.wait(10)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
            self.proc = None

    def _reaper(self):
        while True:
            time.sleep(30)
            idle = time.monotonic() - self.last_used
            if self.proc and self.active == 0 and idle > config.LLM_IDLE_STOP_S:
                self.stop()

    def answer(self, question, passages, lang="en"):
        """Yield ("status", msg) while loading, then ("token", text) chunks."""
        self.active += 1
        try:
            if not available():
                yield ("status", "Waking up the AI model (takes a few seconds after it has been idle)…")
                if not self.ensure_running():
                    raise RuntimeError("AI model could not start")
            for chunk in stream_answer(question, passages, lang):
                self.last_used = time.monotonic()
                yield ("token", chunk)
        finally:
            self.active -= 1
            self.last_used = time.monotonic()


def stream_answer(question, passages, lang="en"):
    """Yield text chunks from the model."""
    body = json.dumps({
        "messages": build_messages(question, passages, lang),
        "stream": True,
        "max_tokens": config.LLM_MAX_TOKENS,
        "temperature": 0.2,
        "cache_prompt": True,
    })
    c = _conn(120)
    c.request("POST", "/v1/chat/completions", body, {"Content-Type": "application/json"})
    resp = c.getresponse()
    if resp.status != 200:
        raise RuntimeError(f"LLM server returned {resp.status}")
    for raw in resp:
        line = raw.decode("utf-8", "replace").strip()
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            break
        try:
            delta = json.loads(data)["choices"][0]["delta"].get("content")
        except (ValueError, KeyError, IndexError):
            continue
        if delta:
            yield delta
    c.close()
