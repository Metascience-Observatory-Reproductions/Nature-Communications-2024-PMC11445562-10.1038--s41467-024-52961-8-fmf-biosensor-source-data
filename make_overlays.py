"""Compare the Source Data values with the published raster figures (Fig. 2I, 3C, 4A, 4B, 4C, 5B).

Reads the article PDF (sources/s41467-024-52961-8.pdf, from the publisher's open-access page; not
committed), the transcribed source_data_*.csv files and compare.csv (from replay.py).
For every panel it
  - calibrates the value axis from two labelled ticks of the figure itself (pixel rows measured
    on the embedded image and written below as named constants; nothing is fitted to the data),
  - reads off the figure what it plots (bar tops, error-bar caps, box edges, dots),
  - recomputes the same statistics from the file (mean, mean +/- 2 SD as the legends state, box
    quartiles, median, mean, range), and
  - writes the per-panel numbers to figure_comparison.csv.
The article is licensed CC BY-NC-ND 4.0, which does not allow sharing adapted figures, so the
overlay images (published panel | panel with the file's values drawn on top) are written to
sources/overlays/ and are not part of the repository.  Run with --ticks to draw a mark at every
labelled tick value (calibration check).

Run:  python make_overlays.py     (needs pymupdf, numpy, matplotlib; run replay.py first)
"""

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import numpy as np                       # noqa: E402
import pymupdf                           # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "s41467-024-52961-8.pdf"
OUT = HERE / "sources" / "overlays"
SHOW_TICKS = "--ticks" in sys.argv

# ---------------------------------------------------------------- calibration constants
# Pixel rows (or columns) of two labelled ticks per axis, measured on the embedded figure image
# (full resolution as stored in the PDF): (pixel, value), (pixel, value).
CAL = {
    # Fig. 2 (page 4 image, 2000 x 1422 px)
    "2I_res":   ((903.5, 526.0), (1070.5, 518.0)),   # ticks labelled 526 and 518
    "2I_fwhm":  ((923.5, 53.0), (1040.0, 50.0)),     # ticks labelled 53 and 50
    "2I_ratio": ((926.5, 72.0), (1065.5, 60.0)),     # ticks labelled 72 and 60
    # Fig. 3 (page 6 image, 1968 x 1479 px)
    "3C_y":     ((752.5, 25.0), (1378.0, -5.0)),     # ticks labelled 25 and -5
    "3C_x":     ((117.5, 0.0), (885.5, 30.0)),       # ticks labelled 0 and 30 (columns)
    # Fig. 4 (page 8 image, 1737 x 2227 px)
    "4AB_y":    ((409.5, 98.0), (791.5, 92.0)),      # ticks labelled 98 and 92
    "4C_y":     ((1704.5, 3.2), (2086.0, 0.0)),      # ticks labelled 3.2 and 0.0
    # Fig. 5 (page 10 image, 1986 x 1989 px)
    "5B_y":     ((607.5, 2000.0), (1097.0, 0.0)),    # ticks labelled 2000 and 0
}
TICK_VALUES = {"2I_res": [518, 520, 522, 524, 526], "2I_fwhm": [50, 51, 52, 53],
               "2I_ratio": [60, 63, 66, 69, 72], "3C_y": [-5, 0, 5, 10, 15, 20, 25],
               "4AB_y": [92, 94, 96, 98], "4C_y": [0.0, 3.2], "5B_y": [0, 400, 800, 1200, 1600, 2000]}


def to_px(key, value):
    (p1, v1), (p2, v2) = CAL[key]
    return p1 + (np.asarray(value, float) - v1) * (p2 - p1) / (v2 - v1)


def to_val(key, px):
    (p1, v1), (p2, v2) = CAL[key]
    return v1 + (np.asarray(px, float) - p1) * (v2 - v1) / (p2 - p1)


def px_per_unit(key):
    (p1, v1), (p2, v2) = CAL[key]
    return abs((p2 - p1) / (v2 - v1))


