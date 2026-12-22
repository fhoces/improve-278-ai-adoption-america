"""Tests of adoption.py on made-up firms. Run: python3 test/test_adoption.py

Hand answers. Linked weights: a 20/5 = 4, c 12/4 = 3, b 4/2 = 2, e 3/1 = 3. Stratum d has no surveyed firm.
Any use: a1, c1, c4, b1. Baseline (any answer): all linked firms but a4 (all missing) and e1 (all Don't Know).
- default: users 4 + 3 + 3 + 2 = 12. Denominator without a3 and c3 (no use, one item unknown): 12 + 9 + 4 = 25. 12/25.
- any_answered: a3 and c3 come back: 12/32.          - s1 all: c1 leaves too: 9/22 under both rules of s2.
- weights on the baseline: a 20/4 = 5: 13/28 and 13/36. With s1 all: a 20/3, c 12/2 = 6, b 2: (20/3 + 8)/36.
- by employment, default: (4x2 + 3x5 + 3x5 + 2x1000) / (24 + 45 + 2000 + 4000) = 2038/6069.
- any testing: a5 only (c4 tests one technology but uses another): 4/25. "observed" adds c3: 7/28.
- machine learning: a1 and c4 use it, 7 / (16 + 9 + 4) = 7/29.
"""
import copy
import itertools
import os
import sys
import tempfile

import numpy as np
import pandas as pd
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "code"), os.path.join(ROOT, "test")]
import adoption as A  # noqa: E402
import make_fixture as F  # noqa: E402

STRATA = yaml.safe_load(open(os.path.join(ROOT, "config", "strata.yml")))
SW = yaml.safe_load(open(os.path.join(ROOT, "config", "switches.yml")))
results = []


def check(name, ok):
    results.append((name, bool(ok)))


def near(name, got, want, tol=1e-9):
    check(f"{name}", abs(got - want) < tol)


def go(sw=None, var=None):
    with tempfile.TemporaryDirectory(prefix="fixture_") as t:
        fig, n = A.run(var or F.variables(), STRATA, dict(SW, **(sw or {})), t)
        files = {f: pd.read_csv(os.path.join(t, f), sep="\t") for f in os.listdir(t)}
    return fig.set_index(["technology", "measure"]), n, files


def stops(name, fn):
    try:
        fn()
        check(name, False)
    except SystemExit:
        check(name, True)


F.make()
fig, n, files = go()
pf, pe = "percent_of_firms", "percent_weighted_by_employment"
# 1. hand answers
near("default any use", fig.loc[("any", "use"), pf], 100 * 12 / 25)
near("default any use by employment", fig.loc[("any", "use"), pe], 100 * 2038 / 6069)
near("default any testing", fig.loc[("any", "testing"), pf], 100 * 4 / 25)
near("machine learning use", fig.loc[("machine_learning", "use"), pf], 100 * 7 / 29)
hand = {("any", "complete", "linked"): 12 / 25, ("any", "any_answered", "linked"): 12 / 32, ("all", "complete", "linked"): 9 / 22,
        ("all", "any_answered", "linked"): 9 / 22, ("any", "complete", "baseline"): 13 / 28,
        ("any", "any_answered", "baseline"): 13 / 36, ("all", "complete", "baseline"): (20 / 3 + 8) / 36,
        ("all", "any_answered", "baseline"): (20 / 3 + 8) / 36}
m = files["main_by_choice.tsv"].set_index(["s1_baseline", "s2_denominator", "s4_weights"])
for k, v in hand.items():
    near(f"choices {k}: table of choices", m.loc[k, "any_use_percent_of_firms"], 100 * v, 1e-5)
    f2, _, _ = go(dict(zip(["s1_baseline", "s2_denominator", "s4_weights"], k)))
    near(f"choices {k}: figure", f2.loc[("any", "use"), pf], 100 * v)
near("testing, observed", go({"s7_partial_testing": "observed"})[0].loc[("any", "testing"), pf], 25)
# 2. counts and weights
near("linked weighted firms = LBD firms in sampled strata", n["linked_weighted_firms"], 20 + 12 + 4 + 3)
near("baseline weighted firms, linked weights", n["baseline_weighted_firms"], 32)
near("baseline weighted firms, baseline weights", go({"s4_weights": "baseline"})[1]["baseline_weighted_firms"], 36)
s = files["strata.tsv"]
s = s[s.sample_firms > 0]
check("weight times sample = LBD count in every stratum", np.allclose(s.weight * s.sample_firms, s.lbd_firms))
check("counts at each stage", [n[k] for k in ("abs_firms_responded", "linked_firms", "baseline_firms", "strata_in_lbd",
      "strata_in_lbd_without_sampled_firm", "lbd_firms_in_strata_without_sampled_firm")] == [13, 12, 10, 5, 1, 5])
