"""Regenerate the "Recovery (%)" values of Table 3 of Wang, Weng, Li & Peng, "A Reliable Method for the
Evaluation of the Anaphylactoid Reaction Caused by Injectable Drugs", Molecules 21(10): 1352 (2016),
https://doi.org/10.3390/molecules21101352, from MATLAB's default random stream.

z = randn(34, 1) after rng('default') (Mersenne Twister seeded with 5489; MATLAB's randn is
rng(0)'s stream in the detector's notation).  Draws 0-20 are not used.  Draws 21-24 are printed in
rows 1-4 as 100 + 20*z, rows 5 and 6 repeat the values of rows 1 and 2 (draws 21 and 22), and draws
25-33 are printed in rows 7-15.  Rows 16-21 are not reproduced.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those); it
agrees with MATLAB's randn to about 1e-14.  replay.m uses MATLAB's own randn.

Run:  python replay.py   (needs only numpy; writes compare.csv; exits non-zero unless every claimed
cell, printed to 2 decimals, equals round(100 + 20*z, 2))
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Molecules-2016-PMC6272845-10.3390--molecules21101352-endotoxin-assay-table.csv"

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
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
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


# ---------------------------------------------------------------- the recipe
A, B = 100.0, 20.0                     # value = 100 + 20 * z
# table row (1-based) -> stream position (0-based) of the draw printed in it
DRAW_OF_ROW = {1: 21, 2: 22, 3: 23, 4: 24, 5: 21, 6: 22,
               7: 25, 8: 26, 9: 27, 10: 28, 11: 29, 12: 30, 13: 31, 14: 32, 15: 33}


def main():
    z = matlab_randn(34, 5489)
    rows = list(csv.DictReader(open(DATA, newline="", encoding="utf-8")))
    out, ok = [], 0
    for r in rows:
        n = int(r["row"])
        if n not in DRAW_OF_ROW:
            continue
        d = DRAW_OF_ROW[n]
        gen = A + B * z[d]
        pub = float(r["Recovery (%)"])
        match = f"{gen:.2f}" == r["Recovery (%)"]
        ok += match
        diff = pub - gen
        out.append({"row": n, "Sample Name": r["Sample Name"], "draw": d,
                    "Recovery (%)_published": r["Recovery (%)"], "Recovery (%)_generated": repr(float(gen)),
                    "Recovery (%)_diff": "0" if diff == 0 else f"{diff:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    distinct = len({o["draw"] for o in out})
    print(f"rows 1-15 of 'Recovery (%)': {ok} of {len(out)} printed values equal round(100 + 20*z, 2)")
    print(f"({distinct} distinct draws, stream positions 21-33; rows 5 and 6 repeat draws 21 and 22)")
    print(f"\n{ok} of {len(out)} cells reproduced.")
    return 0 if ok == len(out) else 1


if __name__ == "__main__":
    sys.exit(main())