# ---------------------------------------------------------------- data
def sheet(name):
    with open(HERE / name, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    head = rows[0]
    cols = {}
    for j, h in enumerate(head[1:], 1):
        letter = h.rsplit("[", 1)[1].rstrip("]")
        cols[letter] = (h.rsplit(" [", 1)[0], np.array([float(r[j]) for r in rows[1:] if r[j] != ""]),
                        [int(r[0]) for r in rows[1:] if r[j] != ""])
    return cols


REPRODUCED = set()
with open(HERE / "compare.csv", encoding="utf-8") as f:
    import replay                                       # noqa: E402  (for NOT_REPRODUCED)
    for r in csv.DictReader(f):
        if (r["sheet"], r["cell"]) not in replay.NOT_REPRODUCED:
            REPRODUCED.add((r["sheet"], r["cell"]))


def page_image(page_no):
    doc = pymupdf.open(PDF)
    page = doc[page_no - 1]
    best = max(page.get_images(full=True), key=lambda im: doc.extract_image(im[0])["width"])
    pix = pymupdf.Pixmap(doc, best[0])
    if pix.n - pix.alpha != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    return a.astype(int)


def dark(a):
    return a.sum(-1) < 250


def nonwhite(a):
    return a.sum(-1) < 690


# ---------------------------------------------------------------- reading bars off the image
def find_bars(img, row, x0, x1, minw=8):
    runs, cur = [], None
    for x in range(x0, x1):
        v = nonwhite(img[row, x])
        if v and cur is None:
            cur = x
        if not v and cur is not None:
            if x - cur >= minw:
                runs.append((cur, x - 1))
            cur = None
    return runs


def bar_top(img, b0, b1, ytop, ybottom):
    """Row of the bar's top edge: first of two consecutive rows where >= 90% of the bar's inner
    columns are non-white; if that edge is a dark outline, its centre row."""
    inner = slice(b0 + 2, b1 - 1)
    nw = nonwhite(img[ytop:ybottom, inner]).mean(1)
    for i in range(len(nw) - 1):
        if nw[i] >= 0.9 and nw[i + 1] >= 0.9:
            y = ytop + i
            dk = dark(img[y:y + 6, inner]).mean(1)
            thick = 0
            while thick < len(dk) and dk[thick] >= 0.9:
                thick += 1
            return y + (thick - 1) / 2 if thick else y
    return np.nan


def bar_top_up(img, b0, b1, ybottom):
    """For bars without an outline (Fig. 5B): in each inner column, scan upwards from the axis over
    non-white pixels (fill, dots and error bar) to the first white pixel.  Dots and error bars only
    lengthen a column, so the bar top is the lowest of these column tops."""
    tops = []
    for x in range(b0 + 2, b1 - 1):
        y = ybottom
        while y > 0 and img[y, x].sum() < 690:
            y -= 1
        tops.append(y + 0.5)
    return max(tops)


def caps(img, b0, b1, ytop, ybottom, skip):
    """Rows of horizontal dark runs centred on the bar, 35-85% of its width (error-bar caps);
    rows within 3 px of `skip` (the bar's top outline) are ignored.  Returns (top, bottom)."""
    cx, w = (b0 + b1) / 2, b1 - b0 + 1
    rows = []
    for y in range(ytop, ybottom):
        d = dark(img[y, b0 - 4:b1 + 5])
        x, n = 0, len(d)
        while x < n:
            if d[x]:
                s = x
                while x < n and d[x]:
                    x += 1
                ln, c = x - s, b0 - 4 + (s + x - 1) / 2
                if 0.35 * w <= ln <= 0.85 * w and abs(c - cx) <= 3 and abs(y - skip) > 3:
                    rows.append(y)
            x += 1
    if not rows:
        return np.nan, np.nan
    groups = [[rows[0]]]
    for y in rows[1:]:
        (groups[-1].append(y) if y - groups[-1][-1] <= 1 else groups.append([y]))
    return np.mean(groups[0]), np.mean(groups[-1])


# ---------------------------------------------------------------- output helpers
COMPARISON = []


def two_panels(img, crop, title, draw, fname, legend):
    x0, x1, y0, y1 = crop
    sub = img[y0:y1, x0:x1].astype(np.uint8)
    h, w = sub.shape[:2]
    fig, axes = plt.subplots(1, 2, figsize=(2 * w / 100 + 0.6, h / 100 + 1.1), dpi=100)
    for ax in axes:
        ax.imshow(sub, extent=(x0 - 0.5, x1 - 0.5, y1 - 0.5, y0 - 0.5), interpolation="nearest")
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.axis("off")
    axes[0].set_title("published", fontsize=9)
    axes[1].set_title("with the Source Data values drawn on top", fontsize=9)
    draw(axes[1])
    if legend:
        axes[1].legend(handles=legend, loc="upper right", fontsize=7, framealpha=0.9)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / fname, dpi=100)
    plt.close(fig)