near("unweighted use, linked", n["linked_any_use_percent_unweighted"], 100 * 4 / 12)
near("Table 3 rule, before scaling", n["table3_mean_before_scaling"], 12 / 39)
near("Table 3 rule, any answer", n["table3_mean_scaled_to_any_answer"], 12 / 35)
near("Table 3 rule, without Don't Know", n["table3_mean_scaled_without_dont_know"], 12 / 32)
bars = files["figure1_bars.tsv"].set_index("answer")
check("bars", bars.machine_learning.tolist() == [6, 1, 1, 1, 0, 2, 1] and bars.voice_recognition.loc["use_high"] == 1)
# 3. stops
stops("stops on FILL_IN", lambda: go(var=yaml.safe_load(open(os.path.join(ROOT, "config", "variables.yml")))))
v = F.variables(); v["abs"]["answers"]["use_high"] = []
stops("stops on an unknown answer code", lambda: go(var=v))
stops("stops on an unknown switch value", lambda: go({"s1_baseline": "x"}))
stops("stops on supplied weights without a column", lambda: go({"s4_weights": "supplied"}))
d = pd.read_csv(os.path.join(F.HERE, "fixture_lbd.csv"))
pd.concat([d, d.head(1)]).to_csv(os.path.join(F.HERE, "fixture_lbd_twice.csv"), index=False)
stops("stops on a repeated firm", lambda: go(var=F.variables(l="fixture_lbd_twice.csv")))
z = d.copy(); z.loc[z.id == "a2", "emp"] = 0
z.to_csv(os.path.join(F.HERE, "fixture_lbd_zero.csv"), index=False)
vz = F.variables(l="fixture_lbd_zero.csv")
check("zero employment, drop", go(var=vz)[1]["linked_firms_without_weight"] == 1)
check("zero employment, smallest", go({"s8_zero_employment": "smallest"}, vz)[1]["linked_firms_without_weight"] == 0)


# firms that already existed when the LBD starts have a flag and may have no age: they keep their stratum and weight
c = pd.read_csv(os.path.join(F.HERE, "fixture_lbd.csv"), dtype=str)
c["censored"] = c.sec.eq("51").astype(int)
c.loc[c.censored == 1, "age"] = ""
c["weight"] = c.sec.map({"23": 5, "54": 1, "51": 1, "62": 1})
c.to_csv(os.path.join(F.HERE, "fixture_lbd_flag.csv"), index=False)
vc = F.variables(l="fixture_lbd_flag.csv")
vc["lbd"]["left_censored"], vc["lbd"]["supplied_weight"] = "censored", "weight"
f5, n5, _ = go(var=vc)
near("left censored without an age: any use", f5.loc[("any", "use"), pf], 100 * 12 / 25)
near("left censored without an age: by employment", f5.loc[("any", "use"), pe], 100 * 2038 / 6069)
check("left censored without an age: none loses its weight", n5["linked_firms_without_weight"] == 0
      and n5["lbd_firms_left_censored_without_age"] == 4)
near("left censored without an age: mean age of the others", n5["linked_mean_age_weighted"], (12 * 3 + 3 * 8) / 35)
# supplied weights 5, 1, 1: users a1, c1, c4, b1 = 8; the denominator adds a2, a5, c2, b2 = 20
near("supplied weights are used", go({"s4_weights": "supplied"}, vc)[0].loc[("any", "use"), pf], 100 * 8 / 20)
pd.read_csv(os.path.join(F.HERE, "fixture_abs.csv"), dtype=str, keep_default_na=False).assign(
    id=lambda x: "z" + x.id).to_csv(os.path.join(F.HERE, "fixture_abs_other.csv"), index=False)
stops("stops when no firm links", lambda: go(var=F.variables(a="fixture_abs_other.csv")))


# 4. a second program, plain loops and no shared code, on random made-up files
def loops(abs_rows, lbd_rows, s1, s2, s4):
    size_cut, age_cut = [1, 5, 10, 20, 50, 100, 250, 500, 1000, 2500, 5000, 10000], [0, 1, 2, 3, 4, 5, 6, 11, 16, 21, 26, 41]
    cell = {i: (sec, sum(e >= c for c in size_cut), sum(g >= c for c in age_cut)) for i, sec, g, e in lbd_rows}
    emp = {r[0]: r[3] for r in lbd_rows}
    universe, sampled, firms = {}, {}, []
    for c in cell.values():
        universe[c] = universe.get(c, 0) + 1
    for r in abs_rows:
        if r[0] not in cell:
            continue
        known = [x for x in r[1:] if x not in ("9", "")]
        base = len(known) == 5 or (s1 == "any" and len(known) > 0)
        used = any(x in "234" for x in known)
        inden = used or len(known) == 5 or (s2 == "any_answered" and len(known) > 0)
        firms.append((r[0], base, used, inden))
        if base or s4 == "linked":
            sampled[cell[r[0]]] = sampled.get(cell[r[0]], 0) + 1
    out = []
    for by_emp in (False, True):
        num = den = 0.0
        for i, base, used, inden in firms:
            if base and inden:
                w = universe[cell[i]] / sampled[cell[i]] * (emp[i] if by_emp else 1)
                num, den = num + w * used, den + w
        out.append(100 * num / den)
    return out


