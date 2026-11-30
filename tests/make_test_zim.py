"""Create small or large synthetic ZIM files for tests and benchmarks."""
import random
import sys

from libzim.writer import Creator, Hint, Item, StringProvider

WORDS = ("water fire shelter river stone bread garden copper wire roof timber cloth salt "
         "seed winter summer bridge engine lamp boat hammer needle rope mountain valley "
         "forest field harvest storm cloud iron clay glass wheel mill tower village").split()


class Page(Item):
    def __init__(self, path, title, html):
        super().__init__()
        self._p, self._t, self._h = path, title, html

    def get_path(self): return self._p
    def get_title(self): return self._t
    def get_mimetype(self): return "text/html"
    def get_contentprovider(self): return StringProvider(self._h)
    def get_hints(self): return {Hint.FRONT_ARTICLE: True}


def page(title, body):
    return f"<html><head><title>{title}</title></head><body><h1>{title}</h1><p>{body}</p></body></html>"


def make(path, n_random=0, title="Test Encyclopedia", seed=1):
    rnd = random.Random(seed)
    with Creator(path).config_indexing(True, "eng") as c:
        c.set_mainpath("Main_Page")
        for k, v in {"Title": title, "Description": "Synthetic test book", "Language": "eng",
                     "Name": "test", "Creator": "Ark tests", "Publisher": "Ark", "Date": "2026-01-01"}.items():
            c.add_metadata(k, v)
        c.add_item(Page("Main_Page", "Main Page", page("Main Page", 'Welcome. See <a href="Bow_drill">Bow drill</a>.')))
        c.add_item(Page("Bow_drill", "Bow drill",
                        page("Bow drill", "A bow drill is a primitive tool used to start a fire by friction. "
                             "A spindle of dry softwood is spun against a fireboard until an ember forms.")))
        c.add_item(Page("Photosynthesis", "Photosynthesis",
                        page("Photosynthesis", "Photosynthesis is how plants use sunlight, water and carbon dioxide to make sugar and oxygen.")))
        c.add_redirection("Fire_by_friction", "Fire by friction", "Bow_drill", {Hint.FRONT_ARTICLE: True})
        for i in range(n_random):
            words = " ".join(rnd.choice(WORDS) for _ in range(rnd.randint(150, 600)))
            t = f"{rnd.choice(WORDS).title()} {rnd.choice(WORDS)} {i}"
            c.add_item(Page(f"A{i}", t, page(t, words)))


if __name__ == "__main__":
    make(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
