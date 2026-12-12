"""Does each linked document's text layer contain the published primary estimate and both limits?
Post hoc check added at peer review (9 December 2026). Usage: python -I find_reference_values.py <cache dir> <outputs dir>"""
import csv, hashlib, json, re, sys
from pathlib import Path
import fitz

CACHE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
# published primary analysis (PubMed abstracts): estimate, lower, upper
REF = {"Entresto": (0.80, 0.73, 0.87), "Corlanor": (0.82, 0.75, 0.90), "Uptravi": (0.60, 0.46, 0.78),
       "Savaysa": (0.79, 0.63, 0.99), "Verquvo": (0.90, 0.82, 0.98), "Kerendia": (0.82, 0.73, 0.93),
       "Jardiance (HFpEF indication)": (0.79, 0.69, 0.90), "Farxiga (HFpEF indication)": (0.82, 0.73, 0.92),
       "Inpefa": (0.67, 0.52, 0.85), "Wegovy (CV risk indication)": (0.80, 0.72, 0.90)}
TRIAL = {"Entresto": r"PARADIGM", "Corlanor": r"SHIFT", "Uptravi": r"GRIPHON", "Savaysa": r"ENGAGE",
         "Verquvo": r"VICTORIA", "Kerendia": r"FIDELIO", "Jardiance (HFpEF indication)": r"EMPEROR.{0,3}Preserved",
         "Farxiga (HFpEF indication)": r"DELIVER\b", "Inpefa": r"SOLOIST", "Wegovy (CV risk indication)": r"\bSELECT\b"}
NUM = re.compile(r"(?<![\d.])[01]\.\d{2,4}(?![\d.])")
manifest = {r["cache_path"]: r["sha256"] for r in csv.DictReader(open(OUT / "pdf_manifest.csv", encoding="utf-8-sig"))}
corpus = json.loads((CACHE.parent / "data" / "cardiology-nme-corpus.json").read_text(encoding="utf-8"))
rows = list(csv.DictReader(open(OUT / "dossier_results.csv", encoding="utf-8-sig")))
out = []
for r in rows:
    e = next(x for x in corpus if x["brand_us"] == r["brand"])
    rel = (f"cache/fda/{e['fda_application_number']}/medical_review.pdf" if r["source"] == "FDA"
           else f"cache/ema/{e['ema_procedure_number'].replace('/', '_')}/epar.pdf")
    path = CACHE.parent / rel
    assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest[rel], rel
    if r["brand"] not in REF:
        continue
    pages = [p.get_text().replace("·", ".") for p in fitz.open(path)]
    want = REF[r["brand"]]
    hits = []
    for i, text in enumerate(pages, 1):
        nums = [(m.start(), float(m.group())) for m in NUM.finditer(text)]
        for k in range(len(nums) - 2):
            trio = nums[k:k + 3]
            if trio[2][0] - trio[0][0] <= 90 and all(abs(v - w) < 0.00501 for (_, v), w in zip(trio, want)):
                hits.append(i)
                break
    full = "\n".join(pages)
    out.append({"brand": r["brand"], "source": r["source"], "result": r["result"], "pages": len(pages),
                "pages_without_text": sum(len(t.strip()) < 50 for t in pages),
                "trial_name_mentions": len(re.findall(TRIAL[r["brand"]], full)),
                "pages_with_published_estimate": " ".join(map(str, hits[:8])), "found": bool(hits)})
with open(OUT / "reference_value_search.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
for o in out:
    print(o)