rng = np.random.default_rng(278)
for trial in range(4):
    N = 3000
    L = pd.DataFrame({"id": [f"f{i}" for i in range(N)], "sec": rng.choice(["11", "31-33", "51", "62"], N),
                      "age": rng.choice([0, 1, 3, 5, 6, 10, 11, 20, 26, 40, 41, 42], N),
                      "emp": rng.choice([1, 4, 5, 19, 20, 49, 50, 99, 100, 249, 250, 10000], N)})
    pick = rng.permutation(N)[:900]
    B = pd.DataFrame(rng.choice(["0", "1", "2", "3", "4", "9", ""], (900, 5), p=[.6, .05, .04, .03, .03, .15, .1]),
                     columns=["q_agv", "q_ml", "q_mv", "q_nlp", "q_vr"])
    B.insert(0, "id", L.id.values[pick])
    B.loc[0, "id"] = "not_linked"
    L.to_csv(os.path.join(F.HERE, "fixture_random_lbd.csv"), index=False)
    B.to_csv(os.path.join(F.HERE, "fixture_random_abs.csv"), index=False)
    _, _, fl = go(var=F.variables("fixture_random_abs.csv", "fixture_random_lbd.csv"))
    for _, r in fl["main_by_choice.tsv"].iterrows():
        want = loops(B.values.tolist(), L.values.tolist(), r.s1_baseline, r.s2_denominator, r.s4_weights)
        check(f"second program, file {trial + 1}, {r.s1_baseline} {r.s2_denominator} {r.s4_weights}",
              abs(want[0] - r.any_use_percent_of_firms) < 2e-6
              and abs(want[1] - r.any_use_percent_weighted_by_employment) < 2e-6)

# 5. the weights undo a design that samples large firms more often, and a full count needs no weights
N = 200000
size = rng.choice([2, 7, 30, 300], N, p=[.6, .25, .1, .05])
p_use = pd.Series(size).map({2: .02, 7: .05, 30: .15, 300: .5}).values
L = pd.DataFrame({"id": [f"f{i}" for i in range(N)], "sec": "51", "age": 7, "emp": size})
used = rng.random(N) < p_use
B = pd.DataFrame({"id": L.id, "q_agv": 0, "q_ml": np.where(used, 2, 0), "q_mv": 0, "q_nlp": 0, "q_vr": 0})
L.to_csv(os.path.join(F.HERE, "fixture_design_lbd.csv"), index=False)
B.to_csv(os.path.join(F.HERE, "fixture_design_abs.csv"), index=False)
v = F.variables("fixture_design_abs.csv", "fixture_design_lbd.csv")
f3, n3, _ = go(var=v)
near("full count: share equals the plain share", f3.loc[("any", "use"), pf], 100 * used.mean())
near("full count: by employment", f3.loc[("any", "use"), pe], 100 * (used * size).sum() / size.sum())
keep = rng.random(N) < pd.Series(size).map({2: .05, 7: .1, 30: .3, 300: .9}).values
B[keep].to_csv(os.path.join(F.HERE, "fixture_design_abs.csv"), index=False)
f4, n4, _ = go(var=v)
near("uneven sample: weighted share near the full count", f4.loc[("any", "use"), pf], 100 * used.mean(), 0.5)
check("uneven sample: unweighted share far from it", abs(n4["linked_any_use_percent_unweighted"] - 100 * used.mean()) > 5)
for f in ("fixture_design_lbd.csv", "fixture_design_abs.csv", "fixture_random_lbd.csv", "fixture_random_abs.csv",
          "fixture_lbd_twice.csv", "fixture_lbd_zero.csv", "fixture_lbd_flag.csv", "fixture_abs_other.csv"):
    os.remove(os.path.join(F.HERE, f))

bad = [x for x, ok in results if not ok]
for x in bad:
    print("FAILED", x)
print(f"{len(results) - len(bad)} of {len(results)} tests passed")
sys.exit(bool(bad))
