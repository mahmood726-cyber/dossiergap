"""Score the re-run (outputs/NN_SOURCE.json) against values from the principal trial publications, and draw figures.

Reference values were typed from PubMed abstracts (PMID given). The endpoint type of each approval's principal
trial was judged from the same publications, not from the dossiers.
Usage: python analyze.py
"""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
OUT, FIG = ROOT / "outputs", ROOT / "figures"

# brand -> (principal trial, time-to-event/ratio primary endpoint?, PMID)
TRIAL = {
    "Entresto": ("PARADIGM-HF", True, 25176015), "Corlanor": ("SHIFT", True, 20801500),
    "Praluent": ("ODYSSEY LONG TERM", False, 25773378), "Repatha": ("DESCARTES", False, 24678979),
    "Uptravi": ("GRIPHON", True, 26699168), "Savaysa": ("ENGAGE AF-TIMI 48", True, 24251359),
    "Vyndaqel": ("ATTR-ACT", False, 30145929), "Nexletol": ("CLEAR Harmony", False, 30865796),
    "Leqvio": ("ORION-10 and -11", False, 32187462), "Verquvo": ("VICTORIA", True, 32222134),
    "Kerendia": ("FIDELIO-DKD", True, 33264825), "Camzyos": ("EXPLORER-HCM", False, 32871100),
    "Jardiance (HFpEF indication)": ("EMPEROR-Preserved", True, 34449189),
    "Farxiga (HFpEF indication)": ("DELIVER", True, 36027570), "Inpefa": ("SOLOIST-WHF", True, 33200892),
    "Wegovy (CV risk indication)": ("SELECT", True, 37952131),
}
# published primary analysis: HR, lower, upper, interval level, N randomised
REF = {"PARADIGM-HF": (0.80, 0.73, 0.87, "95%", 8442), "GRIPHON": (0.60, 0.46, 0.78, "99%", 1156),
       "ENGAGE AF-TIMI 48": (0.79, 0.63, 0.99, "97.5%", 21105), "VICTORIA": (0.90, 0.82, 0.98, "95%", 5050),
       "DELIVER": (0.82, 0.73, 0.92, "95%", 6263)}
# read by hand from the extracted text (record key = brand, source): does it name the primary endpoint?
OUTCOME_TEXT_OK = {("Entresto", "FDA")}


