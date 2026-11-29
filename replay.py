"""Regenerate the plotted points of Figure 6 of Chen et al., Sensors 22(19): 7203 (2022), https://doi.org/10.3390/s22197203,
from MATLAB's default random stream, with NumPy only, and compare them with the points read off the article PDF.

Recipe (MATLAB):  rng(0);  randn(14400, 1);
                  class1 = mvnrnd([0 0],     [0.1 -0.06; -0.06 0.1], 850);   % = randn(850, 2) * chol(Sigma) + mu
                  class2 = mvnrnd([0.5 0.4], [0.1  0.06;  0.06 0.1], 150);
Stream positions (0-based draws of randn after rng(0)): class 1 first dimension 14400-15249, second 15250-16099;
class 2 first dimension 16100-16249, second 16250-16399.

The "published" values are the plotted points read off the PDF (extract_figure_points.py -> the points CSV and
axes.csv). PDF coordinates are multiples of 0.03 pt (plus a constant), so a plotted point can differ from the
value it was drawn at by about one step: a coordinate counts as reproduced when |published - generated| <= 0.03 pt,
converted to axis units with the figure's own tick calibration. The script writes compare.csv and exits non-zero
unless every coordinate is reproduced.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Sensors-2022-PMC9573695-10.3390--s22197203-process-data-classification-diagram.csv"
STEP_PT = 0.03          # one coordinate step of the PDF (all plotted coordinates are multiples of it, plus a constant)

# class: (mean, covariance, draws before the class's first dimension, number of points)
CLASSES = {
    "Class 1": ([0.0, 0.0], [[0.1, -0.06], [-0.06, 0.1]], 14400, 850),
    "Class 2": ([0.5, 0.4], [[0.1, 0.06], [0.06, 0.1]], 16100, 150),
}
N_DRAWS = 16400

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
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
    """n draws of MATLAB's randn after rng('default') = rng(0) (Mersenne Twister seed 5489).  Per draw: two
    32-bit words a, b; layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52;
    accepted when below the layer's bound, else a wedge test with one 53-bit uniform (two words) or, in the
    base layer, the tail algorithm."""
    w, k, f = _ziggurat_tables()
    words = [int(x) for x in np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)]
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


def generate():
    """{class: (n x 2 array of generated points, first draw of each column)}: randn(n, 2) * chol(Sigma) + mu."""
    z = matlab_randn(N_DRAWS)
    out = {}
    for cls, (mu, sigma, start, n) in CLASSES.items():
        zz = np.column_stack([z[start:start + n], z[start + n:start + 2 * n]])   # randn(n, 2) fills column by column
        out[cls] = (zz @ np.linalg.cholesky(np.array(sigma)).T.copy() + np.array(mu), (start, start + n))
    return out


def axis_scale():
    """Axis units per pt of each axis, from the tick marks (axes.csv)."""
    ticks = list(csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")))
    scale = {}
    for a in ("x", "y"):
        pt = np.array([float(t["tick_pt"]) for t in ticks if t["axis"] == a])
        val = np.array([float(t["tick_label"]) for t in ticks if t["axis"] == a])
        scale[a] = abs(np.polyfit(pt, val, 1)[0])
    return scale


def main():
    gen = generate()
    scale = axis_scale()
    tol = {"x": STEP_PT * scale["x"], "y": STEP_PT * scale["y"]}
    rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
    out, ok, n = [], {c: 0 for c in CLASSES}, {c: 0 for c in CLASSES}
    for r in rows:
        cls, i = r["class"], int(r["point"]) - 1
        g, (d0, d1) = gen[cls][0][i], gen[cls][1]
        rec = {"class": cls, "point": i + 1, "draw_first_dimension": d0 + i, "draw_second_dimension": d1 + i}
        for k, (col, axis) in enumerate((("First Dimension", "x"), ("Second Dimension", "y"))):
            pub, ge = float(r[col]), float(g[k])
            d = pub - ge
            rec[f"{col}_published"] = repr(pub)
            rec[f"{col}_generated"] = repr(ge)
            rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
            n[cls] += 1
            ok[cls] += abs(d) <= tol[axis]
        out.append(rec)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    for cls in CLASSES:
        print(f"{cls}: {ok[cls]} of {n[cls]} coordinates ({n[cls] // 2} points) reproduced within {STEP_PT} pt")
    big = max(abs(float(r[f"{c}_diff"])) / tol[a] * STEP_PT for r in out
              for c, a in (("First Dimension", "x"), ("Second Dimension", "y")))
    print(f"largest |published - generated|: {big:.4f} pt (tolerance {STEP_PT} pt = {tol['x']:.6f} on x, {tol['y']:.6f} on y)")
    tot_ok, tot_n = sum(ok.values()), sum(n.values())
    print(f"\n{tot_ok} of {tot_n} plotted coordinates reproduced within one PDF coordinate step ({STEP_PT} pt)")
    sys.exit(0 if tot_ok == tot_n else 1)


if __name__ == "__main__":
    main()
