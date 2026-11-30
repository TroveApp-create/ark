#!/usr/bin/env python3
"""Download real photos for the Handbook (plant identification etc.).

Takes each subject's main photo from its Wikipedia article (free-licensed,
from Wikimedia Commons), saves it to data/media/photos/<name>.jpg, and records
the photographer and license in credits.json. Guides show these photos
automatically; without them they still show the drawings. Ark's updater runs
this whenever it has internet.

    python3 scripts/photos.py          # fetch missing photos
    python3 scripts/photos.py --force  # re-fetch all
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("ARK_DATA_DIR", ROOT / "data")) / "media" / "photos"
UA = {"User-Agent": "ArkOfflineLibrary/0.3 (offline educational library)"}

# photo name -> Wikipedia article. Add more here; guides reference /media/photos/<name>.jpg
PHOTOS = {
    "blackberry": "Blackberry", "raspberry": "Raspberry", "black-raspberry": "Rubus occidentalis",
    "blueberry": "Vaccinium corymbosum", "huckleberry": "Huckleberry", "wild-strawberry": "Fragaria vesca",
    "elderberry": "Sambucus nigra", "mulberry": "Morus nigra", "serviceberry": "Amelanchier",
    "wild-grape": "Vitis riparia", "chokecherry": "Prunus virginiana", "black-cherry": "Prunus serotina",
    "rose-hips": "Rose hip", "gooseberry": "Ribes uva-crispa", "currant": "Blackcurrant",
    "cranberry": "Cranberry", "salmonberry": "Rubus spectabilis", "thimbleberry": "Rubus parviflorus",
    "hawthorn": "Crataegus monogyna", "autumn-olive": "Elaeagnus umbellata", "persimmon": "Diospyros virginiana",
    "pawpaw": "Asimina triloba", "staghorn-sumac": "Rhus typhina", "juniper": "Juniperus communis",
    "prickly-pear": "Opuntia", "crabapple": "Malus sylvestris",
    "pokeweed": "Phytolacca americana", "bittersweet-nightshade": "Solanum dulcamara",
    "deadly-nightshade": "Atropa belladonna", "black-nightshade": "Solanum nigrum", "holly": "Ilex aquifolium",
    "yew": "Taxus baccata", "virginia-creeper": "Parthenocissus quinquefolia", "dolls-eyes": "Actaea pachypoda",
    "red-baneberry": "Actaea rubra", "moonseed": "Menispermum canadense", "mistletoe": "Viscum album",
    "english-ivy": "Hedera helix", "privet": "Ligustrum vulgare", "buckthorn": "Rhamnus cathartica",
    "lily-of-the-valley": "Convallaria majalis", "snowberry": "Symphoricarpos albus",
    "poison-ivy": "Toxicodendron radicans", "poison-sumac": "Toxicodendron vernix",
    "jerusalem-cherry": "Solanum pseudocapsicum", "water-hemlock": "Cicuta maculata",
}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def fetch(name, article, credits):
    summary = get_json("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(article.replace(" ", "_")))
    img = (summary.get("originalimage") or summary.get("thumbnail") or {}).get("source")
    if not img:
        print(f"  {name}: no photo on the page")
        return False
    filename = urllib.parse.unquote(img.rsplit("/", 1)[-1])
    info = get_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "titles": "File:" + filename, "prop": "imageinfo", "iiprop": "url|extmetadata",
        "iiurlwidth": 900, "format": "json"}))
    page = next(iter(info["query"]["pages"].values()))
    ii = (page.get("imageinfo") or [{}])[0]
    url = ii.get("thumburl") or img
    meta = ii.get("extmetadata", {})
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = r.read()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.jpg").write_bytes(data)
    credits[name] = dict(
        article=article,
        author=strip_html(meta.get("Artist", {}).get("value", ""))[:120],
        license=strip_html(meta.get("LicenseShortName", {}).get("value", "")),
        source=ii.get("descriptionurl", ""))
    print(f"  {name}: {len(data) // 1024} KB · {credits[name]['license']}")
    return True


def main(force=False):
    OUT.mkdir(parents=True, exist_ok=True)
    cfile = OUT / "credits.json"
    credits = json.loads(cfile.read_text()) if cfile.exists() else {}
    got = failed = 0
    for name, article in PHOTOS.items():
        if (OUT / f"{name}.jpg").exists() and name in credits and not force:
            continue
        try:
            got += fetch(name, article, credits)
        except Exception as e:
            failed += 1
            print(f"  {name}: {e}")
        cfile.write_text(json.dumps(credits, indent=1))
        time.sleep(0.5)  # be gentle with Wikipedia
    print(f"Photos: {got} downloaded, {failed} failed, {len(credits)} total in {OUT}")
    return failed


if __name__ == "__main__":
    sys.exit(1 if main("--force" in sys.argv) else 0)
