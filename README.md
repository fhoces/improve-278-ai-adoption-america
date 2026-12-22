# Improvement of "AI Adoption in America: Who, What, and Where" (McElheran, Li, Brynjolfsson, Kroff, Dinlersoz, Foster and Zolas)

Journal of Economics & Management Strategy 33(2), 2024 (NBER Working Paper 31788, October 2023).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. It is Python code, written
from the paper by the census project, from the confidential survey and register files to the main share of firms using AI (5.8 percent).
The code has never been run on the study's data. It is tested on made-up files, and a few checks use public tables and the paper's own
printed numbers. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1111/jems.12576 (article) and http://www.nber.org/papers/w31788 (working paper). The authors
  published no code and no data. Section 2 of the report lists the places searched.
- **2018 Annual Business Survey (ABS), digital technology module, and 2017 Longitudinal Business Database (LBD)**: confidential Census
  Bureau microdata, open to approved projects in the Federal Statistical Research Data Centers
  (https://www.census.gov/about/adrm/fsrdc.html).
- **Public Census tables** (only for the plausibility checks): the addresses, sizes and checksums are in `improved/inputs/SOURCES.tsv`.
  Download the three that `code/public_tables.py` reads into `improved/inputs/`.

## Running

Python 3.11 with pandas, numpy, PyYAML and openpyxl. From `improved/`:

    python3 test/test_adoption.py          # made-up files, no data needed
    python3 code/printed_checks.py         # the paper's printed numbers against each other, no data needed
    python3 code/public_tables.py --abs inputs/abs17_table3c_businesstech_empsize.xlsx --bds inputs/bds2023_sec_fa_fz.csv --bds-total inputs/bds2023.csv --out out

The run on the confidential data is in `improved/README.md`.
