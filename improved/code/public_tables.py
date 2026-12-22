#!/usr/bin/env python3
"""Sets public Census tables beside the paper's Figure 1 and Table 1. A plausibility check, not a run of the analysis.

Usage: python3 public_tables.py --abs abs17_table3c_businesstech_empsize.xlsx --bds bds2023_sec_fa_fz.csv --bds-total bds2023.csv --out DIR
The public table gives each technology apart and keeps the survey's own weights. It cannot give "any of the five".
"""
import argparse
import os

import pandas as pd

from printed_checks_values import ANY, FIG1

TITLES = {"automated guided vehicles": "Automated Guided Vehicles or AGV Systems", "machine learning": "Machine Learning",
          "machine vision": "Machine Vision Software", "natural language processing": "Natural Language Processing",
          "voice recognition": "Voice Recognition Software"}

p = argparse.ArgumentParser()
for k in ("abs", "bds", "bds-total", "out"):
    p.add_argument("--" + k, required=True)
a = p.parse_args()
os.makedirs(a.out, exist_ok=True)

t = pd.read_excel(a.abs, header=2, dtype=str)
t = t[(t["Employment Size of Firms"] == "All Firms") & (t["2017 NAICS Code"] == "00")]
t = t.assign(tech=t["Technology Use"].str.rsplit(":", n=1).str[0], ans=t["Technology Use"].str.rsplit(":", n=1).str[1].str.strip())
rows, sums, gap = [], [0.0] * 4, []
PAPER_JOBS = 4055000 * 20.775      # weighted baseline firms times their mean employment, Table 1, both at the top of their rounding
for name, title in TITLES.items():
    x = t[t.tech == title].set_index("ans")
    assert len(x) == 7 and x.index.is_unique, title
    vals = []
    for col in ("Number of Employer Firms", "Number of Employees"):
        n = pd.to_numeric(x[col].str.replace(",", ""))
        assert abs(n.drop("Total").sum() - n["Total"]) < 10, (title, col)
        known = n["Total"] - n["Don't know"]
        use = n[[i for i in n.index if i.startswith("In use")]].sum()
        test = n["Testing but not using in production or service"]
        vals.append((100 * use / known, 100 * test / known, 100 * use / n["Total"], 100 * n["Don't know"] / n["Total"]))
    (uf, tf, uf_all, dk), (ue, te, ue_all, _) = vals
    printed = FIG1[name][1]             # n, known and use are still those of employees here
    gap.append((name, round(ue, 2), printed, round(ue_all, 2), round(known / 1e6, 1), round(use / 1e6, 2),
                round((printed + .05) / 100 * PAPER_JOBS / 1e6, 2), round(100 * use / PAPER_JOBS, 2)))
    for i, (what, v) in enumerate(((("use, firms"), uf), ("use, by employment", ue), ("testing, firms", tf), ("testing, by employment", te))):
        rows.append((name, what, round(v, 2), FIG1[name][i]))
        sums[i] += v
    rows.append((name, "use, firms, Don't Know kept in the denominator", round(uf_all, 2), ""))
    rows.append((name, "Don't Know, percent of firms", round(dk, 2), ""))
for i, what in enumerate(("use, firms", "use, by employment")):
    biggest = max(r[2] for r in rows if r[1] == what)
    rows.append(("any of the five, bounds only", what, f"{biggest:.2f} to {sums[i]:.2f}", ANY[i]))
out = pd.DataFrame(rows, columns=["technology", "measure", "public_table_percent", "figure1_percent"])
out.to_csv(os.path.join(a.out, "public_tables.tsv"), sep="\t", index=False)
print(out[~out.measure.str.contains("Don't")].to_string(index=False))

# use by employment is higher in the public table: how much can the two populations explain?
g = pd.DataFrame(gap, columns=["technology", "public_percent", "figure1_percent", "public_percent_dont_know_kept",
                               "public_jobs_with_a_known_answer_millions", "public_jobs_in_using_firms_millions",
                               "figure1_jobs_in_using_firms_at_most_millions", "public_using_jobs_over_all_baseline_jobs_percent"])
g.to_csv(os.path.join(a.out, "employment_gap.tsv"), sep="\t", index=False)
print(g.T.to_string(header=False))

# which sample do the weights of footnote 9 refer to?
total, jobs = (int(v) for v in pd.read_csv(a.bds_total).set_index("year").loc[2017, ["firms", "emp"]])
c = pd.read_csv(a.bds, low_memory=False)
c = c[c.year == 2017]
n = pd.to_numeric(c.firms, errors="coerce").dropna().sort_values()
missing = 5180000 - 4050000
k = int((n.cumsum() < missing).sum())
res = [("employer firms in 2017, public Business Dynamics Statistics", total),
       ("weighted linked sample, Table 1", 5180000), ("linked sample as percent of public total", round(100 * 5180000 / total, 1)),
       ("weighted baseline sample, Table 1", 4050000), ("baseline sample as percent of public total", round(100 * 4050000 / total, 1)),
       ("mean employment, all firms, public Business Dynamics Statistics", round(jobs / total, 2)),
       ("mean employment, weighted linked sample, Table 1", 26.28), ("mean employment, weighted baseline sample, Table 1", 20.77),
       ("public sector-age-size cells with a published 2017 count", len(n)),
       ("smallest cells that would need to hold no baseline firm to lose 1,130,000 firms", k),
       ("firms in the largest of those cells", int(n.iloc[k - 1]))]
w = pd.DataFrame(res, columns=["item", "value"])
w.to_csv(os.path.join(a.out, "weights_check.tsv"), sep="\t", index=False)
print(w.to_string(index=False))
