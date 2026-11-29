"""Read the plotted points of Figure 6 (page 14 of the article PDF) and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as sources/10.3390--s22197203.pdf
(open access, not redistributed with this repository). Writes two CSV files that the other scripts read:

  axes.csv      the tick marks of the x and y axis: PDF coordinate (pt) and tick label
  <name>.csv    one row per plotted point: class, point number, PDF drawing order, PDF x and y (pt),
                and the values read off the axes ("First Dimension", "Second Dimension")

How it works: the figure is a MATLAB scatter plot. Each "Class 1" point is a black open circle (a filled
outline made of eight Bezier curves, 4.4 pt wide); its centre is the centre of its bounding box. Each
"Class 2" point is a blue star made of four line strokes (vertical, horizontal and two diagonals); its centre
is the mean of the four strokes' bounding-box centres. The two legend symbols are inside the
legend box and are left out. Points are kept in the order in which the PDF draws them. The axes are calibrated
from the tick marks (short lines next to a numeric label): value = a + b * pt, a least-squares line over the
six x ticks and the seven y ticks (the largest tick residual is printed).

Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s22197203.pdf"
OUT = HERE / "Sensors-2022-PMC9573695-10.3390--s22197203-process-data-classification-diagram.csv"
AXES = HERE / "axes.csv"
PAGE = 14


def minus_fix(s):
    return s.replace("−", "-")


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    drawings = [d for d in page.get_drawings(extended=True) if "rect" in d]
    words = page.get_text("words")

    # legend box: the white rectangle that holds the two legend symbols
    legend = [d["rect"] for d in drawings if d.get("type") == "f" and d["fill"] == (1.0, 1.0, 1.0)
              and 45 < d["rect"].width < 55 and 15 < d["rect"].height < 25][0]
    inside = lambda x, y: legend.x0 <= x <= legend.x1 and legend.y0 <= y <= legend.y1

    # tick marks: thin dark-grey rectangles 2.7 pt long
    grey = lambda d: d.get("type") == "f" and d["fill"] is not None and 0.12 < d["fill"][0] < 0.14
    xticks, yticks = [], []
    axis_x = min(d["rect"].x0 for d in drawings if grey(d) and d["rect"].height > 100)   # y axis line
    axis_y = max(d["rect"].y1 for d in drawings if grey(d) and d["rect"].width > 100)    # x axis line
    for d in drawings:
        r = d["rect"]
        if grey(d) and r.width < 0.5 and 2.6 < r.height < 2.8 and r.y1 > axis_y - 3:
            xticks.append(((r.x0 + r.x1) / 2, r))
        if grey(d) and r.height < 0.5 and 2.6 < r.width < 2.8 and r.x0 < axis_x + 3:
            yticks.append(((r.y0 + r.y1) / 2, r))
    xticks.sort(key=lambda t: t[0])
    yticks.sort(key=lambda t: t[0])

    def label_x(c):   # numeric word centred under the tick
        w = [w for w in words if w[1] > axis_y and abs((w[0] + w[2]) / 2 - c) < 6
             and re.fullmatch(r"[−-]?\d+(\.\d+)?", w[4])]
        return float(minus_fix(w[0][4]))

    def label_y(c):   # numeric word to the left of the tick
        w = [w for w in words if abs((w[1] + w[3]) / 2 - c) < 5 and w[2] < axis_x + 1
             and re.fullmatch(r"[−-]?\d+(\.\d+)?", w[4])]
        return float(minus_fix(w[0][4]))

    ax_rows = [("x", c, label_x(c)) for c, _ in xticks] + [("y", c, label_y(c)) for c, _ in yticks]
    cal = {}
    for axis in ("x", "y"):
        pt = np.array([r[1] for r in ax_rows if r[0] == axis])
        val = np.array([r[2] for r in ax_rows if r[0] == axis])
        b, a = np.polyfit(pt, val, 1)
        cal[axis] = (a, b)
        print(f"{axis} axis: {len(pt)} ticks, value = {a:.6f} + {b:.8f} * pt, "
              f"largest tick residual {np.abs(a + b * pt - val).max():.6f} axis units")

    rows = []
    # Class 1: open circles in drawing order
    circles = [d for d in drawings if d.get("type") == "f" and "".join(i[0] for i in d["items"]) == "cccccccc"
               and abs(d["rect"].width - 4.4) < 0.2]
    for k, d in enumerate(circles):
        r = d["rect"]
        c = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        if not inside(*c):
            rows.append(("Class 1", c))
    n1 = len(rows)
    # Class 2: stars (four strokes each) in drawing order
    strokes = [d for d in drawings if d.get("type") == "s" and d["color"] is not None and d["color"][2] == 1.0
               and len(d["items"]) == 1 and d["items"][0][0] == "l"]
    for i in range(0, len(strokes), 4):
        g = strokes[i:i + 4]
        c = (float(np.mean([(d["rect"].x0 + d["rect"].x1) / 2 for d in g])),
             float(np.mean([(d["rect"].y0 + d["rect"].y1) / 2 for d in g])))
        if not inside(*c):
            rows.append(("Class 2", c))
    n2 = len(rows) - n1

    (ax_, bx_), (ay_, by_) = cal["x"], cal["y"]
    counter = {"Class 1": 0, "Class 2": 0}
    out = []
    for cls, (x, y) in rows:
        counter[cls] += 1
        out.append({"class": cls, "point": counter[cls], "x_pt": f"{x:.4f}", "y_pt": f"{y:.4f}",
                    "First Dimension": f"{ax_ + bx_ * x:.6f}", "Second Dimension": f"{ay_ + by_ * y:.6f}"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["axis", "tick_pt", "tick_label"])
        for a, c, v in ax_rows:
            w.writerow([a, f"{c:.4f}", f"{v:g}"])
    print(f"wrote {OUT.name}: {n1} Class 1 circles and {n2} Class 2 stars; wrote {AXES.name}")


if __name__ == "__main__":
    main()
