"""Run DossierGap's own per-source extractors, one dossier at a time, in a small process pool.

Usage: python run_sources.py <path to a copy of the DossierGap repository> <output dir> [workers]
Calls pipeline._fda_for / pipeline._ema_for unchanged, saves each result as it finishes (resumable),
then applies the repository's dedup_trials and write_csv exactly as run_pipeline does.
"""
import json, sys, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

REPO, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(REPO / "src"))
from dossiergap.corpus import load_corpus          # noqa: E402
from dossiergap import pipeline                    # noqa: E402
from dossiergap.dedup import dedup_trials          # noqa: E402
from dossiergap.io.csv_writer import write_csv     # noqa: E402
from dossiergap.schema import TrialRecord          # noqa: E402


def one(index, source):
    entry = load_corpus(REPO / "data" / "cardiology-nme-corpus.json")[index]
    t0 = time.time()
    res = {"index": index, "source": source, "drug": entry.drug_inn, "brand": entry.brand_us}
    try:
        fn = pipeline._fda_for if source == "FDA" else pipeline._ema_for
        res.update(status="extracted", record=fn(entry, REPO / "cache").model_dump())
    except Exception as e:  # recorded, never hidden
        res.update(status="failed", error=type(e).__name__, message=str(e)[:600],
                   trace=traceback.format_exc()[-1500:])
    res["seconds"] = round(time.time() - t0)
    (OUT / f"{index:02d}_{source}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    entries = load_corpus(REPO / "data" / "cardiology-nme-corpus.json")
    jobs = []
    for i, e in enumerate(entries):
        if e.fda_application_number and e.fda_medical_review_url:
            jobs.append((i, "FDA"))
        if e.ema_procedure_number and e.ema_epar_url:
            jobs.append((i, "EMA"))
    todo = [j for j in jobs if not (OUT / f"{j[0]:02d}_{j[1]}.json").exists()]
    print(len(jobs), "dossiers;", len(todo), "to run", flush=True)
    with ProcessPoolExecutor(max_workers=int(sys.argv[3]) if len(sys.argv) > 3 else 3) as ex:
        for fut in as_completed([ex.submit(one, *j) for j in todo]):
            r = fut.result()
            print(r["index"], r["source"], r["brand"], r["status"], r.get("error", ""), r["seconds"], "s", flush=True)
    results = [json.loads((OUT / f"{i:02d}_{s}.json").read_text(encoding="utf-8")) for i, s in jobs]
    records = [TrialRecord(**r["record"]) for r in results if r["status"] == "extracted"]
    write_csv(dedup_trials(records), OUT / "dossier_trials.rerun.csv")
    print("dossiers", len(results), "extracted", len(records), "rows", len(dedup_trials(records)))


if __name__ == "__main__":
    main()