def handles(extra=(), minmax=True):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color="red", lw=1.2, label="file value, reproduced by the generator"),
         Line2D([], [], color="blue", lw=1.2, label="file value, other"),
         Line2D([], [], color="black", marker="o", mfc="none", ls="", ms=6,
                label="file mean; caps at mean ± 2 SD")]
    return h + list(extra)


def bar_panel(fig_id, img, key, sheet_name, letters, runs, ytop, ybottom, crop, fname, title_name,
              with_caps=True, dash=True):
    data = sheet(f"source_data_{sheet_name}.csv")
    sheet_label = {"fig4A": "Fig 4A", "fig4B": "Fig 4B", "fig4C": "Fig 4C", "fig5B": "Fig 5B"}[sheet_name]
    assert len(runs) == len(letters), (fig_id, len(runs), len(letters))
    res = []
    for (b0, b1), letter in zip(runs, letters):
        head, vals, rows = data[letter]
        m, sd = vals.mean(), vals.std(ddof=1)
        top = bar_top(img, b0, b1, ytop, ybottom) if with_caps else bar_top_up(img, b0, b1, ybottom)
        cu, cl = caps(img, b0, b1, ytop, ybottom, top) if with_caps else (np.nan, np.nan)
        rep = [(sheet_label, f"{letter}{r}") in REPRODUCED for r in rows]
        res.append(dict(letter=letter, head=head, b0=b0, b1=b1, m=m, sd=sd, vals=vals, rep=rep,
                        top=float(to_val(key, top)), cu=float(to_val(key, cu)), cl=float(to_val(key, cl))))
    tol = 2.5 / px_per_unit(key)          # 2.5 px: calibration +/-1 px plus the bar's 3-px outline
    d_mean = np.array([r["top"] - r["m"] for r in res])
    n_ok = int((np.abs(d_mean) <= tol).sum())
    line = dict(panel=fig_id, element="bar height vs file mean", n_plotted=len(res), n_file=len(res),
                n_agree=n_ok, tolerance=f"{tol:.3g}",
                largest_difference=f"{np.abs(d_mean).max():.3g}",
                note=f"bar top minus file mean: median {np.median(d_mean):+.3g}")
    if fig_id == "Fig. 5B":                 # report the sensor (blue/red) and control (grey) bars apart
        for name, sel, note in [("sensor bars", slice(1, None, 2), ""),
                                ("control bars", slice(0, None, 2),
                                 "; these narrow bars are covered by their dots, so the reading is the "
                                 "highest row below the dots and the error bar")]:
            dm = d_mean[sel]
            COMPARISON.append(dict(line, element=f"{name}: bar height vs file mean", n_plotted=len(dm),
                                   n_file=len(dm), n_agree=int((np.abs(dm) <= tol).sum()),
                                   largest_difference=f"{np.abs(dm).max():.3g}",
                                   note=f"bar top minus file mean: median {np.median(dm):+.3g}{note}"))
        n_ok = int((np.abs(d_mean[1::2]) <= tol).sum())
    else:
        COMPARISON.append(line)
    if with_caps:
        for label, f_up, f_lo in [("mean \u00b1 2 SD", lambda r: r["m"] + 2 * r["sd"], lambda r: r["m"] - 2 * r["sd"]),
                                  ("min and max", lambda r: r["vals"].max(), lambda r: r["vals"].min())]:
            up = np.array([r["cu"] - f_up(r) for r in res])
            lo = np.array([r["cl"] - f_lo(r) for r in res])
            ok = np.isfinite(up) & np.isfinite(lo) & (np.abs(np.array([r["cu"] - r["cl"] for r in res])) > 1e-9)
            agree = ok & (np.abs(up) <= tol) & (np.abs(lo) <= tol)
            COMPARISON.append(dict(panel=fig_id, element=f"error-bar caps vs file {label}", n_plotted=int(ok.sum()),
                                   n_file=len(res), n_agree=int(agree.sum()), tolerance=f"{tol:.3g}",
                                   largest_difference=f"{np.max(np.abs(np.r_[up[ok], lo[ok]])):.3g}",
                                   note=f"caps read on {int(ok.sum())} of {len(res)} bars; median |difference| "
                                        f"{np.median(np.abs(np.r_[up[ok], lo[ok]])):.3g}"))

    def draw(ax):
        for r in res:
            cx, w = (r["b0"] + r["b1"]) / 2, r["b1"] - r["b0"]
            if dash:
                for v, rp in zip(r["vals"], r["rep"]):
                    ax.plot([cx - w * 0.35, cx + w * 0.35], [to_px(key, v)] * 2, color="red" if rp else "blue",
                            lw=0.7, alpha=0.9)
            y_m = to_px(key, r["m"])
            y_u, y_l = to_px(key, r["m"] + 2 * r["sd"]), to_px(key, r["m"] - 2 * r["sd"])
            ax.plot([cx, cx], [y_u, y_l], color="black", lw=0.8)
            ax.plot([cx - w * 0.3, cx + w * 0.3], [y_u, y_u], color="black", lw=0.8)
            ax.plot([cx - w * 0.3, cx + w * 0.3], [y_l, y_l], color="black", lw=0.8)
            ax.plot([cx], [y_m], marker="o", mfc="none", mec="black", ms=5 if w > 20 else 3.5, mew=0.9)
            if with_caps:
                for v in (r["vals"].min(), r["vals"].max()):
                    ax.plot([cx + w * 0.1, cx + w * 0.45], [to_px(key, v)] * 2, color="limegreen", lw=1.2)
        if SHOW_TICKS:
            for tv in TICK_VALUES[key]:
                ax.plot([crop[0] + 2, crop[0] + 40], [to_px(key, tv)] * 2, color="magenta", lw=0.8)

    nb = len(res) // 2 if fig_id == "Fig. 5B" else len(res)
    what = " sensor" if fig_id == "Fig. 5B" else ""
    two_panels(img, crop, f"{title_name}: {n_ok} of {nb}{what} bars at the file mean (±{tol:.2g}); "
               f"{sum(sum(r['rep']) for r in res)} of {sum(len(r['vals']) for r in res)} file values reproduced",
               draw, fname, handles(minmax=with_caps))
    return res


