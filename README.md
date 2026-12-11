# Wages in Kazakhstan: regional and gender differences

Hypothesis tests on official wage statistics of Kazakhstan: did real wages change in 2025, do women earn less than men in the same region, has the gender pay gap narrowed since 2011, and do oil and gas regions pay differently from the rest.

**Tools:** Python (pandas, SciPy, statsmodels, Matplotlib), Jupyter

## Results

The questions and tests were fixed before looking at the results. Four primary tests were run and corrected together (Holm); only one of them is clearly significant, and the others are reported honestly as inconclusive.

| # | Question | Test | Result |
|---|----------|------|--------|
| Q1 | Did real wages change in 2025? (mean regional index vs 100) | one-sample t-test | **Inconclusive.** Mean index 98.4 (95% CI of the mean 96.8 to 100.0). t-test p = 0.055, Wilcoxon p = 0.042, Holm-adjusted p = 0.17. Driven partly by Atyrau (index 86.7). |
| Q2a | Do women earn less than men in the same region (2025)? | paired t-test on log wages | **Yes.** Women earn less in all 20 regions: typical women-to-men ratio 0.74 (95% CI 0.69 to 0.80), about 26% less. p = 6e-08, significant after Holm correction. |
| Q2b | Has the pay gap changed between 2011 and 2025? | paired t-test | **Inconclusive.** Gap narrowed by 2.9 points on average in 15 regions (95% CI -0.4 to 6.2), p = 0.078, Holm-adjusted p = 0.17. |
| Q3 | Do oil and gas regions (Atyrau, Mangystau, West Kazakhstan) pay differently? | Welch t-test on log wages | **Inconclusive.** The tests disagree (Welch p = 0.25, Mann-Whitney p = 0.12, exact permutation p = 0.044). The group is not homogeneous: Atyrau and Mangystau pay about 613-623 thousand KZT, West Kazakhstan 371 thousand. |

For every test the notebook reports the effect with a 95% confidence interval, an effect size (Cohen's d or Hedges' g), a check of the assumptions (Q-Q plots, Shapiro-Wilk), a non-parametric test (Wilcoxon, Mann-Whitney), a bootstrap or exact permutation check, and a power analysis. The full analysis with charts and a discussion of the limitations is in [notebooks/01_analysis.ipynb](notebooks/01_analysis.ipynb).

## Data

Official tables of the Bureau of National Statistics of Kazakhstan (stat.gov.kz), section "Wages and working conditions", dynamic series:

| File | Content | Years |
|------|---------|-------|
| `nominal_wage_by_region.xlsx` | average monthly nominal wage by region, KZT | 2011-2025 |
| `real_wage_index_by_region.xlsx` | real wage index by region, % to the previous year | 2010-2025 |
| `gender_pay_gap.xlsx` | average monthly wage of men and women by region, KZT | 2011-2025 |

The raw Excel files are in `data/raw/`, the cleaned tables in `data/processed/`.

### Data preparation

`src/prepare_data.py` turns the three Excel files into tidy CSV tables (one row per region and year). Problems found in the source files and how they are handled:

- **Inconsistent region names.** The same region is written differently in different files ("г. Астана" and "город Астана"), with trailing spaces, and some names contain Latin letters that look like Cyrillic ones. All names are normalised.
- **A mislabelled column.** In the gender table the column called "ratio of women's to men's wages" is in fact the pay gap in percent, (men - women) / men. It is recomputed from the two wages and agrees with the original within rounding (at most 0.05 points).
- **Text inside numeric cells.** Two cells say that women earned more ("на 3,5% >"); after recomputing, such cases are negative gaps. There are four negative gaps in the data.
- **Changing regional borders.** South Kazakhstan region was split in 2018; Abay, Zhetisu and Ulytau were created in 2022. The set of regions therefore differs between years, and comparisons use 2025 (20 regions and cities) or only regions that exist in both compared years.

## Limitations

- The values are regional **averages**, not individual wages, so conclusions are about regions and not about people. There are only about 20 regions (15 in the comparison over time), regions are not weighted by population, and power is low: only large effects can be detected.
- Normality is questionable in three of the four analyses; where parametric and non-parametric results disagree, the result is called inconclusive.
- The four primary tests were fixed beforehand; sensitivity checks (for example the two-region oil group) are exploratory and are not corrected for multiple testing.
- The gender gap is unadjusted for industry, occupation and hours worked, and the gender table excludes small enterprises, so it is not directly comparable with the general wage table.
- Single-year snapshots, and 2026 (partial) is not used. The real wage index of Atyrau (86.7) is unusually low and was not checked against other sources.

## Repository structure

```
data/raw/        original Excel files from stat.gov.kz
data/processed/  wages_nominal_annual.csv, real_wage_index_annual.csv, gender_wages.csv
src/             prepare_data.py
notebooks/       01_analysis.ipynb
```

## How to reproduce

```
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python src/prepare_data.py
jupyter lab                     # then open notebooks/01_analysis.ipynb and run all cells
```

## About this project

The data preparation script and the analysis notebook were developed with the help of Claude (Anthropic) as an assistant. I ran, checked and adapted everything, and the conclusions are my own.
