"""Regenerate Source Data sheets Fig 2I, Fig 3C, Fig 4A, Fig 4B, Fig 4C and Fig 5B of
Acari et al., "A plasmonic biosensor pre-diagnostic tool for Familial Mediterranean Fever",
Nature Communications 15, 8515 (2024), https://doi.org/10.1038/s41467-024-52961-8,
from MATLAB's default random streams, and compare every cell with the published workbook.

Two streams, both after MATLAB's rng(0) (= rng('default'): Mersenne Twister seeded with 5489):
  u = rand(...)   uniform draws; identical to NumPy's RandomState(5489).random_sample()
  z = randn(...)  normal draws; MATLAB's ziggurat, re-implemented below on the same 32-bit words
Positions below are 0-based.  Each column is value = a + b * draw, printed as in the workbook:
  Fig 2I and Fig 3C to 5 decimals, Fig 4A-4C to 4 decimals, Fig 5B samples 1-12 and the control
  column of sample 13 to 4 decimals, the rest of Fig 5B to 5 significant digits.

A cell counts as reproduced only if the generated value, rounded the same way, equals the
published value.  Cells listed in NOT_REPRODUCED (57 cells inside the generated blocks that differ
from the draw at their position; checks.py shows that 54 of them differ by a round number) are
written to compare.csv but not counted.  The script exits non-zero if any other cell differs.

Run:  python replay.py      (needs only numpy)      Writes compare.csv.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- MATLAB randn after rng(0)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng(0).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52;
    accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


U = np.random.RandomState(5489).random_sample(6336)    # MATLAB: rng(0); U = rand(6336, 1)
Z = matlab_randn(610)                                  # MATLAB: rng(0); Z = randn(610, 1)

# ---------------------------------------------------------------- the blocks
# (sheet, column letter, first sheet row, n, stream, first draw, a, b, decimals or 's5')
BLOCKS = []

# Fig 2I: 50 chips; uniform draws
BLOCKS += [("Fig 2I", "A", 2, 50, "u", 1000, 518.5, 6.65, 5),     # Res. (nm)
           ("Fig 2I", "B", 2, 50, "u", 1150, 49.5, 3.5, 5),       # fwhm (nm)
           ("Fig 2I", "C", 2, 50, "u", 1600, 61.0, 11.5, 5)]      # ratio (%)

# Fig 4A and Fig 4B: one randn(10, 18) matrix; column k (0-based) = draws 10k .. 10k+9
for col, k, a, b in [("A", 3, 94.1254, 0.13), ("B", 16, 97.0754, 0.10), ("C", 17, 94.2, 0.10),
                     ("D", 6, 94.2, 0.13), ("E", 7, 94.32, 0.11), ("F", 8, 94.39, 0.11),
                     ("G", 9, 94.35, 0.12), ("H", 10, 94.35, 0.14), ("I", 11, 94.2032, 0.11),
                     ("J", 12, 97.2121, 0.14)]:
    BLOCKS.append(("Fig 4A", col, 2, 10, "z", 10 * k, a, b, 4))
for col, k, a, b in [("A", 13, 94.0832, 0.11), ("B", 14, 97.1221, 0.14), ("C", 15, 97.1433, 0.14)]:
    BLOCKS.append(("Fig 4B", col, 2, 10, "z", 10 * k, a, b, 4))

# Fig 4C: one randn(10, 19) matrix; slot 12 (draws 120-129) is not in the sheet
for col, k, a, b in [("A", 0, 2.70, 0.10), ("B", 1, 2.65, 0.12), ("C", 2, 2.78, 0.09),
                     ("D", 3, 2.71, 0.13), ("E", 4, 2.69, 0.11), ("F", 5, 2.00, 0.08),
                     ("G", 6, 1.10, 0.05), ("H", 7, 0.50, 0.04),
                     ("J", 8, 2.90, 0.10), ("K", 9, 2.93, 0.14), ("L", 10, 2.95, 0.11),
                     ("M", 11, 2.88, 0.10), ("N", 13, 2.92, 0.11), ("O", 14, 2.90, 0.09),
                     ("P", 15, 2.88, 0.12), ("Q", 16, 2.10, 0.08), ("R", 17, 1.20, 0.05),
                     ("S", 18, 0.70, 0.04)]:
    BLOCKS.append(("Fig 4C", col, 4, 10, "z", 10 * k, a, b, 4))

# Fig 5B: one randn(10, 61) matrix; sheet column c (1-based, A = 1) = draws 10c .. 10c+9;
# value = mean + mean * cv * z  (control, sensor) for samples 1-30
MEAN_CV = [(73, .075), (333, .105), (88, .085), (178, .095), (100, .07), (152, .11),
           (60, .1), (180, .1), (59, .09), (92, .105), (107, .095), (458, .11),
           (47, .075), (224, .095), (72, .1), (168, .11), (109, .09), (335, .105),
           (50, .09), (229, .105), (85, .075), (318, .11), (78, .1), (132, .105),
           (85, .085), (1299, .11), (101, .1), (1660, .12), (84, .075), (2001, .13),
           (80, .09), (1362, .135), (85, .105), (1430, .13), (78, .08), (1589, .135),
           (55, .08), (1345, .125), (84, .085), (1530, .125), (82, .09), (1498, .12),
           (100, .105), (1585, .13), (67, .105), (1378, .13), (70, .09), (1469, .115),
           (88, .095), (1551, .11), (70, .08), (1650, .09), (100, .085), (1741, .11),
           (77, .09), (1400, .11), (85, .075), (1300, .12), (55, .11), (1345, .105)]


def col_letter(c):
    s = ""
    while c:
        c, r = divmod(c - 1, 26)
        s = chr(65 + r) + s
    return s


for c, (m, cv) in enumerate(MEAN_CV, start=1):
    BLOCKS.append(("Fig 5B", col_letter(c), 7, 10, "z", 10 * c, m, m * cv, 4 if c <= 25 else "s5"))

# Fig 3C: 365 time points, 0.1-36.5 min.  Uniform noise 4u on a baseline, an exponential rise
# and a plateau.  These curve constants are not round: they were fitted to the published values
# (checks.py item 6), and any value inside the stated intervals reproduces every cell.
BASE = -1.5744105            # rows 2-81   (t = 0.1-8.0),   draws 5569-5648
P, Q, K = 20.05296962, -19.62738076, 0.14962762     # rows 82-202 (t = 8.1-20.1), draws 5649-5769
PLAT = 17.4947169            # rows 203-366 (t = 20.2-36.5), draws 6172-6335

# cells inside the blocks that the draw at their position does not reproduce
NOT_REPRODUCED = {
    ("Fig 4A", "J2"),
    ("Fig 4C", "A6"), ("Fig 4C", "A12"), ("Fig 4C", "A13"), ("Fig 4C", "B4"), ("Fig 4C", "B5"),
    ("Fig 4C", "B11"), ("Fig 4C", "B12"), ("Fig 4C", "B13"), ("Fig 4C", "D8"), ("Fig 4C", "D13"),
    ("Fig 4C", "K6"), ("Fig 4C", "K7"), ("Fig 4C", "K13"), ("Fig 4C", "M10"), ("Fig 4C", "M11"),
    ("Fig 5B", "L7"), ("Fig 5B", "L13"), ("Fig 5B", "L16"), ("Fig 5B", "Z8"), ("Fig 5B", "Z12"),
    ("Fig 5B", "Z14"), ("Fig 5B", "AB16"), ("Fig 5B", "AD8"), ("Fig 5B", "AD12"),
    ("Fig 5B", "AF15"), ("Fig 5B", "AF16"), ("Fig 5B", "AH7"), ("Fig 5B", "AH12"),
    ("Fig 5B", "AJ9"), ("Fig 5B", "AJ11"), ("Fig 5B", "AL7"), ("Fig 5B", "AL9"),
    ("Fig 5B", "AL11"), ("Fig 5B", "AL15"), ("Fig 5B", "AN9"), ("Fig 5B", "AN10"),
    ("Fig 5B", "AN15"), ("Fig 5B", "AP13"), ("Fig 5B", "AP15"), ("Fig 5B", "AR9"),
    ("Fig 5B", "AR12"), ("Fig 5B", "AR14"), ("Fig 5B", "AT8"), ("Fig 5B", "AT11"),
    ("Fig 5B", "AX14"), ("Fig 5B", "AX15"), ("Fig 5B", "AX16"), ("Fig 5B", "AZ8"),
    ("Fig 5B", "AZ10"), ("Fig 5B", "AZ13"), ("Fig 5B", "BB7"), ("Fig 5B", "BB8"),
    ("Fig 5B", "BD7"), ("Fig 5B", "BD8"), ("Fig 5B", "BD13"), ("Fig 5B", "BD16"),
}

FILES = {"Fig 2I": "source_data_fig2I.csv", "Fig 3C": "source_data_fig3C.csv",
         "Fig 4A": "source_data_fig4A.csv", "Fig 4B": "source_data_fig4B.csv",
         "Fig 4C": "source_data_fig4C.csv", "Fig 5B": "source_data_fig5B.csv"}


def load(sheet):
    """{(column letter, sheet row): (header, value)} from the transcribed CSV."""
    out = {}
    with open(HERE / FILES[sheet], encoding="utf-8") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    for r in rows[1:]:
        for h, v in zip(header[1:], r[1:]):
            if v != "":
                letter = h.rsplit("[", 1)[1].rstrip("]")
                out[(letter, int(r[0]))] = (h.rsplit(" [", 1)[0], float(v))
    return out


def round_sig(x, s=5):
    return round(x, s - 1 - math.floor(math.log10(abs(x))))


def printed(x, rule):
    return round_sig(x) if rule == "s5" else round(x, rule)


def main():
    records = []                     # (sheet, cell, column, stream, draw, published, generated, rule)
    for sheet, col, r0, n, stream, first, a, b, rule in BLOCKS:
        data = load(sheet)
        S = U if stream == "u" else Z
        for i in range(n):
            head, pub = data[(col, r0 + i)]
            records.append((sheet, f"{col}{r0 + i}", head, stream, first + i, pub, a + b * S[first + i], rule))
    data = load("Fig 3C")
    for row in range(2, 367):
        t = data[("A", row)][1]
        pub = data[("B", row)][1]
        if row <= 81:
            draw, g = 5567 + row, BASE + 4 * U[5567 + row]
        elif row <= 202:
            draw = 5567 + row
            g = P + Q * math.exp(-K * (t - 8.1)) + 4 * U[draw]
        else:
            draw, g = 5969 + row, PLAT + 4 * U[5969 + row]
        records.append(("Fig 3C", f"B{row}", "Delta SI", "u", draw, pub, g, 5))

    n_ok = n_claimed = 0
    per_sheet = {}
    unexpected = []
    out = []
    for sheet, cell, head, stream, draw, pub, g, rule in records:
        d = pub - g
        out.append({"sheet": sheet, "cell": cell, "column": head,
                    "stream": "rand" if stream == "u" else "randn", "draw (0-based)": draw,
                    "published": repr(pub), "generated": repr(float(g)),
                    "diff": "0" if d == 0 else f"{d:.2e}"})
        match = abs(printed(g, rule) - pub) < 1e-9
        listed = (sheet, cell) in NOT_REPRODUCED
        s = per_sheet.setdefault(sheet, [0, 0, 0])
        if listed:
            s[2] += 1
            if match:
                unexpected.append(f"{sheet} {cell} reproduces but is listed as not reproduced")
            continue
        n_claimed += 1
        s[1] += 1
        if match:
            n_ok += 1
            s[0] += 1
        else:
            unexpected.append(f"{sheet} {cell}: published {pub}, generated {g!r}")

    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)

    print(f"first randn draws: {' '.join(f'{x:.4f}' for x in Z[:4])}  (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)")
    for sheet in ["Fig 2I", "Fig 3C", "Fig 4A", "Fig 4B", "Fig 4C", "Fig 5B"]:
        ok, cl, other = per_sheet[sheet]
        extra = f"; {other} more {"cell" if other == 1 else "cells"} in these blocks {"differs" if other == 1 else "differ"} (not counted)" if other else ""
        print(f"{sheet}: {ok} of {cl} cells reproduced{extra}")
    for msg in unexpected:
        print("MISMATCH", msg)
    print(f"\n{n_ok} of {n_claimed} claimed cells reproduced.")
    return 0 if n_ok == n_claimed and not unexpected else 1


if __name__ == "__main__":
    sys.exit(main())