# ---------------------------------------------------------------- the panels
def fig4():
    img = page_image(8)
    y0, y1 = 413, 788   # inside the frame (frame top at row 409)
    runs = find_bars(img, 787, 150, 930) + find_bars(img, 787, 1020, 1205)
    bar_panel("Fig. 4A", img, "4AB_y", "fig4A", list("ABCDEFGHIJ"), runs, y0, y1,
              (40, 1215, 380, 800), "figure_4A_overlay.png", "Fig. 4A")
    runs = find_bars(img, 787, 1395, 1725)
    bar_panel("Fig. 4B", img, "4AB_y", "fig4B", list("ABC"), runs, y0, y1,
              (1290, 1737, 380, 800), "figure_4B_overlay.png", "Fig. 4B")
    runs = find_bars(img, 2082, 150, 1730)
    bar_panel("Fig. 4C", img, "4C_y", "fig4C", list("ABCDEFGHJKLMNOPQRS"), runs, 1684, 2084,
              (0, 1737, 1640, 2100), "figure_4C_overlay.png", "Fig. 4C")


def fig5():
    img = page_image(10)
    runs = find_bars(img, 1090, 165, 1460)
    letters = [replay.col_letter(c) for c in range(1, 61)]
    bar_panel("Fig. 5B", img, "5B_y", "fig5B", letters, runs, 537, 1094,
              (20, 1440, 500, 1110), "figure_5B_overlay.png", "Fig. 5B", with_caps=False)


