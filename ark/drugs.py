"""Offline Drug Reference: FDA drug labels in SQLite (built by scripts/drugs.py)."""
import json
import re
import sqlite3
import threading
import zlib
from pathlib import Path

from . import config
from .handbook import query_terms

# (openFDA field, label shown) in reading order
SECTIONS = [
    ("boxed_warning", "⚠️ Boxed warning (most serious risks)"),
    ("purpose", "Purpose"),
    ("indications_and_usage", "What it's used for"),
    ("active_ingredient", "Active ingredient"),
    ("dosage_and_administration", "Dosage and how to take it"),
    ("dosage_forms_and_strengths", "Forms and strengths"),
    ("contraindications", "Do not use if (contraindications)"),
    ("do_not_use", "Do not use"),
    ("warnings_and_cautions", "Warnings and precautions"),
    ("warnings", "Warnings"),
    ("ask_doctor", "Ask a doctor before use if"),
    ("ask_doctor_or_pharmacist", "Ask a doctor or pharmacist before use if"),
    ("stop_use", "Stop use and get help if"),
    ("when_using", "When using this product"),
    ("drug_interactions", "Drug interactions"),
    ("adverse_reactions", "Side effects (adverse reactions)"),
    ("use_in_specific_populations", "Pregnancy, breastfeeding, children, older adults"),
    ("pregnancy", "Pregnancy"),
    ("pregnancy_or_breast_feeding", "Pregnancy or breastfeeding"),
    ("nursing_mothers", "Breastfeeding"),
    ("pediatric_use", "Children"),
    ("geriatric_use", "Older adults"),
    ("overdosage", "Overdose"),
    ("keep_out_of_reach_of_children", "Keep out of reach of children"),
    ("how_supplied", "How supplied"),
    ("storage_and_handling", "Storage"),
    ("inactive_ingredients", "Inactive ingredients"),
]
LABELS = dict(SECTIONS)

# Labels often warn about a whole class ("NSAIDs") rather than each drug.
# (class name shown, patterns that name the class, member generic names)
DRUG_CLASSES = [
    ("NSAIDs", [r"NSAIDs?", r"non-?steroidal anti-?inflammatory"],
     "ibuprofen naproxen aspirin diclofenac meloxicam celecoxib indomethacin ketorolac ketoprofen etodolac nabumetone piroxicam"),
    ("anticoagulants (blood thinners)", [r"anticoagulants?", r"blood thinners?"],
     "warfarin heparin enoxaparin apixaban rivaroxaban dabigatran edoxaban"),
    ("antiplatelet drugs", [r"antiplatelet"], "aspirin clopidogrel prasugrel ticagrelor"),
    ("SSRIs", [r"SSRIs?", r"selective serotonin reuptake inhibitors?"],
     "fluoxetine sertraline paroxetine citalopram escitalopram fluvoxamine"),
    ("SNRIs", [r"SNRIs?", r"serotonin.norepinephrine reuptake inhibitors?"], "venlafaxine desvenlafaxine duloxetine"),
    ("serotonergic drugs", [r"serotonergic"],
     "fluoxetine sertraline paroxetine citalopram escitalopram venlafaxine duloxetine tramadol trazodone linezolid"),
    ("MAO inhibitors", [r"MAOIs?", r"monoamine oxidase inhibitors?"],
     "phenelzine tranylcypromine isocarboxazid selegiline rasagiline linezolid"),
    ("opioids", [r"opioids?", r"narcotic"],
     "morphine oxycodone hydrocodone codeine fentanyl tramadol methadone hydromorphone buprenorphine tapentadol"),
    ("benzodiazepines", [r"benzodiazepines?"],
     "diazepam lorazepam alprazolam clonazepam midazolam temazepam chlordiazepoxide"),
    ("CNS depressants", [r"CNS depressants?", r"central nervous system depressants?"],
     "morphine oxycodone hydrocodone codeine diazepam lorazepam alprazolam clonazepam diphenhydramine zolpidem gabapentin pregabalin"),
    ("diuretics", [r"diuretics?"], "furosemide hydrochlorothiazide chlorthalidone spironolactone bumetanide torsemide"),
    ("ACE inhibitors", [r"ACE inhibitors?", r"angiotensin.converting enzyme inhibitors?"],
     "lisinopril enalapril ramipril benazepril captopril quinapril"),
    ("statins", [r"statins?", r"HMG-CoA reductase inhibitors?"], "atorvastatin simvastatin rosuvastatin pravastatin lovastatin"),
    ("macrolide antibiotics", [r"macrolides?"], "erythromycin clarithromycin azithromycin"),
    ("fluoroquinolones", [r"fluoroquinolones?", r"quinolones?"], "ciprofloxacin levofloxacin moxifloxacin ofloxacin"),
    ("sulfonylureas", [r"sulfonylureas?"], "glipizide glyburide glimepiride"),
    ("insulin", [r"insulins?"], "insulin"),
    ("corticosteroids", [r"corticosteroids?", r"steroids?"],
     "prednisone prednisolone methylprednisolone dexamethasone hydrocortisone"),
]


