# Wages in Kazakhstan: regional and gender differences

A hypothesis-testing project on official wage statistics of Kazakhstan: did real wages change, do women earn less than men in the same region, and do oil and gas regions pay differently from the rest.

**Status:** in progress. Data preparation is done; the statistical analysis is the next step.

**Tools:** Python (pandas, SciPy, statsmodels), Jupyter

## Questions

| # | Question | Test |
|---|----------|------|
| 1 | Did real wages change in 2025? Is the average regional real wage index different from 100? | one-sample t-test |
| 2 | Do women earn less than men in the same region (2025)? Has the gap changed since 2011? | paired t-test |
| 3 | Do oil and gas regions (Atyrau, Mangystau, West Kazakhstan) pay differently from the other regions? | Welch t-test, permutation test |

For every test: check of assumptions (normality, equal variances), effect size (Cohen's d) with confidence interval, a non-parametric alternative (Wilcoxon, Mann-Whitney), a bootstrap or permutation check, and a correction for testing several hypotheses (Holm).

## Data

Official tables of the Bureau of National Statistics of Kazakhstan (stat.gov.kz), section "Wages and working conditions", dynamic series:

| File | Content | Years |
|------|---------|-------|
| `nominal_wage_by_region.xlsx` | average monthly nominal wage by region, KZT | 2011-2025 |
| `real_wage_index_by_region.xlsx` | real wage index by region, % to the previous year | 2010-2025 |
| `gender_pay_gap.xlsx` | average monthly wage of men and women by region, KZT | 2011-2025 |

The raw Excel files are in `data/raw/`, the cleaned tables in `data/processed/`.

### What the preparation script does

`src/prepare_data.py` turns the three Excel files into tidy CSV tables (one row per region and year). Problems found in the source files and how they are handled:

- **Inconsistent region names.** The same region is written differently in different files ("г. Астана" and "город Астана"), with trailing spaces, and some names contain Latin letters that look like Cyrillic ones. All names are normalised.
- **A mislabelled column.** In the gender table the column called "ratio of women's to men's wages" is in fact the pay gap in percent, (men - women) / men. It is recomputed from the two wages and agrees with the original within rounding (at most 0.05 points).
- **Text inside numeric cells.** Two cells say that women earned more ("на 3,5% >"); after recomputing, such cases are negative gaps. There are four negative gaps in the data.
- **Changing regional borders.** South Kazakhstan region was split in 2018; Abay, Zhetisu and Ulytau were created in 2022. The set of regions therefore differs between years, and comparisons use 2025 (20 regions and cities) or only regions that exist in both compared years.

### Limitations of the data

- The values are regional **averages**, not individual wages, so conclusions are about regions and not about people. There are only about 20 regions, so samples are small.
- The gender table excludes small enterprises (a note in the source file), so it is not directly comparable with the general wage table.
- Data for 2026 is partial and is not used.

## Repository structure

```
data/raw/        original Excel files from stat.gov.kz
data/processed/  wages_nominal_annual.csv, real_wage_index_annual.csv, gender_wages.csv
src/             prepare_data.py
```

## How to reproduce

```
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python src/prepare_data.py
```

## About this project

The data preparation script was developed with the help of Claude (Anthropic) as an assistant. I ran, checked and adapted it, and the analysis and conclusions are my own.