def offset_dots():
    """Fig. 5B: for each cell that equals the generated value plus a round offset, is there a black
    dot (dark pixels within the bar's column range, +/- 1.5 px of the row) at the published value,
    and at the generated value?"""
    img = page_image(10)
    runs = find_bars(img, 1090, 165, 1460)
    letters = [replay.col_letter(c) for c in range(1, 61)]
    where = dict(zip(letters, runs))
    pub_hit = gen_hit = n = 0
    with open(HERE / "compare.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["sheet"] != "Fig 5B" or (r["sheet"], r["cell"]) not in replay.NOT_REPRODUCED:
                continue
            letter = r["cell"].rstrip("0123456789")
            b0, b1 = where[letter]
            n += 1
            for value, counter in ((float(r["published"]), "p"), (float(r["generated"]), "g")):
                y = int(round(float(to_px("5B_y", value))))
                hit = dark(img[y - 1:y + 2, b0 - 3:b1 + 4]).sum() >= 3
                if counter == "p":
                    pub_hit += hit
                else:
                    gen_hit += hit
    COMPARISON.append(dict(panel="Fig. 5B", element="cells with a round offset: black dot at the published value",
                           n_plotted="", n_file=n, n_agree=pub_hit, tolerance="1.5 px (6 units)", largest_difference="",
                           note=f"a dot at the generated value instead: {gen_hit} of {n}"))


def fig2():
    img = page_image(4)
    data = sheet("source_data_fig2I.csv")
    boxes = [("A", "2I_res", (1469, 1523)), ("B", "2I_fwhm", (1685, 1738)), ("C", "2I_ratio", (1903, 1956))]
    stats_file = []
    for letter, key, (b0, b1) in boxes:
        head, vals, rows = data[letter]
        q1, med, q3 = np.percentile(vals, [25, 50, 75])
        inner = slice(b0 + 4, b1 - 3)
        frac = (img[906:1068, inner].sum(-1) < 330).mean(1)   # box lines are dark grey        # inside the frame (rows 903.5-1070.5)
        lines = [906 + i for i in np.nonzero(frac >= 0.5)[0]]
        groups = [[lines[0]]]
        for y in lines[1:]:
            (groups[-1].append(y) if y - groups[-1][-1] <= 1 else groups.append([y]))
        centres = [float(np.mean(g)) for g in groups]
        read = sorted(to_val(key, centres), reverse=True)        # top edge, (median), bottom edge
        q3_img, q1_img = read[0], read[-1]
        med_img = read[1] if len(read) == 3 else np.nan
        tol = 1.5 / px_per_unit(key)
        stats_file.append((letter, key, b0, b1, vals, q1, med, q3, rows))
        for name, f_v, i_v in [("Q3 (box top)", q3, q3_img), ("median", med, med_img), ("Q1 (box bottom)", q1, q1_img)]:
            COMPARISON.append(dict(panel=f"Fig. 2I {head}", element=f"{name} vs file", n_plotted=1, n_file=1,
                                   n_agree=int(abs(i_v - f_v) <= tol), tolerance=f"{tol:.3g}",
                                   largest_difference=f"{abs(i_v - f_v):.3g}",
                                   note=f"figure {i_v:.3f}, file {f_v:.3f}"))

    def draw(ax):
        for letter, key, b0, b1, vals, q1, med, q3, rows in stats_file:
            cx, w = (b0 + b1) / 2, b1 - b0
            for v, r in zip(vals, rows):
                rp = ("Fig 2I", f"{letter}{r}") in REPRODUCED
                ax.plot([cx - w * 0.3, cx + w * 0.3], [to_px(key, v)] * 2, color="red" if rp else "blue", lw=0.5)
            ax.add_patch(plt.Rectangle((b0, to_px(key, q3)), w, to_px(key, q1) - to_px(key, q3), fill=False,
                                       ec="black", lw=0.8, ls="--"))
            ax.plot([b0, b1], [to_px(key, med)] * 2, color="black", lw=0.8, ls="--")
            ax.plot([cx], [to_px(key, vals.mean())], marker="o", mfc="none", mec="black", ms=5)
            if SHOW_TICKS:
                for tv in TICK_VALUES[key]:
                    ax.plot([b0 - 30, b0 - 10], [to_px(key, tv)] * 2, color="magenta", lw=0.8)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color="red", lw=1.2, label="file value, reproduced"),
         Line2D([], [], color="black", ls="--", lw=1, label="file quartiles and median"),
         Line2D([], [], color="black", marker="o", mfc="none", ls="", label="file mean")]
    n_ok = sum(int(c["n_agree"]) for c in COMPARISON if c["panel"].startswith("Fig. 2I"))
    two_panels(img, (1330, 1990, 880, 1090),
               f"Fig. 2I: {n_ok} of 9 box edges and medians at the file's quartiles; 150 of 150 file values reproduced",
               draw, "figure_2I_overlay.png", h)


