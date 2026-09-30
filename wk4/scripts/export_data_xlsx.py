"""Write the final processed panels used in the week-4 analyses to wk4/wk4_processed_data.xlsx (two tabs).

These are the yield levels (%) fed into the tests; each test standardizes its own sample or window internally.
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from wk4_common import WK4, TSY_LONG_COLS, load_jkv, load_treasury, load_treasury_cmt_long

OUT = WK4 / "wk4_processed_data.xlsx"
FONT, BOLD = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True)
TITLE = Font(name="Arial", size=12, bold=True)
HEAD_FILL = PatternFill("solid", fgColor="172554")
HEAD_FONT = Font(name="Arial", size=10, bold=True, color="FFFFFF")
THIN = Border(bottom=Side(style="thin", color="BBBBBB"))


def write_sheet(ws, title, notes, columns, rows, number_format, first_numeric):
    ws["A1"] = title
    ws["A1"].font = TITLE
    for i, line in enumerate(notes, 2):
        ws.cell(row=i, column=1, value=line).font = FONT
    hr = len(notes) + 3
    for j, name in enumerate(columns, 1):
        c = ws.cell(row=hr, column=j, value=name)
        c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, Alignment(horizontal="center"), THIN
    for i, row in enumerate(rows, hr + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            c.font = FONT
            if j == 2:
                c.number_format = "yyyy-mm-dd"
            elif j >= first_numeric:
                c.number_format = number_format
    ws.freeze_panes = ws.cell(row=hr + 1, column=first_numeric)
    for j in range(1, len(columns) + 1):
        ws.column_dimensions[get_column_letter(j)].width = 11
    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 12
    if first_numeric == 4:
        ws.column_dimensions["C"].width = 30


def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "JKV"
    dates, y = load_jkv()
    tenors = [3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120]
    write_sheet(ws, "JKV panel: CRSP unsmoothed Fama–Bliss zero-coupon yields (% p.a.)", [
        "Source: Jungbacker, Koopman & van der Wel (2014), JAE Data Archive, jkv-data.zip (UnsmFB_70-09.txt); identical to our file.",
        "Sample: 1970-01 to 2009-12, month-end, T = 480; 17 tenors in months, none missing. Used as the primary panel.",
        "Processing: none beyond reading the file. Each test standardizes its own sample or window (mean 0, s.d. 1 per tenor).",
    ], ["Month", "Date"] + [f"{m}M" for m in tenors],
        [[d.strftime("%Y-%m"), d.to_pydatetime().date()] + [float(v) for v in r] for d, r in zip(dates, y)], "0.000", 3)

    ws = wb.create_sheet("Treasury")
    d_long, y_long = load_treasury_cmt_long()
    d_gov, _ = load_treasury()
    gov_dates = dict(zip(d_gov.dt.to_period("M"), d_gov))
    rows = []
    for d, r in zip(d_long, y_long):
        m = d.to_period("M")
        from_gov = m >= pd.Period("1990-01", "M")
        date = gov_dates[m] if from_gov else d
        src = "treasury.gov par yield curve" if from_gov else "Treasury CMT archive (Fed H.15)"
        rows.append([str(m), date.to_pydatetime().date(), src] + [float(v) for v in r])
    labels = {"m3": "3M", "m6": "6M", "m12": "1Y", "m24": "2Y", "m36": "3Y", "m60": "5Y", "m84": "7Y", "m120": "10Y"}
    write_sheet(ws, "U.S. Treasury par yield curve (CMT), month-end (% p.a., bond-equivalent)", [
        "Sources: treasury.gov Daily Treasury Par Yield Curve Rates from 1990-01 (the site has nothing earlier); before 1990 the same "
        "Treasury CMT rates from the Fed's H.15 archive (identical to treasury.gov on every overlapping month).",
        "Sample: 1981-09 to 2026-08, T = 540 ('Treasury 1981–2026'). The 'Treasury 1990–2026' sample is the rows from 1990-01 (T = 440).",
        "Tenors: the 8 present throughout. Dropped, not interpolated: 1M (from 2001), 1.5M/2M/4M (after 2018), 20Y (gap 1987–93), "
        "30Y (gap 2002–06).",
        "Processing: last trading day of each month; no filling. Each test standardizes its own sample or window.",
    ], ["Month", "Date", "Source"] + [labels[c] for c in TSY_LONG_COLS], rows, "0.00", 4)
    wb.save(OUT)
    print(f"wrote {OUT.name}: JKV {y.shape}, Treasury {y_long.shape}")


if __name__ == "__main__":
    main()
