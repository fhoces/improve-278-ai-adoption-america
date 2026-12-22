# Code for the main number of "AI Adoption in America: Who, What, and Where"

McElheran, Li, Brynjolfsson, Kroff, Dinlersoz, Foster and Zolas, Journal of Economics & Management Strategy 33(2), 2024,
https://doi.org/10.1111/jems.12576

Report of the improvement and its checks: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

**This code has never been run on the authors' data.** The authors published no code, and the data are confidential Census
Bureau microdata. The census project wrote the code from the paper on 22 December 2026 and tested it on made-up files only.

## What it does

`code/adoption.py` links the 2018 Annual Business Survey (ABS) to the 2017 Longitudinal Business Database (LBD). It marks
firms that use any of the five AI-related technologies, keeps the baseline sample, weights by sector, size and age, and gives
the share of firms that used AI, which the paper prints as 5.8 percent, and 18.2 weighted by employment.

| Output | Content |
|---|---|
| `figure1.tsv` | the numbers in the boxes of Figure 1: use and testing, each technology and any of the five |
| `figure1_bars.tsv` | the bars of Figure 1: unweighted firms by answer |
| `counts.tsv` | firms at each stage, weighted totals and means of Table 1, the mean of Table 3 |
| `main_by_choice.tsv` | the main share under eight combinations of the open choices |
| `strata.tsv` | LBD firms, surveyed firms and weight in each stratum |

## How to use it on the data

You need an approved project in a Federal Statistical Research Data Center (https://www.census.gov/about/adrm/fsrdc.html).

1. Prepare two files, each with one row per firm. The program does not build them.
   - Survey file: one column per technology, holding one code for the answer. If the answers are check boxes in several
     columns, join them first.
   - LBD file: every employer firm of 2017, not only the surveyed ones, with employment, age and one sector. If your extract has
     one row per establishment, sum employment by firm first. For a firm with several sectors, the note of Table 3 takes the
     industry with the largest payroll, and in a tie the one with the most employment.
2. In `config/variables.yml`, replace each FILL_IN with the real file, variable or answer code. The program stops while one is
   left, or when it meets a code that is not listed. Identifiers should be text or whole numbers, and must be
   written the same way in both files (leading zeros count). Put codes in quotes. Paths start from the folder where you run.
3. Look at `config/strata.yml` (classes) and `config/switches.yml` (open choices, explained in `switches.md`).
4. Run, from this folder (it needs Python with pandas, numpy and PyYAML; pyarrow only for parquet files):

```
python3 code/adoption.py --variables config/variables.yml --strata config/strata.yml --switches config/switches.yml --out results
```

5. Compare with `targets.md`. `strata.tsv` and the counts can disclose confidential information: the Bureau must review them.

## What runs without the data

```
python3 test/test_adoption.py
python3 code/printed_checks.py
python3 code/public_tables.py --abs inputs/abs17_table3c_businesstech_empsize.xlsx --bds inputs/bds2023_sec_fa_fz.csv --bds-total inputs/bds2023.csv --out out
```

The third needs three public Census files. `inputs/SOURCES.tsv` gives their addresses. Python 3.11, pandas 2.2.3, numpy 1.26.4,
PyYAML 6.0.2 and, for the third, openpyxl.
