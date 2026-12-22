# Choices the paper leaves open

Each is a line of `config/switches.yml` unless marked "fixed". `out/main_by_choice.tsv` gives the main share under all eight
combinations of S1, S2 and S4 in one run, so a holder of the data sees at once what each choice does. "WP" is the working
paper.

**S1. Baseline sample.** The paper keeps firms whose answers on the five technologies are not wholly missing or unknown (WP PDF p. 14). Default `any`: at least one of the five items has an answer other than Don't Know.
Other: `all`, five answers.

**S2. Denominator of "any use".** The paper leaves out firms that answered Don't Know or left the item blank (note of Figure
1). It does not say what happens to a firm with no use on some items and Don't Know on others. Default `complete`: such a
firm leaves the denominator, since it may use the technology it did not know about. Other: `any_answered`, it counts as no
use. The second gives a lower share. A firm with a use on one item and Don't Know on another counts as a user under both. To
leave out every firm with an unknown item, users too, set S1 to `all`. The second option also has a sentence on its side:
Section 3.3 speaks of "the share of firms in the baseline sample".

**S3. What counts as use (fixed).** The three "In use" answers (note of Figure 1). Testing is apart. The full list of answers
was read in the Census Bureau's public table 3C of the technology module.

**S4. Which firms the weights refer to. The default differs from the plan.** Endnote 9 builds the strata from the firms in the 2017 LBD
and the final sample of ABS firms (WP PDF p. 35). The plan read "final sample" as the 447,000 firms of the baseline sample. Table 1
does not allow that. Such weights would bring the baseline sample back to the number of firms in the LBD. Table 1 prints
4,050,000 for it, against 5,180,000 for the linked sample, and the public count of employer firms in 2017 is 5,246,978. The
average weight is the same in both samples (9.04 and 9.06). The mean employment says the same: weights by size class,
computed on the baseline sample, would bring it near the mean of all firms (24.29 in the public count), and Table 1 prints
20.77. So each firm carries one weight, computed on the 573,000 linked firms. The paper never says so in words, and prints no
total for Figure 1 itself. Default `linked`. Others: `baseline`, `supplied` (a weight column in the data).

**S5. Rule of Table 3 (an extra output).** The note divides by all firms, then scales the result up to the number of firms with a known answer or
Don't Know. The program writes the share before scaling and under two readings: scaled to firms with any
answer, Don't Know included, and scaled to firms with a known answer.

**S6. Empty strata (fixed).** Not treated in the paper. LBD strata with no surveyed firm, and surveyed firms with no stratum,
are counted in `counts.tsv` and left out. Strata are never merged.

**S7. Firms that test a technology and have Don't Know on another.** Added here. "Any testing" is testing at least one
technology and using none of the five: Section 3.3 says so, and Figure 1 agrees (2.0 percent by employment for any testing,
4.3 for machine learning alone). Default `same_base`: the denominator of any use. Other: `observed`, an observed test counts.

**S8. Firms with zero employment in the LBD.** Added here. The size classes start at one employee. Default `drop`: no
stratum, no weight. Other: `smallest`, the class of 1 to 4.

**S9. Size and age classes (in `config/strata.yml`).** The paper names 12 and 12 "used in the BDS". The Bureau's release that
ends in 2014 has 12 size classes. The 2023 release has 10. Both have 12 age classes, the last being "left censored": firms
already there when the LBD starts, in 1976. Without a column for it, age 41 or more in 2017 (2017 less 1976). Endnote 15 of
the article speaks of 42.

**S10. A sentence of Table 1 read as a slip (fixed).** Its note says the samples of columns 2 to 4 hold only firms with owner
information born in 1997 or later. Column 2 is the baseline sample, and Section 3.1 gives it no such limit. Its weighted mean
age is 15.94 years, and 8.66 in column 3, where the limit does apply. We read "columns 3 to 5".

**S11. Sector of a firm with several (outside the program).** The strata need one sector per firm. Endnote 9 does not say how
it is chosen. The note of Table 3 does for its industries: largest payroll, then most employment. The LBD file must arrive
with the sector already chosen.
