"""Search every numeric run of at least 8 cells in every sheet of the Source Data workbook
(sources/Source Data.xlsx, not committed) for 8 consecutive cells equal to a + b * draw, with draws
from the first 20,000 values of MATLAB's rand and randn after rng(0) (positions 0-19,991), a and b
free (least squares), and every cell within half its printed step.  Writes screen/window_search.txt.
Run:  python window_search.py   (needs numpy, openpyxl; about a minute)"""
import re
from collections import OrderedDict
from pathlib import Path

import numpy as np
import openpyxl
from openpyxl.utils import get_column_letter

import replay

HERE = Path(__file__).resolve().parent
W, N = 8, 20000
streams = {"rand": np.random.RandomState(5489).random_sample(N), "randn": replay.matlab_randn(N)}
windows = {k: np.lib.stride_tricks.sliding_window_view(v, W) for k, v in streams.items()}
wb = openpyxl.load_workbook(HERE / "sources" / "Source Data.xlsx", data_only=True)


def decimals(v):
    s = repr(float(v))
    return 6 if "e" in s else len(s.split(".")[1].rstrip("0"))


lines, n_runs, n_cells = [], 0, 0
hits = OrderedDict()
for ws in wb.worksheets:
    for c in range(1, ws.max_column + 1):
        runs, cur = [], []
        for r in range(1, ws.max_row + 2):
            v = ws.cell(r, c).value if r <= ws.max_row else None
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                cur.append((r, float(v)))
            else:
                if len(cur) >= W:
                    runs.append(cur)
                cur = []
        for run in runs:
            n_runs += 1
            n_cells += len(run)
            vals = np.array([v for _, v in run])
            tol = 0.5 * 10.0 ** -max(decimals(v) for v in vals) + 1e-9
            for i in range(len(vals) - W + 1):
                y = vals[i:i + W]
                if np.ptp(y) == 0:
                    continue
                for name, S in windows.items():
                    xm = S.mean(1)
                    b = ((S - xm[:, None]) * (y - y.mean())).sum(1) / ((S - xm[:, None]) ** 2).sum(1)
                    a = y.mean() - b * xm
                    res = np.abs(y - (a[:, None] + b[:, None] * S)).max(1)
                    for o in np.nonzero(res <= tol)[0]:
                        key = (ws.title, get_column_letter(c), name, int(o) - run[i][0])
                        hits.setdefault(key, []).append((run[i][0], a[o], b[o]))
lines.append(f"{n_runs} runs ({n_cells} cells) in {len(wb.worksheets)} sheets; windows of {W} cells; "
             f"first {N} draws of rand and randn after rng(0)")
lines.append("sheet\tcolumn\tstream\tfirst draw\tsheet rows covered\twindows\ta\tb")
for (sheet, col, name, shift), v in hits.items():
    rows = [r for r, _, _ in v]
    lines.append(f"{sheet}\t{col}\t{name}\t{shift + min(rows)}\t{min(rows)}-{max(rows) + W - 1}\t{len(v)}\t"
                 f"{v[0][1]:.5f}\t{v[0][2]:.5f}")
(HERE / "screen").mkdir(exist_ok=True)
(HERE / "screen" / "window_search.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
