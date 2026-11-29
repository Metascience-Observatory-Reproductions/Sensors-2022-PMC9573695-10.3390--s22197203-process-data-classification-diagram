"""Consistency checks on the plotted points of Figure 6; they need no generator beyond replay.py's MATLAB randn port.

Run:  python checks.py        (needs numpy; reads the CSV files written by extract_figure_points.py)
"""

import csv

import numpy as np

from replay import CLASSES, HERE, POINTS, STEP_PT, axis_scale, matlab_randn

rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
pts = {c: np.array([[float(r["First Dimension"]), float(r["Second Dimension"])] for r in rows if r["class"] == c])
       for c in CLASSES}
pt_xy = {c: np.array([[float(r["x_pt"]), float(r["y_pt"])] for r in rows if r["class"] == c]) for c in CLASSES}
scale = axis_scale()
tol = np.array([STEP_PT * scale["x"], STEP_PT * scale["y"]])
z = matlab_randn(40000)                       # randn after rng(0); the figure uses draws 14400-16399

print("1. What was read from the PDF")
print(f"   {len(pts['Class 1'])} Class 1 circles and {len(pts['Class 2'])} Class 2 stars on page 14 "
      f"({sum(len(v) for v in pts.values())} points)")
ticks = list(csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")))
tickpt = np.array([float(t["tick_pt"]) for t in ticks])
res = lambda v: ((v - 0.024) / STEP_PT) - np.round((v - 0.024) / STEP_PT)
off_c = max(np.abs(res(pt_xy["Class 1"][:, 0])).max(), np.abs(res(pt_xy["Class 1"][:, 1])).max()) * STEP_PT
off_t = np.abs(res(tickpt)).max() * STEP_PT
print(f"   the circle centres and the tick marks lie on a grid of {STEP_PT} pt (offset 0.024 pt): largest distance to the grid "
      f"{off_c:.4f} pt for the circles, {off_t:.4f} pt for the ticks")
print(f"   so a plotted coordinate carries about one grid step ({STEP_PT} pt = {tol[0]:.6f} on x, {tol[1]:.6f} on y) of rounding")

print("\n2. Free least-squares fit of each coordinate on the two stream windows (no assumed constants)")
for c, (mu, sigma, start, n) in CLASSES.items():
    A = np.column_stack([z[start:start + n], z[start + n:start + 2 * n], np.ones(n)])
    T = np.linalg.cholesky(np.array(sigma)).T
    for k, name in enumerate(("First Dimension", "Second Dimension")):
        co = np.linalg.lstsq(A, pts[c][:, k], rcond=None)[0]
        print(f"   {c}, {name}: {co[0]:+.4f} z1 {co[1]:+.4f} z2 {co[2]:+.4f}   "
              f"(chol of the round covariance: {T[0, k]:+.4f}, {T[1, k]:+.4f}; mean {mu[k]})")

print("\n3. The same recipe started at other stream positions")
for c, (mu, sigma, start, n) in CLASSES.items():
    T = np.linalg.cholesky(np.array(sigma)).T
    best = 0
    for sh in list(range(-40, 0)) + list(range(1, 41)):
        s = start + sh
        g = np.column_stack([z[s:s + n], z[s + n:s + 2 * n]]) @ T + np.array(mu)
        best = max(best, int((np.abs(pts[c] - g) <= tol).all(axis=1).sum()))
    s = start
    g = np.column_stack([z[s:s + n], z[s + n:s + 2 * n]]) @ T + np.array(mu)
    print(f"   {c}: {int((np.abs(pts[c] - g) <= tol).all(axis=1).sum())} of {n} points reproduced at the stream position of "
          f"replay.py; the most at any of the 80 positions shifted by 1 to 40 draws either way: {best}")

print("\n4. The class sizes and the sample covariance")
a = np.vstack([pts["Class 1"], pts["Class 2"]])
cov = np.cov(a.T)
print(f"   {len(pts['Class 1'])} + {len(pts['Class 2'])} = {len(a)} points; the paper's normal interval is the 1st-1000th sample")
print(f"   covariance of all {len(a)} plotted points: var(First) {cov[0, 0]:.4f}, var(Second) {cov[1, 1]:.4f}, "
      f"cov {cov[0, 1]:+.4f}, correlation {np.corrcoef(a.T)[0, 1]:+.3f}")
print("   (scores of a principal-component projection of one data set are uncorrelated with each other, "
      "and the first has the larger variance)")
for c in CLASSES:
    r = np.corrcoef(pts[c].T)[0, 1]
    print(f"   {c}: sample correlation {r:+.3f}; correlation of the generating covariance "
          f"{CLASSES[c][1][0][1] / CLASSES[c][1][0][0]:+.3f}; mean ({pts[c][:, 0].mean():+.3f}, {pts[c][:, 1].mean():+.3f})")

print("\n5. Stream use")
print("   draws 0-14399 and 16400 onwards are not used by any plotted point; the four windows are consecutive")
print("   (class 1 first dimension, class 1 second dimension, class 2 first dimension, class 2 second dimension)")
