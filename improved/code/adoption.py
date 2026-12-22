#!/usr/bin/env python3
"""Share of US firms using AI in 2017, written from the paper (McElheran and others 2024, Figure 1 and footnote 9).

Usage: python3 adoption.py --variables variables.yml --strata strata.yml --switches switches.yml --out DIR

Needs the confidential 2018 ABS and 2017 LBD. It has never been run on them. No name or code of the microdata is typed
here: all come from the config files. Any output made inside a research data center needs the Census Bureau's own review.
"""
import argparse
import itertools
import os

import numpy as np
import pandas as pd
import yaml

USE = ["use_low", "use_mid", "use_high"]
ANSWERS = ["no_use", "testing"] + USE + ["dont_know"]
OPTIONS = {
    "s1_baseline": ["any", "all"],
    "s2_denominator": ["complete", "any_answered"],
    "s4_weights": ["linked", "baseline", "supplied"],
    "s7_partial_testing": ["same_base", "observed"],
    "s8_zero_employment": ["drop", "smallest"],
}


def has_blank(node):
    if isinstance(node, dict):
        return any(has_blank(v) for v in node.values())
    if isinstance(node, list):
        return any(has_blank(v) for v in node)
    return node == "FILL_IN"


def read(path):
    if path.endswith(".parquet"):
        return pd.read_parquet(path)
    if path.endswith(".dta"):
        return pd.read_stata(path, convert_categoricals=False)
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def code_text(x):
    """Write a code the same way whether it was read as 1, 1.0 or '1'."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    s = str(x).strip()
    return s[:-2] if s.endswith(".0") else s


def check_switches(sw):
    for k, allowed in OPTIONS.items():
        if sw.get(k) not in allowed:
            raise SystemExit(f"switch {k} is {sw.get(k)!r}; use one of {allowed}")


def load(var, strata, sw):
    """Link the two files. Returns the LBD universe, the linked firms and the counts."""
    if has_blank(var):
        raise SystemExit("variables.yml still holds FILL_IN: put the real names and codes first")
    a, l = read(var["files"]["abs"]), read(var["files"]["lbd"])
    va, vl, n = var["abs"], var["lbd"], {}
    a = a.rename(columns={va["firm_id"]: "firm"})
    a["firm"] = a.firm.map(code_text)
    lbd = pd.DataFrame({"firm": l[vl["firm_id"]].map(code_text), "sector": l[vl["sector"]].map(code_text)})
    lbd["emp"] = pd.to_numeric(l[vl["employment"]], errors="coerce").values
    lbd["age"] = pd.to_numeric(l[vl["age"]], errors="coerce").values
    lbd["left"] = (pd.to_numeric(l[vl["left_censored"]]).fillna(0).astype(int).eq(1).values if vl.get("left_censored")
                   else lbd.age.ge(strata["left_censored_from_age"]).values)
    if vl.get("supplied_weight"):
        lbd["supplied"] = pd.to_numeric(l[vl["supplied_weight"]], errors="coerce").values
    for name, d in (("ABS", a), ("LBD", lbd)):
        if d.firm.eq("").any() or d.firm.duplicated().any():
            raise SystemExit(f"{name}: blank or repeated firm identifiers; one row per firm is needed")

    # answers
    lookup = {}
    for ans, codes in va["answers"].items():
        for c in codes or []:
            if code_text(c) in lookup:
                raise SystemExit(f"answer code {c} is listed twice")
            lookup[code_text(c)] = ans
    lookup.setdefault("", "missing")
    items = list(va["items"])
    if len(items) != 5:
        raise SystemExit("the paper's measure has five technologies")
    for t in items:
        raw = a[va["items"][t]].map(code_text)
        unknown = sorted(set(raw) - set(lookup))
        if unknown:
            raise SystemExit(f"{t}: answer codes not in variables.yml: {unknown}")
        a[t] = raw.map(lookup)

    # strata
    unknown = sorted(set(lbd.sector) - set(strata["sectors"]))
    n["lbd_firms_sector_not_listed"] = int((~lbd.sector.isin(strata["sectors"])).sum())
    if unknown:
        print("LBD sectors not in strata.yml, left out of the strata:", unknown)
    size_emp = lbd.emp.where(~((lbd.emp == 0) & (sw["s8_zero_employment"] == "smallest")), 1)
    size = np.searchsorted(strata["size_lower_bounds"], size_emp.fillna(-1), side="right") - 1
    age = np.searchsorted(strata["age_lower_bounds"], lbd.age.fillna(-1), side="right") - 1
    age = np.where(lbd.left, len(strata["age_lower_bounds"]), age)
    ok = lbd.sector.isin(strata["sectors"]) & (size >= 0) & (age >= 0)     # a blank age is -1 unless the firm is left censored
    lbd["stratum"] = [f"{s}|{z}|{g}" if k else "" for s, z, g, k in zip(lbd.sector, size, age, ok)]
    n["lbd_firms"] = len(lbd)
    n["lbd_firms_zero_employment"] = int(lbd.emp.eq(0).sum())
    n["lbd_firms_left_censored_without_age"] = int((lbd.left & lbd.age.isna()).sum())
    n["lbd_firms_without_stratum"] = int(lbd.stratum.eq("").sum())
    linked = a[["firm"] + items].merge(lbd, on="firm", how="inner", validate="one_to_one")
    if linked.empty:
        raise SystemExit("no survey firm was found in the LBD file: check the two firm identifiers")
    n["abs_firms_responded"] = len(a)
    n["linked_firms"] = len(linked)
    n["linked_firms_without_stratum"] = int(linked.stratum.eq("").sum())
    return lbd, linked, items, n


def flags(linked, items, sw):
    """Any use, any testing and the baseline sample, one row per linked firm. NaN means outside the denominator."""
    d = linked.copy()
    ans = d[items]
    use, test = ans.isin(USE), ans.eq("testing")
    answered = ~ans.isin(["dont_know", "missing"])
    d["baseline"] = answered.any(axis=1) if sw["s1_baseline"] == "any" else answered.all(axis=1)
    base = answered.all(axis=1) if sw["s2_denominator"] == "complete" else answered.any(axis=1)
    any_use = use.any(axis=1)
    d["any_use"] = np.where(any_use, 1.0, np.where(base, 0.0, np.nan))
    # any testing: tests at least one of the five and uses none of them in production
    any_test = test.any(axis=1) & ~any_use
    d["any_test"] = np.where(d.any_use.isna(), np.nan, any_test.astype(float))
    if sw["s7_partial_testing"] == "observed":
        d.loc[any_test, "any_test"] = 1.0
    for t in items:
        d["use_" + t] = np.where(answered[t], use[t].astype(float), np.nan)
        d["test_" + t] = np.where(answered[t], test[t].astype(float), np.nan)
    return d


def weights(d, lbd, sw):
    """Footnote 9: firms in the LBD stratum over surveyed firms in it. Returns the firms with a weight and the strata."""
    N = lbd[lbd.stratum != ""].groupby("stratum").size().rename("lbd_firms")
    counted = d if sw["s4_weights"] == "linked" else d[d.baseline]
    k = counted[counted.stratum != ""].groupby("stratum").size().rename("sample_firms")
    s = pd.concat([N, k], axis=1).fillna(0)
    s["weight"] = np.where((s.lbd_firms > 0) & (s.sample_firms > 0), s.lbd_firms / s.sample_firms.replace(0, np.nan), np.nan)
    d = d.copy()
    if sw["s4_weights"] == "supplied":
        if "supplied" not in d:
            raise SystemExit("s4_weights: supplied needs supplied_weight in variables.yml")
        d["w"] = d.supplied
    else:
        d["w"] = d.stratum.map(s.weight)
    return d, s


def share(d, col, by_employment=False):
    x = d[d[col].notna() & d.w.notna()]
    w = x.w * x.emp if by_employment else x.w
    return float((w * x[col]).sum() / w.sum()) if w.sum() > 0 else float("nan")


def mean(x, w):
    """Weighted mean over the firms with a value."""
    k = x.notna()
    return float((x[k] * w[k]).sum() / w[k].sum()) if w[k].sum() > 0 else float("nan")


def figure1(d, items):
    b, rows = d[d.baseline], []
    for name, u, t in [("any", "any_use", "any_test")] + [(i, "use_" + i, "test_" + i) for i in items]:
        for what, col in (("use", u), ("testing", t)):
            rows.append({"technology": name, "measure": what, "percent_of_firms": 100 * share(b, col),
                         "percent_weighted_by_employment": 100 * share(b, col, True),
                         "firms_in_denominator": int((b[col].notna() & b.w.notna()).sum())})
    return pd.DataFrame(rows)


def table3_mean(d, items):
    """Mean over all industries by the note of Table 3, on the linked sample. Two readings of "scaled up"."""
    x = d[d.w.notna()]
    use = x[items].isin(USE).any(axis=1)
    has_answer = x[items].ne("missing").any(axis=1)             # an answer, Don't Know included
    known = use | ~x[items].isin(["dont_know", "missing"]).all(axis=1)
    raw = x.w[use].sum() / x.w.sum()
    return raw, raw * x.w.sum() / x.w[has_answer].sum(), raw * x.w.sum() / x.w[known].sum()


def main_by_choice(linked, lbd, items, sw):
    rows = []
    for s1, s2, s4 in itertools.product(OPTIONS["s1_baseline"], OPTIONS["s2_denominator"], ["linked", "baseline"]):
        o = dict(sw, s1_baseline=s1, s2_denominator=s2, s4_weights=s4)
        d, _ = weights(flags(linked, items, o), lbd, o)
        b = d[d.baseline]
        rows.append({"s1_baseline": s1, "s2_denominator": s2, "s4_weights": s4,
                     "any_use_percent_of_firms": 100 * share(b, "any_use"),
                     "any_use_percent_weighted_by_employment": 100 * share(b, "any_use", True),
                     "baseline_firms": len(b), "baseline_weighted_firms": b.w.sum()})
    return pd.DataFrame(rows)


def run(var, strata, sw, out):
    check_switches(sw)
    lbd, linked, items, n = load(var, strata, sw)
    d, s = weights(flags(linked, items, sw), lbd, sw)
    b = d[d.baseline]
    for name, x in (("linked", d), ("baseline", b)):
        y = x[x.w.notna()]
        n[name + "_firms"] = len(x)
        n[name + "_firms_without_weight"] = int(x.w.isna().sum())
        n[name + "_weighted_firms"] = y.w.sum()
        n[name + "_mean_employment_unweighted"] = x.emp.mean()
        n[name + "_mean_employment_weighted"] = mean(y.emp, y.w)
        n[name + "_mean_age_unweighted"] = x.age.mean()
        n[name + "_mean_age_weighted"] = mean(y.age, y.w)
    n["baseline_firms_outside_any_use_denominator"] = int(b.any_use.isna().sum())
    n["linked_any_use_percent_unweighted"] = 100 * d[items].isin(USE).any(axis=1).mean()
    n["strata_in_lbd"] = int((s.lbd_firms > 0).sum())
    n["strata_in_lbd_without_sampled_firm"] = int(((s.lbd_firms > 0) & (s.sample_firms == 0)).sum())
    n["lbd_firms_in_strata_without_sampled_firm"] = s.lbd_firms[s.sample_firms == 0].sum()
    raw, scaled_answer, scaled_known = table3_mean(d, items)
    n["table3_mean_before_scaling"] = raw
    n["table3_mean_scaled_to_any_answer"] = scaled_answer
    n["table3_mean_scaled_without_dont_know"] = scaled_known

    os.makedirs(out, exist_ok=True)
    fig = figure1(d, items)
    fig.to_csv(os.path.join(out, "figure1.tsv"), sep="\t", index=False, float_format="%.6f")
    bars = pd.DataFrame({t: d[t].value_counts().reindex(ANSWERS + ["missing"], fill_value=0) for t in items})
    bars.rename_axis("answer").to_csv(os.path.join(out, "figure1_bars.tsv"), sep="\t")
    pd.Series(n, name="value").rename_axis("count").to_csv(os.path.join(out, "counts.tsv"), sep="\t")
    s.rename_axis("stratum").to_csv(os.path.join(out, "strata.tsv"), sep="\t")
    main_by_choice(linked, lbd, items, sw).to_csv(os.path.join(out, "main_by_choice.tsv"), sep="\t", index=False,
                                                  float_format="%.6f")
    return fig, n


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("variables", "strata", "switches", "out"):
        p.add_argument("--" + k, required=True)
    a = p.parse_args()
    cfg = [yaml.safe_load(open(f)) for f in (a.variables, a.strata, a.switches)]
    fig, _ = run(*cfg, a.out)
    print(fig.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
