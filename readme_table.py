"""Print the README's 'Published vs generated' table (HTML) and 'Blocks by seed' table (markdown)
from compare.csv and replay.py.  Run:  python readme_table.py"""
import csv
from pathlib import Path

import replay

HERE = Path(__file__).resolve().parent
rows = {(r["sheet"], r["cell"]): r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
rule = {(s, f"{c}{r0 + i}"): rd for s, c, r0, n, st, f, a, b, rd in replay.BLOCKS for i in range(n)}
SHOW = [("Fig 2I", "A2"), ("Fig 2I", "A51"), ("Fig 2I", "B2"), ("Fig 2I", "C2"),
        ("Fig 3C", "B2"), ("Fig 3C", "B81"), ("Fig 3C", "B82"), ("Fig 3C", "B202"), ("Fig 3C", "B203"), ("Fig 3C", "B366"),
        ("Fig 4A", "A2"), ("Fig 4A", "B2"), ("Fig 4A", "J11"), ("Fig 4B", "A2"), ("Fig 4B", "C11"),
        ("Fig 4C", "A4"), ("Fig 4C", "S13"),
        ("Fig 5B", "A7"), ("Fig 5B", "B7"), ("Fig 5B", "Z7"), ("Fig 5B", "BH16")]
print("<table>")
print("<tr><th>sheet</th><th>cell</th><th>column</th><th>stream, draw (0-based)</th><th>published</th>"
      "<th>generated, rounded as printed</th></tr>")
for key in SHOW:
    r = rows[key]
    rd = rule.get(key, 5)
    g = replay.printed(float(r["generated"]), rd)
    gs = f"{g:.{rd}f}" if rd != "s5" else repr(g)
    print(f"<tr><td>{r['sheet']}</td><td>{r['cell']}</td><td>{r['column']}</td><td>{r['stream']} {r['draw (0-based)']}</td>"
          f"<td>{r['published']}</td><td>{gs}</td></tr>")
print("</table>")

# Blocks by seed
print()
print("| seed | generator | blocks | cells (reproduced) | draws used (0-based) | where |")
print("|---|---|---|---|---|---|")
groups = {"rand": [], "randn": []}
for s, c, r0, n, st, f, a, b, rd in replay.BLOCKS:
    groups["rand" if st == "u" else "randn"].append((s, c, r0, n, f))
groups["rand"] += [("Fig 3C", "B", 2, 80, 5569), ("Fig 3C", "B", 82, 121, 5649), ("Fig 3C", "B", 203, 164, 6172)]
tot_b = tot_c = tot_r = 0
for gen, blocks in groups.items():
    cells = sum(n for *_, n, f in blocks)
    rep = sum(1 for s, c, r0, n, f in blocks for i in range(n) if (s, f"{c}{r0 + i}") not in replay.NOT_REPRODUCED)
    draws = sorted({f + i for *_, n, f in blocks for i in range(n)})
    runs, start = [], draws[0]
    for x, y in zip(draws, draws[1:] + [None]):
        if y != x + 1:
            runs.append(f"{start}-{x}")
            if y is not None:
                start = y
    sheets = []
    for s in ["Fig 2I", "Fig 3C", "Fig 4A", "Fig 4B", "Fig 4C", "Fig 5B"]:
        bl = [(c, r0, n) for s2, c, r0, n, f in blocks if s2 == s]
        if bl:
            sheets.append(f"{s}: {len(bl)} blocks")
    name = "MATLAB `rand` (= NumPy `RandomState(5489)`)" if gen == "rand" else "MATLAB `randn` (ziggurat)"
    print(f"| `rng(0)` (MT seed 5489) | {name} | {len(blocks)} | {cells} ({rep}) | {', '.join(runs)} | {'; '.join(sheets)} |")
    tot_b += len(blocks); tot_c += cells; tot_r += rep
print(f"| **total** | | **{tot_b}** | **{tot_c} ({tot_r})** | | |")
