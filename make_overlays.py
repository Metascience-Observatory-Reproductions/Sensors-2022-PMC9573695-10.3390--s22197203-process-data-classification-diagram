"""Overlay the generated values on Figure 6 (page 14) of the article PDF.

Left: the figure as published. Right: the same figure with
  - a red ring around every point that replay.py reproduces (both coordinates),
  - a black + at the generated value, drawn on the matched coordinates of the point's own position
    (its x and y are both generated, so the + sits where the generated pair would be plotted),
  - a grey ring around every extracted point that is not reproduced,
  - a label on each class with its draws and its constants.

Writes overlays/figure_6_overlay.png. Needs PyMuPDF, NumPy and matplotlib. Run replay.py first: it writes compare.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from replay import POINTS, STEP_PT, axis_scale  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s22197203.pdf"
OUT = HERE / "overlays"
PAGE = 14
ZOOM = 6          # render scale (pixels per pt)
DPI = 100

LABELS = {        # class -> (label, anchor in axis units)
    "Class 1": ("Class 1 (circles): draws 14400-16099\nx = 0.316 z1;  y = -0.190 z1 + 0.253 z2", (-0.93, -1.27)),
    "Class 2": ("Class 2 (stars): draws 16100-16399\nx = 0.5 + 0.316 z1;  y = 0.4 + 0.190 z1 + 0.253 z2", (-0.93, 1.38)),
}


def main():
    OUT.mkdir(exist_ok=True)
    ticks = list(csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")))
    cal = {}                                       # axis -> (a, b): value = a + b * pt
    for ax in ("x", "y"):
        pt = np.array([float(t["tick_pt"]) for t in ticks if t["axis"] == ax])
        val = np.array([float(t["tick_label"]) for t in ticks if t["axis"] == ax])
        b, a = np.polyfit(pt, val, 1)
        cal[ax] = (a, b)
    to_pt = lambda v, ax: (v - cal[ax][0]) / cal[ax][1]
    scale = axis_scale()
    tol = {"x": STEP_PT * scale["x"], "y": STEP_PT * scale["y"]}

    gen = {(r["class"], int(r["point"])): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    pts = []
    for r in csv.DictReader(open(POINTS, encoding="utf-8")):
        g = gen[(r["class"], int(r["point"]))]
        dx, dy = float(g["First Dimension_diff"]), float(g["Second Dimension_diff"])
        pts.append({"class": r["class"], "x": float(r["x_pt"]), "y": float(r["y_pt"]),
                    "gx": to_pt(float(g["First Dimension_generated"]), "x"),
                    "gy": to_pt(float(g["Second Dimension_generated"]), "y"),
                    "ok": abs(dx) <= tol["x"] and abs(dy) <= tol["y"],
                    "diff_pt": max(abs(dx) / scale["x"], abs(dy) / scale["y"])})

    xt = [float(t["tick_pt"]) for t in ticks if t["axis"] == "x"]
    yt = [float(t["tick_pt"]) for t in ticks if t["axis"] == "y"]
    page = fitz.open(str(PDF))[PAGE - 1]
    clip = fitz.Rect(min(xt) - 50, min(yt) - 14, max(xt) + 20, max(yt) + 28)
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]

    w_in, h_in = clip.width * ZOOM / DPI, clip.height * ZOOM / DPI
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in + 1.6), dpi=DPI)
    for ax in axes:
        ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    n_ok = sum(p["ok"] for p in pts)
    axes[0].set_title("Figure 6 as published", fontsize=24)
    axes[1].set_title(f"Figure 6: {n_ok} of {len(pts)} dots reproduced by MATLAB rng(0); randn()", fontsize=24)

    mpl_pt = DPI / 72                              # pixels per matplotlib point
    ring = (7.0 * ZOOM / mpl_pt) ** 2              # a ring about 7 pt across
    cross = (4.5 * ZOOM / mpl_pt) ** 2
    ax = axes[1]
    rep = [p for p in pts if p["ok"]]
    non = [p for p in pts if not p["ok"]]
    if non:
        ax.scatter([p["x"] for p in non], [p["y"] for p in non], s=ring, facecolors="none", edgecolors="0.5", linewidths=1.0)
    ax.scatter([p["x"] for p in rep], [p["y"] for p in rep], s=ring, facecolors="none", edgecolors="#d62728", linewidths=0.9)
    ax.scatter([p["gx"] for p in rep], [p["gy"] for p in rep], s=cross, marker="+", color="black", linewidths=0.8)
    for cls, (label, (vx, vy)) in LABELS.items():
        ax.annotate(label, (to_pt(vx, "x"), to_pt(vy, "y")), ha="left", va="center", fontsize=17, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#d62728", lw=0.8, alpha=0.95))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", ms=16, label="published point, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", ms=15, label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.5", ms=16, label="published point, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=20, frameon=False)
    fig.text(0.5, 0.105, f"largest |published - generated| in this figure: {max(p['diff_pt'] for p in rep):.4f} pt "
             f"(one PDF coordinate step = {STEP_PT} pt)", ha="center", fontsize=17, color="0.3")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.92, bottom=0.17, wspace=0.01)
    out = OUT / "figure_6_overlay.png"
    fig.savefig(out)
    plt.close(fig)
    from PIL import Image                          # 64-colour palette keeps the PNG under 1 MB
    Image.open(out).convert("RGB").quantize(colors=64, method=Image.Quantize.MEDIANCUT).save(out, optimize=True)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
