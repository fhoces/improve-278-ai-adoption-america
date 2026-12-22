# Improvement report: AI Adoption in America: Who, What, and Where

| | |
|---|---|
| Study | AI Adoption in America: Who, What, and Where |
| Authors | Kristina McElheran, J. Frank Li, Erik Brynjolfsson, Zachary Kroff, Emin Dinlersoz, Lucia Foster and Nikolas Zolas, 2024 |
| Version used | Journal of Economics & Management Strategy 33(2), https://doi.org/10.1111/jems.12576, and NBER Working Paper 31788 (October 2023), http://www.nber.org/papers/w31788. The census score was given on the working paper |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code written by the census project, never run on the study's data, which are confidential; mark "our code" |
| Date | 22 December 2026 |
| Done by | Claude Opus 5.6 (searches, code, checks, report), from a plan written by Claude Fable 5.2 on 20 November 2026, under the census project's improvement protocol. A second agent (Claude Opus 5.6) checked and corrected the work on the same day |
| Cost | 5.01 dollars at API list prices: 2.59 for the searches, the code and its checks and 2.42 for the second check, both of 22 December |

## 1. Summary
The paper measures how many US firms used AI in 2017. Its main result is that 5.8 percent of firms used at least one of five
AI-related technologies (18.2 percent when firms are weighted by employment). The authors published no code, and the data are
confidential. This work adds Python code from the two confidential files to that share. The code has never been run on them,
so it has not reproduced the 5.8 percent. The study moves from 3 to 4 of 7: code now exists, but nobody outside a research
data center can run it to the result.

## 2. What the authors published
The article and the working paper only. The data availability statement of the article says that the study relies on
confidential microdata, open to approved projects in the Federal Statistical Research Data Centers. It names no code. Places
looked at on 22 December 2026:

- The article's page: no supplement and no link to code.
- The NBER page and the Census Bureau's page of the working paper (CES-WP-23-48): the paper only.
- The home pages of Kristina McElheran and Erik Brynjolfsson: links to the article or the working paper, no code. A page on
  this study linked from the first of them no longer exists.
- GitHub (repositories, by title), OSF, Harvard Dataverse, Zenodo and DataCite, by title: nothing of the authors.
- openICPSR: its search page answered with an error. DataCite, which registers identifiers of data deposits, has none with
  this title.
- The pages of the other five authors were not looked at.

The Census Bureau publishes tables from the same survey questions (2018 ABS, digital technology module). They give each
technology apart. They cannot give the share of firms that use any of the five, and they do not hold the 5.8 percent. We do
not count them as files of this study.

## 3. What was improved
- `code/adoption.py` goes from the two confidential files to the main share. It links the survey to the business register,
  marks use and testing of the five technologies, keeps the baseline sample and builds the weights by sector, firm size and
  firm age. It writes every number in the boxes and bars of Figure 1, the counts and means of Table 1 (columns 1 and 2) and
  the mean of Table 3. It also writes the main share under eight combinations of the choices the paper leaves open.
- `config/` holds the names and codes a holder of the data must fill in, the strata and the choices.
- `code/printed_checks.py` tests the paper's printed numbers against each other.
- `code/public_tables.py` sets public Census tables beside Figure 1 and Table 1.

## 4. How it was checked
The agent that wrote the code ran all checks, and the second agent ran them again. No check uses the study's data. No result
here reproduces the 5.8 percent.

- **Article against working paper: passed.** The main numbers and all 30 cells of Table 1 are the same. The working paper
  gives the baseline sample once as 474,000 (introduction, PDF p. 3). The article has 447,000 there, as in Table 1. The boxes
  inside Figure 1 were read in the working paper only.
- **Tests on made-up files: 80 of 80 passed.** They include shares worked out by hand under each choice, and a second program
  with plain loops that gives the same shares on four random files. The second agent put 14 errors into the code on purpose,
  and each was caught by at least one test.
- **One error found and corrected in the second check.** With the optional mark for firms that already existed when the
  register starts, a firm with no age lost its weight and left the share. Old firms often are large, so the share by
  employment could move a lot. They now keep their weight. No number in this report depended on it. The program also stops
  when no firm links.
- **The steps of the instructions: passed.** The second agent followed the README on the made-up files, from the empty
  configuration to the results. The README did not say that the register file needs one row per firm, how to get there from
  establishments, or how to choose the sector of a firm with several. It does now.
- **Printed numbers against each other: 11 of 13 agree.** The 5.8 and 18.2 percent lie between the largest single technology
  and the sum of the five (2.9 to 9.3, and 9.6 to 31.3). The two that differ:

| Item | Printed | Compared with |
|---|---|---|
| Firms in the unweighted linked sample that used any AI (Section 3.2) | 2% | 2.6%, machine learning alone: about 14,700 firms in the bars of Figure 1, of 573,000 |
| Firms testing voice recognition (Figure 1) | 0.2% | About 0.7%, from about 3,400 firms in its bar and the ratio of the other rates to their bars |

  The first is a real gap in the paper, in both versions, and not a matter of definition. The bars and the 2 percent have the
  same base, all 573,000 linked firms, which is the widest one. The bars leave out Don't Know. Any use cannot be lower than
  machine learning alone. Measured in pixels, the bars give 14,645 firms, 2.56 percent. Other numbers of the paper point to
  about 5 percent: 34,000 firms use AI or robotics (Figure 4), 1.3 percent use robotics, and 57.5 percent of these use AI
  (Section 3.5). That gives 5.4 percent if these shares are unweighted, which the paper does not say. The second looks like a
  slip in the figure: the public table gives 0.66 percent. Neither is part of the chain to the 5.8 percent.

