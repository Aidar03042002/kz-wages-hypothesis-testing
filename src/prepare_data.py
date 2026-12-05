"""Turn the raw stat.gov.kz Excel files into tidy CSV tables.

Input (data/raw/), downloaded from the Bureau of National Statistics, section
"Wages and working conditions" -> "Dynamic series":
    nominal_wage_by_region.xlsx      average monthly nominal wage by region (2010-2026)
    real_wage_index_by_region.xlsx   real wage index by region (2010-2026)
    gender_pay_gap.xlsx              average monthly wage of men and women by region (2011-2025)

Output (data/processed/):
    wages_nominal_annual.csv      region, region_type, year, wage_kzt
    real_wage_index_annual.csv    region, region_type, year, real_index_pct
    gender_wages.csv              region, region_type, year, wage_men, wage_women, gap_pct

Run from the repository root:

    python src/prepare_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"

NATIONAL = "Республика Казахстан"
CITIES = ["Астана", "Алматы", "Шымкент"]

# The source files mix Latin and Cyrillic look-alike letters in some region names
# (for example a Latin "a" inside "Костанайская"). Map them to Cyrillic.
LOOKALIKES = str.maketrans({
    "a": "а", "c": "с", "o": "о", "e": "е", "p": "р", "x": "х", "y": "у",
    "A": "А", "C": "С", "O": "О", "E": "Е", "P": "Р", "X": "Х", "B": "В",
    "H": "Н", "K": "К", "M": "М", "T": "Т",
})


def clean_region(name):
    name = str(name).translate(LOOKALIKES)
    name = " ".join(name.split())                       # trailing and double spaces
    for prefix in ("город ", "г. "):                     # "город Астана" / "г. Астана" -> "Астана"
        if name.startswith(prefix):
            name = name[len(prefix):]
    return name


def region_type(name):
    if name == NATIONAL:
        return "national"
    if name in CITIES:
        return "city"
    return "region"


def read_period_sheet(path, value_name):
    """Sheet 'период': one block of 5 columns per year (Jan-Mar, Jan-Jun, Jan-Sep, Jan-Dec,
    whole year). Keep the whole-year column."""
    raw = pd.read_excel(path, sheet_name="период", header=None)

    def is_year(v):
        return isinstance(v, (int, float)) and pd.notna(v) and 1990 < v < 2100

    year_row = next(i for i in range(len(raw)) if raw.iloc[i, 1:].apply(is_year).any())
    label_row = year_row + 1

    years = raw.iloc[year_row].ffill()                   # the year sits over the first column of its block
    labels = raw.iloc[label_row].astype(str).str.strip()
    annual_cols = [j for j in range(1, raw.shape[1]) if labels.iloc[j] == "за год"]

    rows = []
    for i in range(label_row + 1, len(raw)):
        region = raw.iloc[i, 0]
        if pd.isna(region) or str(region).startswith("*"):
            continue
        region = clean_region(region)
        for j in annual_cols:
            value = pd.to_numeric(raw.iloc[i, j], errors="coerce")   # "-" (no such region yet) -> NaN
            if pd.notna(value):
                rows.append({"region": region, "year": int(years.iloc[j]), value_name: float(value)})
    out = pd.DataFrame(rows)
    out.insert(1, "region_type", out["region"].map(region_type))
    return out.sort_values(["region", "year"]).reset_index(drop=True)


def read_gender(path):
    """One block of 3 columns per year: men, women, ratio. The 'ratio' column is in fact the
    gap in percent, and in two cells it is text ('women earn 3.5% more'). We ignore it and
    recompute the gap from the two wages: gap = (men - women) / men * 100."""
    raw = pd.read_excel(path, header=None)
    year_cols = {j: int(v) for j, v in raw.iloc[2].items() if pd.notna(v) and isinstance(v, (int, float))}

    rows = []
    for i in range(4, len(raw)):
        region = raw.iloc[i, 0]
        if pd.isna(region) or str(region).startswith("*"):
            continue
        region = clean_region(region)
        for j, year in year_cols.items():
            men = pd.to_numeric(raw.iloc[i, j], errors="coerce")
            women = pd.to_numeric(raw.iloc[i, j + 1], errors="coerce")
            if pd.notna(men) and pd.notna(women):
                rows.append({"region": region, "year": year,
                             "wage_men": float(men), "wage_women": float(women)})
    out = pd.DataFrame(rows)
    out["gap_pct"] = (out["wage_men"] - out["wage_women"]) / out["wage_men"] * 100
    out.insert(1, "region_type", out["region"].map(region_type))
    return out.sort_values(["region", "year"]).reset_index(drop=True)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    nominal = read_period_sheet(RAW_DIR / "nominal_wage_by_region.xlsx", "wage_kzt")
    real = read_period_sheet(RAW_DIR / "real_wage_index_by_region.xlsx", "real_index_pct")
    gender = read_gender(RAW_DIR / "gender_pay_gap.xlsx")

    nominal.to_csv(OUT_DIR / "wages_nominal_annual.csv", index=False)
    real.to_csv(OUT_DIR / "real_wage_index_annual.csv", index=False)
    gender.to_csv(OUT_DIR / "gender_wages.csv", index=False)

    for name, d in (("nominal wages", nominal), ("real wage index", real), ("gender wages", gender)):
        print(f"{name}: {len(d)} rows, {d['region'].nunique()} regions, "
              f"years {d['year'].min()}-{d['year'].max()}")
    print("Files written to", OUT_DIR)


if __name__ == "__main__":
    main()
