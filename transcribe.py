"""Transcribe the Source Data sheets used here from the paper's Source Data workbook
(sources/Source Data.xlsx, Source Data file of Acari et al. 2024, from the PMC Open Access bucket)
into plain CSV files, one per sheet, keeping every row and the stored value of every cell.

Run once:  python transcribe.py   (needs openpyxl and the workbook in sources/; the CSVs are committed)
"""
import csv
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
wb = openpyxl.load_workbook(HERE / "sources" / "Source Data.xlsx", data_only=True)


def write(name, header, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def simple(sheet, name, first_row=2):
    """Sheets with one header row: keep the header, add the sheet row number."""
    ws = wb[sheet]
    header = [c.value for c in ws[1]]
    rows = []
    for r in range(first_row, ws.max_row + 1):
        vals = [ws.cell(r, c).value for c in range(1, ws.max_column + 1)]
        if all(v is None for v in vals):
            continue
        rows.append([r] + ["" if v is None else repr(v) if isinstance(v, float) else v for v in vals])
    cols = []
    for c, h in enumerate(header, 1):
        h = "" if h is None else str(h)
        cols.append(f"{h} [{get_column_letter(c)}]")
    write(name, ["sheet_row"] + cols, rows)


simple("Fig 2I", "source_data_fig2I.csv")
simple("Fig 3C", "source_data_fig3C.csv")
simple("Fig 3D", "source_data_fig3D.csv")
simple("Fig 4A", "source_data_fig4A.csv")
simple("Fig 4B", "source_data_fig4B.csv")
simple("Fig 5C", "source_data_fig5C.csv")

# Fig 4C: three header rows (storage type, unit, time); data in rows 4-13; column I is empty
ws = wb["Fig 4C"]
cols, letters = [], []
for c in range(1, ws.max_column + 1):
    t = ws.cell(3, c).value
    if t is None:
        continue
    kind = "Short-term (days)" if c <= 8 else "Long-term (months)"
    cols.append(f"{kind} {t} [{get_column_letter(c)}]")
    letters.append(c)
write("source_data_fig4C.csv", ["sheet_row"] + cols,
      [[r] + [repr(float(ws.cell(r, c).value)) for c in letters] for r in range(4, 14)])

# Fig 5B: header rows 1-5 (Sample No, Control/Sensor, Corr. SI, blank, sample number); data rows 7-16
ws = wb["Fig 5B"]
cols = []
for c in range(1, 61):
    s = ws.cell(5, c).value
    kind = "Control" if c % 2 == 1 else "Sensor"
    cols.append(f"Sample {s} {kind} [{get_column_letter(c)}]")
write("source_data_fig5B.csv", ["sheet_row"] + cols,
      [[r] + [repr(float(ws.cell(r, c).value)) for c in range(1, 61)] for r in range(7, 17)])

# Fig 5D and Fig SI2A: header in row 5, data from row 6
for sheet, name in [("Fig 5D", "source_data_fig5D.csv"), ("Fig SI2A", "source_data_figSI2A.csv")]:
    ws = wb[sheet]
    header = []
    for c in range(1, ws.max_column + 1):
        h = ws.cell(5, c).value
        header.append(f"{'' if h is None else h} [{get_column_letter(c)}]")
    rows = []
    for r in range(6, ws.max_row + 1):
        vals = [ws.cell(r, c).value for c in range(1, ws.max_column + 1)]
        if all(v is None for v in vals):
            continue
        rows.append([r] + ["" if v is None else v for v in vals])
    write(name, ["sheet_row"] + header, rows)
print("written")