def main():
    rows = []
    for f in sorted(OUT.glob("??_???.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        trial, tte, pmid = TRIAL[d["brand"]]
        row = {"brand": d["brand"], "drug": d["drug"], "source": d["source"], "trial": trial,
               "ratio_primary": tte, "pmid": pmid, "seconds": d["seconds"]}
        if d["status"] == "extracted":
            r, ref = d["record"], REF[trial]
            got = (round(r["effect_estimate"], 2), round(r["effect_ci_low"], 2), round(r["effect_ci_high"], 2))
            row.update(result="record", hr=got[0], lo=got[1], hi=got[2], n=r["n_randomized"], phase=r["trial_phase"],
                       hr_ci_ok=got == ref[:3], n_exact=r["n_randomized"] == ref[4], phase_ok=r["trial_phase"] == "3",
                       outcome_ok=(d["brand"], d["source"]) in OUTCOME_TEXT_OK, outcome_text=r["primary_outcome"])
        else:
            m = d["message"]
            row["result"] = ("no efficacy section" if d["error"] == "SectionNotFoundError" else
                             "no effect estimate" if "effect estimate" in m else
                             "no number randomised" if "N randomized" in m else d["error"])
        rows.append(row)
    keys = ["brand", "drug", "source", "trial", "pmid", "ratio_primary", "result", "hr", "lo", "hi", "n", "phase",
            "hr_ci_ok", "n_exact", "phase_ok", "outcome_ok", "outcome_text", "seconds"]
    with open(OUT / "dossier_results.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
    rec = [r for r in rows if r["result"] == "record"]
    summ = {"documents": len(rows), "ratio_primary_documents": sum(r["ratio_primary"] for r in rows),
            "section_found": sum(r["result"] != "no efficacy section" for r in rows), "records": len(rec),
            "hr_ci_ok": sum(r["hr_ci_ok"] for r in rec), "hr_ci_n_ok": sum(r["hr_ci_ok"] and r["n_exact"] for r in rec),
            "n_exact": sum(r["n_exact"] for r in rec), "phase_ok": sum(r["phase_ok"] for r in rec),
            "outcome_ok": sum(r["outcome_ok"] for r in rec),
            "all_fields_ok": sum(r["hr_ci_ok"] and r["n_exact"] and r["outcome_ok"] and r["phase_ok"] for r in rec),
            "failures": {k: sum(r["result"] == k for r in rows) for k in
                         ("no efficacy section", "no effect estimate", "no number randomised")},
            "process_seconds_total": sum(r["seconds"] for r in rows)}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))
    figures(rows, summ)


def figures(rows, s):
    plt.rcParams.update({"font.size": 9})
    fig, ax = plt.subplots(figsize=(7.2, 4.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    steps = [(f"Dossier documents processed: {s['documents']}\n(12 FDA, 12 EMA; 16 of 20 approvals)", ""),
             (f"Efficacy section located: {s['section_found']}", f"not located: {s['documents']-s['section_found']}"),
             (f"Record emitted: {s['records']}",
              f"no effect estimate: {s['failures']['no effect estimate']}\nno number randomised: {s['failures']['no number randomised']}"),
             (f"Effect, interval and number randomised\nmatch the published primary: {s['hr_ci_n_ok']}",
              f"wrong value in an\naccepted record: {s['records']-s['hr_ci_n_ok']}"),
             (f"Also correct outcome text and phase: {s['all_fields_ok']}", f"wrong outcome text or phase: {s['hr_ci_n_ok']-s['all_fields_ok']}")]
    for i, (text, lost) in enumerate(steps):
        y = 8.6 - i * 2.0
        ax.add_patch(FancyBboxPatch((0.2, y), 5.4, 1.1, boxstyle="round,pad=0.02,rounding_size=0.08", fc="#ffffff", ec="#27394f"))
        ax.text(2.9, y + 0.55, text, ha="center", va="center")
        if i:
            ax.annotate("", (2.9, y + 1.15), (2.9, y + 1.95), arrowprops=dict(arrowstyle="->", color="#27394f"))
            ax.annotate("", (6.15, y + 1.55), (2.9, y + 1.55), arrowprops=dict(arrowstyle="->", color="#27394f"))
            ax.add_patch(FancyBboxPatch((6.2, y + 1.15), 3.6, 0.8, boxstyle="round,pad=0.02,rounding_size=0.08", fc="#f2f2f2", ec="#27394f"))
            ax.text(8.0, y + 1.55, lost, ha="center", va="center", fontsize=8)
    fig.savefig(FIG / "figure1_flow.png", dpi=300, bbox_inches="tight"); plt.close(fig)

    brands = list(dict.fromkeys(r["brand"] for r in rows))
    fig, ax = plt.subplots(figsize=(7.2, 6.0))
    style = {"right": ("#1f5f99", "white", "values\nmatch"), "wrong": ("#b8442c", "white", "wrong\nvalue"),
             "no efficacy section": ("#bbbbbb", "black", "no section"),
             "no effect estimate": ("#e6e6e6", "black", "no effect"),
             "no number randomised": ("#f4e3b5", "black", "no N")}
    for i, b in enumerate(brands):
        y = len(brands) - 1 - i
        for j, src in enumerate(("FDA", "EMA")):
            r = next((r for r in rows if r["brand"] == b and r["source"] == src), None)
            if r is None:
                ax.text(j + 0.5, y + 0.5, "not run", ha="center", va="center", color="#777777", fontsize=7); continue
            k = ("right" if r["hr_ci_ok"] and r["n_exact"] else "wrong") if r["result"] == "record" else r["result"]
            fc, tc, label = style[k]
            ax.add_patch(Rectangle((j + 0.02, y + 0.05), 0.96, 0.9, fc=fc, ec="#333333", lw=0.5))
            ax.text(j + 0.5, y + 0.5, label.replace("\n", " "), ha="center", va="center", color=tc, fontsize=7.5)
    labels = [f"{b.replace(' indication', '')}{'' if TRIAL[b][1] else ' *'}" for b in brands]
    ax.set_yticks([len(brands) - 0.5 - i for i in range(len(brands))], labels)
    ax.set_xticks([0.5, 1.5], ["FDA review", "EMA assessment report"]); ax.xaxis.tick_top()
    ax.set_xlim(0, 2); ax.set_ylim(0, len(brands)); ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.text(0, -0.5, "* principal trial's primary endpoint was not a hazard ratio (outside the extractor's design)", fontsize=7.5)
    fig.savefig(FIG / "figure2_by_document.png", dpi=300, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    main()