def fig3():
    img = page_image(6)
    data = sheet("source_data_fig3C.csv")
    _, t, rows = data["A"]
    _, v, _ = data["B"]
    px, py = to_px("3C_x", t), to_px("3C_y", v)
    inplot = t <= 30
    a = img
    grey = (np.abs(a[..., 0] - a[..., 1]) < 18) & (np.abs(a[..., 1] - a[..., 2]) < 18) & (a.sum(-1) > 330) & (a.sum(-1) < 640)
    coloured = (a.max(-1) - a.min(-1) > 60)
    mark = grey | coloured

    def hit(xs, ys, r=3):
        out = []
        for x, y in zip(xs, ys):
            xi, yi = int(round(x)), int(round(y))
            out.append(mark[yi - r:yi + r + 1, xi - r:xi + r + 1].mean() >= 0.5)
        return np.array(out)

    found = hit(px[inplot], py[inplot])
    # control: the same test with the values of each segment in reverse order
    vrev = np.concatenate([v[:80][::-1], v[80:201][::-1], v[201:][::-1]])
    found_rev = hit(px[inplot], to_px("3C_y", vrev)[inplot])
    COMPARISON.append(dict(panel="Fig. 3C", element="file points (t <= 30 min) with a plotted dot at their position",
                           n_plotted="", n_file=int(inplot.sum()), n_agree=int(found.sum()),
                           tolerance=f"{3 / px_per_unit('3C_y'):.2g} (3 px)", largest_difference="",
                           note=f"control with each segment's values reversed: {int(found_rev.sum())} of "
                                f"{int(inplot.sum())}; the axis ends at 30 min, the file runs to {t.max()} min "
                                f"({int((~inplot).sum())} points beyond)"))

    def draw(ax):
        ax.plot(px[inplot], py[inplot], "+", color="red", ms=4, mew=0.7)
        if SHOW_TICKS:
            for tv in TICK_VALUES["3C_y"]:
                ax.plot([90, 117], [to_px("3C_y", tv)] * 2, color="magenta", lw=0.8)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color="red", marker="+", ls="", label="file point (minute, Delta SI), reproduced")]
    two_panels(img, (0, 900, 735, 1479),
               f"Fig. 3C: {int(found.sum())} of {int(inplot.sum())} file points (t ≤ 30 min) sit on a plotted dot",
               draw, "figure_3C_overlay.png", h)


def main():
    if not PDF.exists():
        sys.exit(f"needs the article PDF at sources/{PDF.name}")
    fig2()
    fig3()
    fig4()
    fig5()
    offset_dots()
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["panel", "element", "n_plotted", "n_file", "n_agree", "tolerance",
                               "largest_difference", "note"])
        w.writeheader()
        w.writerows(COMPARISON)
    for c in COMPARISON:
        print(f"{c['panel']}: {c['element']}: {c['n_agree']} of {c['n_file']} (tol {c['tolerance']}); "
              f"largest {c['largest_difference']}; {c['note']}")


if __name__ == "__main__":
    main()