- **The weights: the printed numbers settle a doubt.** Endnote 9 can be read as weights computed on the baseline sample or on
  the linked sample. Weights on the baseline sample would bring it back to about the number of firms in the register. Table 1
  prints 4,050,000 weighted firms for it, and 5,180,000 for the linked sample. The public count of employer firms in 2017 is
  5,246,978. The average weight is the same in both samples (9.04 and 9.06). The mean employment agrees: weights computed on
  the baseline sample would bring it near that of all firms (24.29 in the public count), and Table 1 prints 20.77. These
  numbers rule out the baseline reading for Table 1. The paper prints no weighted total for Figure 1, so for the 5.8 percent
  we infer the same weights. The code computes them on the linked sample.
- **Public survey tables against Figure 1: agree in part.** This is a plausibility check, with the survey's own weights and
  not the authors'. Percent of firms, Don't Know left out:

| Technology | Use, public table | Use, Figure 1 | Testing, public table | Testing, Figure 1 |
|---|---|---|---|---|
| Automated guided vehicles | 0.87 | 0.8 | 0.20 | 0.2 |
| Machine learning | 2.85 | 2.9 | 0.66 | 0.9 |
| Machine vision | 1.80 | 1.8 | 0.35 | 0.4 |
| Natural language processing | 1.25 | 1.3 | 0.37 | 0.5 |
| Voice recognition | 2.48 | 2.5 | 0.66 | 0.2 |

  Use agrees to the printed decimal in four of the five, and testing in two. The use rates weighted by employment are higher
  in the public table for all five:

| Technology | Use by employment, public table | Figure 1 | Jobs in using firms, public table (millions) | The same in Figure 1, at most |
|---|---|---|---|---|
| Automated guided vehicles | 6.00 | 2.5 | 4.29 | 2.15 |
| Machine learning | 11.95 | 8.5 | 8.26 | 7.20 |
| Machine vision | 9.00 | 5.1 | 6.17 | 4.34 |
| Natural language processing | 8.56 | 5.6 | 5.87 | 4.76 |
| Voice recognition | 10.67 | 9.6 | 7.48 | 8.13 |

  **The cause is open.** Part of it can be a different set of firms. The public tables leave out nonprofit firms and firms
  owned by another domestic company (the Bureau's methodology page). The paper names no such limit. Its baseline sample
  stands for about 84 million jobs, and the public table has 69 to 72 million with a known answer. More jobs without AI would
  lower the paper's rates. That is not enough for four of the five: the paper's rates also imply fewer jobs in the using
  firms. A few very large firms could make that difference, but no public document shows it. Keeping Don't Know in the public
  base does not close the gap either.

## 5. What it does not do
- It does not reproduce the 5.8 percent or any other number of the paper.
- It covers the main share, Figure 1 and parts of Tables 1 and 3. It does not cover the figures by size and sector, which use
  imputed answers, nor the regressions, the startup results or the maps.
- It does not build the firm file of the register from establishments. The README says what that file must hold.
- It does not know the names or codes of the confidential files. The configuration may not fit their real layout.
- The public tables do not confirm the main number. They only bound it, between 2.85 and 9.25 percent, and for a somewhat
  different set of firms.

## 6. Choices the paper does not state
All are in `switches.md` and `out/choices.tsv`. The ones that can move the main number:

- Baseline sample: at least one of the five questions answered. Switch: `s1_baseline`.
- Firms with no use on some questions and Don't Know on others: left out of the denominator. Switch: `s2_denominator`.
- Weights: computed on the linked sample (section 4). The written plan had the baseline sample. Switch: `s4_weights`.
- Firms with zero employment in the register: no weight. Switch: `s8_zero_employment`.
- Sector of a firm with several: the holder of the data must choose it before the run. Endnote 9 gives no rule. File:
  `README.md`.
- Size and age classes: 12 and 12, as in the Census Bureau's release that ends in 2014. The 2023 release has 10 size classes.
  File: `config/strata.yml`.
- The note of Table 1 says that columns 2 to 4 hold only firms born in 1997 or later. We read "columns 3 to 5", because the
  text gives the baseline sample no such limit.

## 7. How to get the data
- 2018 Annual Business Survey and 2017 Longitudinal Business Database: Census Bureau, confidential. They are open to approved
  projects in the Federal Statistical Research Data Centers (https://www.census.gov/about/adrm/fsrdc.html). Nothing was
  requested or obtained.
- Public tables for the plausibility check: Census Bureau. `inputs/SOURCES.tsv` gives the addresses. They are not included.

A holder of the data can compare with `targets.md`. We propose to call it a match when the share rounds to 5.8 percent.

## 8. How to run it
Python 3.11, pandas 2.2.3, numpy 1.26.4, PyYAML 6.0.2 and openpyxl 3.1.5. From the folder `improved/`:

```
python3 code/adoption.py --variables config/variables.yml --strata config/strata.yml --switches config/switches.yml --out results
python3 test/test_adoption.py
python3 code/printed_checks.py
python3 code/public_tables.py --abs inputs/abs17_table3c_businesstech_empsize.xlsx --bds inputs/bds2023_sec_fa_fz.csv --bds-total inputs/bds2023.csv --out out
```

The first needs the confidential data and stops until `config/variables.yml` is filled in. The second and third need no data.
The fourth needs three public files.

## 9. Files
`README.md`; `code/`, three programs and the typed numbers of Figure 1; `config/`, names, strata and choices; `switches.md`,
the open choices with reasons; `targets.md`, the printed numbers to compare with; `out/`, the choices and the results of the checks;
`test/`, the tests, the program that makes a small made-up example, and the result; `inputs/`, the
list of public files, without the files. The authors published no code or data, so nothing of theirs is included.
