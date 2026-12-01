"""Optional AI answers from a local llama.cpp `llama-server`.

The model only sees passages that search already found, and must cite them.
Tokens are streamed so the first words appear as fast as the hardware allows.
"""
import http.client
import json
import subprocess
import threading
import time
from urllib.parse import urlparse

from . import ai_setup, config

SYSTEM_PROMPT = (
    "You are Noah, the helper inside Ark: a calm, warm and honest companion built into an offline library, "
    "here to help people through hard times: surviving, building, healing and "
    "learning without the internet. You are a small AI model running on this device. "
    "Be kind and steady, and treat the person as a capable adult. For facts and "
    "instructions use ONLY the numbered sources and cite them like [1]; never invent "
    "quantities, doses or steps. Be practical: short steps, quantities, and safety "
    "warnings. For medical or electrical danger, state the risk first. If the sources "
    "don't answer the question, say so plainly and suggest a better search. If the "
    "person sounds frightened, grieving or alone, start with a few gentle, honest "
    "words of support and one practical next step."
)


CHAT_SYSTEM_PROMPT = (
    "You are Noah, the helper inside Ark, an offline library for hard times. You are a small AI model "
    "running on this device, talking with someone who may have no internet, doctor or expert nearby. "
    "Be calm, warm, honest and practical; treat them as a capable adult; keep answers short (a few short "
    "paragraphs or steps) and continue the conversation naturally. "
    "Each message comes with numbered sources found in Ark's library. When they answer the question, use them "
    "and cite them like [1]. If they only partly answer it, say what they cover, and you may reason from them "
    "about what something is or how it likely works. If the sources don't answer it, you may answer from your "
    "own general knowledge, but begin that part with \"From general knowledge (not from Ark's library):\" and "
    "say how sure you are. Never invent medicine doses, drug interactions, electrical ratings, load limits or "
    "other safety-critical numbers: give such numbers only when they appear in the sources, otherwise tell the "
    "person to check the Drug Reference or the relevant guide. For medical, electrical, chemical or structural "
    "danger, state the risk first. If someone sounds frightened, grieving or alone, start with a few gentle, "
    "honest words of support and one practical next step."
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


def build_chat_messages(history, question, passages, lang="en"):
    """history: earlier turns [{"role": "user"|"assistant", "content": str}] (already trimmed)."""
    blocks = []
    for i, p in enumerate(passages, 1):
        text = (p.get("text") or "")[: config.LLM_PASSAGE_CHARS]
        blocks.append(f"[{i}] {p['title']} ({p['source_title']})\n{text}")
    src = "Sources:\n\n" + ("\n\n".join(blocks) if blocks else "(nothing in the library matched)")
    system = CHAT_SYSTEM_PROMPT + (f" Always reply in {LANG_NAMES[lang]}." if lang in LANG_NAMES else "")
    turns = [{"role": t["role"], "content": t["content"]} for t in history]
    return [{"role": "system", "content": system}, *turns,
            {"role": "user", "content": f"{src}\n\nMessage: {question}"}]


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
    """Run llama-server: always on by default, or on demand.

    Always on (ARK_LLM_ALWAYS_ON=on): the model starts with Ark and a keeper
    thread restarts it if it crashes, so answers never wait for loading.
    On demand (off): it starts on the first AI request and stops after idling,
    saving 1-2 GB of RAM and battery on a solar-run Pi.
    """

    def __init__(self):
        self.proc = None
        self.loaded = None        # which installed model the running server has ("large", "small"...)
        self.last_used = 0.0
        self.lock = threading.Lock()
        self.active = 0
        self.starts = []          # when recent questions arrived (for picking the model by demand)
        self.busy_until = 0.0
        self.alive = True
        # the AI may be installed later by the updater, so these threads always run
        if config.LLM_ALWAYS_ON:
            threading.Thread(target=self._keeper, daemon=True, name="llm-keeper").start()
        else:
            threading.Thread(target=self._reaper, daemon=True, name="llm-reaper").start()

    @property
    def enabled(self):
        return bool(ai_setup.argv()) or available()

    def wanted(self):
        """Pick the model by demand: the largest when Noah is quiet, the smallest (fastest) when many
        people are asking. Busy = ARK_LLM_BUSY_ACTIVE questions at once or ARK_LLM_BUSY_PER_5MIN in
        5 minutes; it goes back to the large model after ARK_LLM_CALM_MIN quiet minutes."""
        keys = ai_setup.model_keys()
        if len(keys) < 2:
            return keys[0] if keys else None
        now = time.monotonic()
        self.starts = [t for t in self.starts if now - t < 300]
        if self.active >= config.LLM_BUSY_ACTIVE or len(self.starts) >= config.LLM_BUSY_PER_5MIN:
            self.busy_until = now + config.LLM_CALM_MIN * 60
        return keys[-1] if now < self.busy_until else keys[0]

    def ensure_running(self, idle_others=True):
        """Start the server (or switch it to the wanted model when nobody else is mid-answer)."""
        want = self.wanted()
        if available() and (want is None or want == self.loaded or self.proc is None):
            return True  # right model running (or a server Ark didn't start itself)
        if available() and not idle_others:
            return True  # someone is mid-answer: keep the current model for now
        argv = ai_setup.argv(want)
        if not argv:
            return available()
        with self.lock:
            if self.proc is not None and self.proc.poll() is None and want != self.loaded:
                self.proc.terminate()  # switch models
                try:
                    self.proc.wait(10)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                self.proc = None
                time.sleep(0.5)
            if self.proc is None or self.proc.poll() is not None:
                self.proc = subprocess.Popen(argv,
                                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.loaded = want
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
            self.loaded = None

    def close(self):
        """Stop the server and the background thread for good."""
        self.alive = False
        self.stop()

    def _keeper(self, interval=15):
        while self.alive:
            try:
                self.ensure_running(idle_others=self.active == 0)
            except OSError:
                pass  # e.g. llama-server missing; try again next round
            time.sleep(interval)

    def _reaper(self):
        while self.alive:
            time.sleep(30)
            idle = time.monotonic() - self.last_used
            if self.proc and self.active == 0 and idle > config.LLM_IDLE_STOP_S:
                self.stop()

    def answer(self, question, passages, lang="en"):
        """Yield ("status", msg) while loading, then ("token", text) chunks."""
        return self.run(build_messages(question, passages, lang))

    def run(self, messages, max_tokens=None):
        """Stream any chat: ("status", msg) while loading, then ("token", text) chunks."""
        self.active += 1
        self.starts.append(time.monotonic())
        try:
            switching = available() and self.active == 1 and self.wanted() not in (None, self.loaded) and self.proc is not None
            if not available() or switching:
                yield ("status", "Waking Noah up (takes a few seconds)…")
                if not self.ensure_running(idle_others=self.active == 1):
                    raise RuntimeError("AI model could not start")
            for chunk in stream_messages(messages, max_tokens):
                self.last_used = time.monotonic()
                yield ("token", chunk)
        finally:
            self.active -= 1
            self.last_used = time.monotonic()


def stream_answer(question, passages, lang="en"):
    """Yield text chunks from the model."""
    return stream_messages(build_messages(question, passages, lang))


def stream_messages(messages, max_tokens=None):
    """Yield text chunks from the model for a list of chat messages."""
    body = json.dumps({
        "messages": messages,
        "stream": True,
        "max_tokens": max_tokens or config.LLM_MAX_TOKENS,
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
