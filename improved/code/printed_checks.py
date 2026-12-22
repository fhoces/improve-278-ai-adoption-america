#!/usr/bin/env python3
"""Tests the numbers printed in the paper against each other. No data needed. Output: out/printed_checks.tsv

Places are in the journal article, except Figure 1, whose numbers are inside a picture: read by eye in the working paper
(NBER 31788, October 2023, PDF page 50). Bar heights are read off the axis, to about 100 firms. A measurement of the bars in
pixels gives 14,645 firms for machine learning (4,787, 4,582 and 5,276).
"""
import csv
import os

from printed_checks_values import ANY, BARS, FIG1, TESTING_BARS

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "printed_checks.tsv")
LINKED, BASE, LINKED_W, BASE_W = 573000, 447000, 5180000, 4050000
rows = []


def add(check, computed, printed, ok, note=""):
    rows.append((check, computed, printed, {True: "agrees", False: "DIFFERS", None: "information"}[ok], note))


for j, what in enumerate(("use, firms", "use, by employment", "testing, firms", "testing, by employment")):
    col = [v[j] for v in FIG1.values()]
    lo = max(col) if j < 2 else 0
    note = "" if j < 2 else "no lower bound: a firm that tests one technology and uses another is not in 'any test'"
    add(f"any of five between the bounds: {what}", f"{lo:.1f} to {sum(col):.1f}", ANY[j], lo - .05 <= ANY[j] <= sum(col) + .25, note)
add("'any test' by employment is below testing of machine learning alone", FIG1["machine learning"][3], ANY[3], None,
    "possible only if firms that use another of the five are taken out of 'any test', as Section 3.3 says")
add("lowest and highest use rate, Section 3.2", f"{min(v[0] for v in FIG1.values())} and {max(v[0] for v in FIG1.values())}",
    "0.8 and 2.9", (min(v[0] for v in FIG1.values()), max(v[0] for v in FIG1.values())) == (0.8, 2.9))
add("every testing rate below 1 percent, Section 3.2", max(v[2] for v in FIG1.values()), "less than 1", max(v[2] for v in FIG1.values()) < 1)
add("mean of Table 3 against Figure 1, percent", ANY[0], "0.058", ANY[0] == round(100 * 0.058, 1), "printed under two samples and two denominator rules")
add("response rate, Section 3.1 count", f"{100 * 583 / 850:.1f}", 69, round(100 * 583 / 850) == 69)
add("response rate, Appendix B count of the working paper", f"{100 * 590 / 850:.1f}", 69, round(100 * 590 / 850) == 69,
    "583,000 and 590,000 respondents both give 69")
a, b = LINKED_W / LINKED, BASE_W / BASE
add("average weight, linked and baseline samples (Table 1)", f"{a:.2f} and {b:.2f}", "equal under one weight per firm",
    abs(a - b) < .05, "weights computed on the baseline sample itself would bring its total back to about 5,180,000")
add("baseline firms left out of the linked sample", LINKED - BASE, "", None)
add("weighted adopters implied by 5.8 percent of the baseline total", round(.058 * BASE_W), "", None,
    "an upper value if some baseline firms are outside the denominator")
ml = sum(BARS["machine learning"])
add("firms using machine learning alone (bars), percent of the linked sample", f"{100 * ml / LINKED:.2f}", "2 for any AI use",
    100 * ml / LINKED < 2.5, f"{ml:,} firms in the bars; Section 3.2 says that 2 percent of the linked sample used any AI")
add("most firms that can use AI or robotics (Figure 4 note), percent of the linked sample", f"{100 * 34000 / LINKED:.2f}", "", None,
    "about 34,000 firms; an upper bound on the unweighted share using any AI")
add("AI users by Section 3.5 (1.3 percent use robotics, 57.5 percent of these use AI) and Figure 4, percent of the linked sample",
    f"{100 * (34000 - .013 * (1 - .575) * LINKED) / LINKED:.1f}", "2 for any AI use", None,
    "34,000 less the robotics users without AI; holds only if both shares are unweighted, which the paper does not say")
per = {t: [1000 * FIG1[t][0] / sum(BARS[t]), 1000 * FIG1[t][2] / TESTING_BARS[t]] for t in BARS}
vr = per.pop("voice recognition")
others = [x for v in per.values() for x in v] + vr[:1]
add("testing of voice recognition: percent printed per 1,000 firms in its bar, against the other nine rates of Figure 1",
    f"{vr[1]:.2f} against {min(others):.2f} to {max(others):.2f}", FIG1["voice recognition"][2], min(others) <= vr[1] <= max(others),
    "0.2 percent does not fit about 3,400 firms in the bar; the public table gives 0.66")
add("firms implied by 5.8 percent at the same ratio (0.19 to 0.21 for use), percent of the linked sample",
    f"about {100 * 1000 * ANY[0] / .2 / LINKED:.0f}", "2 for any AI use", None, "a rough figure: it takes any use to need the same average weight")
add("abstract: fewer than 6 percent, just over 18 percent", f"{ANY[0]} and {ANY[1]}", "6 and 18", ANY[0] < 6 and 18 < ANY[1] < 18.5)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["check", "computed", "printed", "result", "note"])
    w.writerows(rows)
for r in rows:
    print(" | ".join(map(str, r)))
