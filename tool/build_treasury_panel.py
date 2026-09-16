"""Build combined daily and month-end Treasury par-yield panels offline."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "treasury_par_yield_curve"
DERIVED = ROOT / "data" / "derived"

SOURCE_COLUMNS = [
    "Date", "1 Mo", "1.5 Month", "2 Mo", "3 Mo", "4 Mo", "6 Mo",
    "1 Yr", "2 Yr", "3 Yr", "5 Yr", "7 Yr", "10 Yr", "20 Yr", "30 Yr",
    "source_year",
]
OUTPUT_COLUMNS = [
    "date", "m1", "m1_5", "m2", "m3", "m4", "m6", "m12", "m24",
    "m36", "m60", "m84", "m120", "m240", "m360", "source_year",
]


def main() -> None:
    files = sorted(RAW.glob("treasury_par_yields_[0-9][0-9][0-9][0-9].csv"))
    if not files:
        raise FileNotFoundError(f"No annual Treasury CSV files found in {RAW}")

    frames = []
    for path in files:
        frame = pd.read_csv(path)
        frame["Date"] = pd.to_datetime(frame["Date"], errors="raise")
        frame["source_year"] = int(path.stem[-4:])
        frames.append(frame)

    daily = (
        pd.concat(frames, ignore_index=True)
        .reindex(columns=SOURCE_COLUMNS)
        .sort_values("Date")
        .drop_duplicates("Date")
    )
    daily.columns = OUTPUT_COLUMNS
    if not daily["date"].is_unique:
        raise ValueError("Daily Treasury dates are not unique")

    monthly = (
        daily.set_index("date")
        .groupby(daily.set_index("date").index.to_period("M"))
        .tail(1)
        .reset_index()
    )
    if not monthly["date"].dt.to_period("M").is_unique:
        raise ValueError("Month-end Treasury observations are not unique")

    DERIVED.mkdir(parents=True, exist_ok=True)
    daily.to_csv(DERIVED / "treasury_par_yields_daily_1990_2026.csv", index=False)
    monthly.to_csv(DERIVED / "treasury_par_yields_monthly_1990_2026.csv", index=False)
    print(
        f"Treasury panels built: {len(daily)} daily rows and "
        f"{len(monthly)} month-end rows, {daily.date.min().date()} to "
        f"{daily.date.max().date()}"
    )


if __name__ == "__main__":
    main()