def classes_of(generic):
    g = generic.lower()
    return [(name, pats) for name, pats, members in DRUG_CLASSES if any(m in g for m in members.split())]


class DrugDB:
    def __init__(self, path=None):
        self.path = Path(path or config.DATA_DIR / "drugs.sqlite")
        self._local = threading.local()

    @property
    def available(self):
        return self.path.exists()

    def _db(self):
        db = getattr(self._local, "db", None)
        if db is None:
            db = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True, check_same_thread=False)
            db.row_factory = sqlite3.Row
            self._local.db = db
        return db

    def _row(self, r, with_sections=False):
        d = dict(id=r["id"], generic=r["generic"].title(), brands=json.loads(r["brands"]),
                 route=r["route"].title(), type="Prescription" if "PRESCRIPTION" in r["type"] else "Over the counter",
                 manufacturer=r["manufacturer"], effective=r["effective"])
        if with_sections:
            secs = json.loads(zlib.decompress(r["sections"]))
            d["sections"] = [dict(key=k, label=label, text=secs[k]) for k, label in SECTIONS if secs.get(k)]
        return d

    def search(self, q, limit=20, names_only=False):
        if not self.available:
            return []
        terms = query_terms(q)
        if not terms:
            return []
        expr = " OR ".join(f'"{t}"*' for t in terms[:8])
        if names_only:
            expr = "{generic brands} : (" + expr + ")"
        rows = self._db().execute(
            """SELECT d.*, bm25(drug_fts, 10.0, 6.0, 1.0) AS score FROM drug_fts
               JOIN drugs d ON d.id = drug_fts.rowid
               WHERE drug_fts MATCH ? ORDER BY score LIMIT ?""", (expr, limit)).fetchall()
        return [self._row(r) for r in rows]

    def get(self, drug_id):
        if not self.available:
            return None
        r = self._db().execute("SELECT * FROM drugs WHERE id = ?", (drug_id,)).fetchone()
        return self._row(r, with_sections=True) if r else None

    def as_results(self, q, limit=3):
        """Drug matches for the unified search box (names only, to avoid noise)."""
        out = []
        for d in self.search(q, limit, names_only=True):
            full = self.get(d["id"])
            secs = {s["key"]: s["text"] for s in full["sections"]}
            uses = secs.get("indications_and_usage") or secs.get("purpose") or ""
            text = "\n".join(f"{LABELS[k]}: {secs[k][:600]}" for k in
                             ("indications_and_usage", "purpose", "dosage_and_administration", "boxed_warning",
                              "contraindications", "warnings") if secs.get(k))
            brands = ", ".join(d["brands"][:4])
            out.append(dict(source="drugs", source_title="Drug Reference (FDA labels)",
                            title=d["generic"] + (f" ({brands})" if brands else "") + f" · {d['route']}",
                            url=f"/drugs/{d['id']}", snippet=uses[:220] + ("…" if len(uses) > 220 else ""),
                            text=text))
        return out

    def interactions(self, a_id, b_id):
        """Passages in each drug's label that mention the other drug."""
        a, b = self.get(a_id), self.get(b_id)
        if not a or not b:
            return None

        def names(d):
            words = {d["generic"].lower()} | {x.lower() for x in d["brands"]}
            # also match each ingredient of a combination product ("acetaminophen and codeine")
            words |= {w for w in re.split(r",| and ", d["generic"].lower()) if len(w.strip()) > 3}
            return {w.strip() for w in words if len(w.strip()) > 3}

        def mentions(src, other):
            keys = ("drug_interactions", "boxed_warning", "contraindications", "warnings_and_cautions",
                    "warnings", "do_not_use", "ask_doctor_or_pharmacist", "ask_doctor", "stop_use", "when_using")
            name_pats = [re.compile(r"\b" + re.escape(n) + r"\b", re.I) for n in names(other)]
            class_pats = [(cname, re.compile(r"\b(?:" + "|".join(p) + r")\b", re.I))
                          for cname, p in classes_of(other["generic"])]
            found = []
            for s in src["sections"]:
                if s["key"] not in keys:
                    continue
                for para in re.split(r"\n\s*\n|(?<=[.;])\s+(?=[A-Z0-9•])", s["text"]):
                    via = None
                    if any(p.search(para) for p in name_pats):
                        via = "by name"
                    else:
                        hit = next((c for c, p in class_pats if p.search(para)), None)
                        if hit:
                            via = f"as one of the {hit}"
                    if via:
                        found.append(dict(section=s["label"], via=via, text=para.strip()[:1200]))
            return found[:15]

        return dict(a=dict(id=a["id"], generic=a["generic"]), b=dict(id=b["id"], generic=b["generic"]),
                    a_mentions_b=mentions(a, b), b_mentions_a=mentions(b, a))
