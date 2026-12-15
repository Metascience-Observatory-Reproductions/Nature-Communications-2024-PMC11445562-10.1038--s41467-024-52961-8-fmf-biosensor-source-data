"""Consistency checks for the Source Data of Acari et al. 2024 (Nature Communications 15, 8515).
Needs numpy and scipy, and compare.csv from replay.py.  Run:  python checks.py"""

import csv
import math
from pathlib import Path

import numpy as np
from scipy import stats

import replay

HERE = Path(__file__).resolve().parent


def table(name):
    with open(HERE / name, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def column(name, letter):
    head, rows = table(name)
    j = [h.endswith(f"[{letter}]") for h in head].index(True)
    return np.array([float(r[j]) for r in rows if r[j] != ""])


def item(n, text):
    print(f"\n{n}. {text}")


# 1 ---------------------------------------------------------------------------------------
item(1, "The randn re-implementation gives MATLAB's documented first draws after rng(0).")
print("   first four draws:", " ".join(f"{x:.4f}" for x in replay.Z[:4]), "(MATLAB: 0.5377 1.8339 -2.2588 0.8622)")

# 2 ---------------------------------------------------------------------------------------
item(2, "Cells inside the generated blocks that the draw at their position does not reproduce.")
cmp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
rule = {}
for sheet, col, r0, n, stream, first, a, b, rd in replay.BLOCKS:
    for i in range(n):
        rule[(sheet, f"{col}{r0 + i}")] = rd
round_off, other = [], []
for r in cmp:
    key = (r["sheet"], r["cell"])
    if key not in replay.NOT_REPRODUCED:
        continue
    pub, gen = float(r["published"]), float(r["generated"])
    step = 1.0 if r["sheet"] == "Fig 5B" else 0.01      # offsets tried: whole numbers / hundredths
    k = round((pub - gen) / step) * step
    rd = rule[key]
    shifted = gen + k
    ok = abs(replay.printed(shifted, rd) - pub) < 1e-9 or abs(round(shifted, 6 - 1 - math.floor(math.log10(abs(shifted)))) - pub) < 1e-9
    (round_off if ok else other).append((r["sheet"], r["cell"], pub, gen, k))
print(f"   {len(replay.NOT_REPRODUCED)} cells; {len(round_off)} equal the generated value plus a round offset "
      f"(at the cell's printed precision), {len(other)} do not.")
for sheet in ["Fig 4A", "Fig 4C", "Fig 5B"]:
    ks = [k for s, c, p, g, k in round_off if s == sheet]
    if ks:
        vals = sorted(set(round(k, 2) for k in ks))
        print(f"   {sheet}: {len(ks)} cell{'s' if len(ks) != 1 else ''}, offset{'s' if len(set(ks)) != 1 else ''} {', '.join(f'{v:+g}' for v in vals)}")
h100 = [k for s, c, p, g, k in round_off if s == "Fig 5B" and abs(k) % 100 == 0]
print(f"   Fig 5B offsets that are whole multiples of 100: {len(h100)} of "
      f"{sum(1 for s, *_ in round_off if s == 'Fig 5B')}")
for s, c, p, g, k in round_off:
    print(f"     {s} {c}: published {p}, generated {g:.5f}, offset {k:+g}")
for s, c, p, g, k in other:
    print(f"   no round offset: {s} {c}: published {p}, generated {g:.5f}, difference {p - g:+.5f}")
af15 = [x for x in round_off if x[:2] == ("Fig 5B", "AF15")]
if af15:
    print("   Fig 5B AF15 (1169.97) is stored with 6 significant digits, the only such cell in "
          "columns Z-BH; it equals generated + 200 at 6 digits.")

# 3 ---------------------------------------------------------------------------------------
item(3, "Fig 2I: the summaries in the Results text, recomputed from the 50 rows (sample SD).")
for letter, name, text in [("A", "resonance (nm)", "521.74 / 1.91"), ("B", "FWHM (nm)", "51.43 / 0.91"),
                           ("C", "coverage ratio (%)", "66.32 / 3.32")]:
    x = column("source_data_fig2I.csv", letter)
    print(f"   {name}: mean {x.mean():.2f}, SD {x.std(ddof=1):.2f}   (text: {text})")

# 4 ---------------------------------------------------------------------------------------
item(4, "Fig 4A and 4B: Welch's t-tests recomputed from the sheets (two-sided, unequal variances).")
head, rows = table("source_data_fig4A.csv")
A = np.array([[float(v) for v in r[1:]] for r in rows])
names = [h.rsplit(" [", 1)[0] for h in head[1:]]
for j in range(1, 8):
    p = stats.ttest_ind(A[:, 0], A[:, j], equal_var=False).pvalue
    print(f"   Anti-Pyrin [A] vs {names[j]}: p = {p:.3g}; x7 Bonferroni = {min(1, 7 * p):.3g}")
print("   text: p(anti-pyrin vs. pyrin) = 3.74e-11; p(anti-pyrin vs. other proteins) > 0.13")
p = stats.ttest_ind(A[:, 1], A[:, 9], equal_var=False).pvalue
print(f"   Pyrin [B] vs Mixture [J]: p = {p:.3g}   (text: p(single pyrin vs. protein mixture) = 0.21)")
p = stats.ttest_ind(A[:, 8], A[:, 9], equal_var=False).pvalue
print(f"   Anti-Pyrin [I] vs Mixture [J]: p = {p:.3g}")
B = np.array([[float(v) for v in r[1:]] for r in table("source_data_fig4B.csv")[1]])
p = stats.ttest_ind(B[:, 1], B[:, 2], equal_var=False).pvalue
print(f"   Fig 4B Pyrin [B] vs Pyrin [C]: p = {p:.3g}   (text: p(PBS vs. Artificial Serum) = 0.19)")

# 5 ---------------------------------------------------------------------------------------
item(5, "Fig 3C: the constants of the baseline, the rise and the plateau.")
t = column("source_data_fig3C.csv", "A")
v = column("source_data_fig3C.csv", "B")
rows3 = np.arange(2, 367)
U = replay.U
g = v - 4 * U[5567 + rows3]
base, plat = g[:80], v[201:] - 4 * U[5969 + rows3[201:]]
print(f"   rows 2-81: published - 4u lies in [{base.min():.7f}, {base.max():.7f}]; any constant in "
      f"[{base.max() - 5e-6:.7f}, {base.min() + 5e-6:.7f}] reproduces all 80 cells")
print(f"   rows 203-366: published - 4u lies in [{plat.min():.7f}, {plat.max():.7f}]; any constant in "
      f"[{plat.max() - 5e-6:.7f}, {plat.min() + 5e-6:.7f}] reproduces all 164 cells")
for lo, hi, off, label in [(0, 80, 5569, "rows 2-81"), (201, 365, 6172, "rows 203-366")]:
    x = U[off:off + hi - lo]
    bb, aa = np.polyfit(x, v[lo:hi], 1)
    print(f"   least-squares fit {label}: published = {aa:.6f} + {bb:.6f} u")
i = slice(80, 201)
fit = replay.P + replay.Q * np.exp(-replay.K * (t[i] - 8.1))
print(f"   rows 82-202: P + Q exp(-K (t - 8.1)) with P = {replay.P}, Q = {replay.Q}, K = {replay.K}; "
      f"largest |published - 4u - curve| = {np.abs(g[i] - fit).max():.2e} (half the printed step is 5e-6)")
print(f"   curve at t = 8.1: {replay.P + replay.Q:.7f} = baseline + {replay.P + replay.Q - replay.BASE:.5f}")
print(f"   the uniform draws 5770-6171 (402 draws) between the rise and the plateau are not in the sheet")

# 6 ---------------------------------------------------------------------------------------
item(6, "Fig 5B means equal the per-sample values in sheets Fig 5D and Fig SI2A.")
means = [m for m, cv in replay.MEAN_CV]
ctrl, sens = means[0::2], means[1::2]
hd, rd = table("source_data_figSI2A.csv")
si2a = {h.rsplit("[", 1)[1].rstrip("]"): [float(r[k]) for r in rd if r[k] != ""] for k, h in enumerate(hd) if k}
print(f"   SI2A 'Control (Y)' [B] (healthy, n={len(si2a['B'])}) equals the control means of samples 1-12: "
      f"{si2a['B'] == ctrl[:12]}")
print(f"   SI2A 'Control (Y)' [I] (FMF+, n={len(si2a['I'])}) equals the control means of samples 13-30: "
      f"{si2a['I'] == ctrl[12:]}")
print(f"   SI2A 'Healthy (Y)' [D] equals the sensor means of samples 1-12: {si2a['D'] == sens[:12]}")
print(f"   SI2A 'FMF+ (Y)' [K] equals the sensor means of samples 13-30: {si2a['K'] == sens[12:]}")
hx = np.array(si2a["C"] + si2a["J"]) - np.array(ctrl)
print(f"   SI2A 'Healthy (X)' / 'FMF+ (X)' minus the control mean: {sorted(set(hx.astype(int).tolist()))} "
      f"(counts {np.bincount(hx.astype(int)).tolist()[1:]} for +1, +2, +3)")
h5, r5 = table("source_data_fig5D.csv")
d5 = {h.rsplit("[", 1)[1].rstrip("]"): [float(r[k]) for r in r5 if r[k] != ""] for k, h in enumerate(h5) if k}
print(f"   Fig 5D Healthy (X, Y) and FMF+ (X, Y) equal SI2A's: "
      f"{d5['A'] == si2a['C'] and d5['B'] == si2a['D'] and d5['C'] == si2a['J'] and d5['D'] == si2a['K']}")
print("   (the 30 sensor means are the integers 1299, 1660, ... used as 'a' in replay.py; the stored "
      "cells scatter around them with SD = mean x cv)")

# 7 ---------------------------------------------------------------------------------------
item(7, "Fig 3D and Fig 4A.")
h3, r3 = table("source_data_fig3D.csv")
for r in r3:
    if r[1] == "10" and r[2] == "97.0754":
        print(f"   Fig 3D row {r[0]} (10 ng/mL): SI {r[2]}, Error {r[3]}; Fig 4A 'Pyrin' [B] is "
              f"97.0754 + 0.10 z (replay.py) -- the same two numbers")
print("   Fig 3D 'Anti-P' row: SI 94.3254, Error 0.08; Fig 4A 'Anti-Pyrin' [A] is 94.1254 + 0.13 z")

# 8 ---------------------------------------------------------------------------------------
item(8, "Stream layout (0-based draws).")
used = {"randn": set(), "rand": set()}
for r in cmp:
    used[r["stream"]].add(int(r["draw (0-based)"]))
for s in ["rand", "randn"]:
    u = sorted(used[s])
    runs, start = [], u[0]
    for a, b in zip(u, u[1:] + [None]):
        if b != a + 1:
            runs.append(f"{start}-{a}")
            if b is not None:
                start = b
    print(f"   {s}: {len(u)} distinct draws used, in runs {', '.join(runs)}")
print("   randn draws are shared between figures: Fig 4C uses draws 0-119 and 130-189, Fig 4A/4B "
      "30-39 and 60-179, Fig 5B 10-609 (one rng(0) restart per figure).")

# 9 ---------------------------------------------------------------------------------------
item(9, "Sample counts.")
print(f"   Fig 5B has {len(means) // 2} samples x 10 values (samples 1-12 healthy, 13-30 FMF+); "
      f"sheet Fig 5D lists {len(column('source_data_fig5D.csv', 'B'))} healthy and "
      f"{len(column('source_data_fig5D.csv', 'D'))} FMF+ points")
print("   Methods: 'a group consisting of 20 FMF patients and 13 control individuals'")

# 10 --------------------------------------------------------------------------------------
item(10, "Window search of the whole workbook (screen/window_search.txt, from window_search.py).")
lines = (HERE / "screen" / "window_search.txt").read_text(encoding="utf-8").splitlines()
print("   " + lines[0])
hit_sheets = sorted({ln.split("\t")[0] for ln in lines[2:]})
print(f"   sheets with a matching window: {', '.join(hit_sheets)}")

# 11 --------------------------------------------------------------------------------------
item(11, "Fig 5C 'Normalized SI' against the Fig 5B means.")
healthy = column("source_data_fig5C.csv", "A")
h5b = table("source_data_fig5B.csv")
M = np.array([[float(v) for v in r[1:]] for r in h5b[1]])
ratio = M[:, 1::2].mean(0) / M[:, 0::2].mean(0)
print(f"   sample 1: Fig 5C healthy value {healthy[0]}, Fig 5B sensor mean / control mean {ratio[0]:.5f}")
print(f"   Fig 5C healthy values equal to a Fig 5B ratio (to 3 decimals): "
      f"{sum(any(abs(h - r) < 5e-4 for r in ratio) for h in healthy)} of {len(healthy)}")
