"""Consistency checks on Table 3 that need no random-number generator, plus checks of the randn
re-implementation and of what does not reproduce.  Run replay.py first (it writes compare.csv).
Prints numbered observations; exits non-zero if a recorded expectation fails."""

import csv
import math
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay  # noqa: E402  (matlab_randn, DRAW_OF_ROW)

rows = list(csv.DictReader(open(next(HERE.glob("Molecules-*.csv")), newline="", encoding="utf-8")))
comp = list(csv.DictReader(open(HERE / "compare.csv", newline="", encoding="utf-8")))
failed = []


def expect(cond, what):
    if not cond:
        failed.append(what)
        print("   EXPECTATION FAILED:", what)


rec = {int(r["row"]): r["Recovery (%)"] for r in rows}
z = replay.matlab_randn(20000, 5489)

# ------------------------------------------------------------------ 1
print("1. The randn re-implementation against MATLAB's own output")
print("   first draws:", " ".join(f"{x:.4f}" for x in z[:4]), " (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)")
matlab_25_33 = [1.0346930099178602, 0.7268851333832379, -0.3034409247860159, 0.29387146709665807,
                -0.7872828037586376, 0.8883956317576418, -1.1470701069691505, -1.0688704581680317,
                -0.8094986944248755]   # draws 25-33 exported from MATLAB itself by the detector
dev = max(abs(a - b) for a, b in zip(z[25:34], matlab_25_33))
print(f"   draws 25-33 against the MATLAB export: largest difference {dev:.1e}")
expect(dev < 1e-12 and abs(z[0] - 0.5376671) < 1e-6, "randn re-implementation differs from MATLAB")

# ------------------------------------------------------------------ 2
print("2. Stream layout of the 'Recovery (%)' column (draws are 0-based)")
print("   row 1-4 -> draws 21-24; rows 5, 6 -> draws 21, 22 again; rows 7-15 -> draws 25-33; draws 0-20 unused")
print(f"   {len(comp)} printed values reproduced at 2 decimals (rows 1-15), from {len({c['draw'] for c in comp})} distinct draws")
expect(len(comp) == 15 and all(f"{100 + 20 * z[int(c['draw'])]:.2f}" == c["Recovery (%)_published"] for c in comp),
       "a row of compare.csv does not match round(100 + 20 z, 2)")

# ------------------------------------------------------------------ 3
print("3. Repeated values in the column")
cnt = Counter(rec.values())
dups = {v: [r for r in rec if rec[r] == v] for v, c in cnt.items() if c > 1}
print(f"   21 printed values, {len(cnt)} distinct; repeated: {dups}")
for v, rs in dups.items():
    print(f"   {v}: rows {rs} have reaction times " + "; ".join(
        f"({rows[r - 1]['Reaction Time (s) 1']}, {rows[r - 1]['Reaction Time (s) 2']})" for r in rs))
expect(dups == {"75.85": [1, 5], "114.34": [2, 6]}, "unexpected repeated values")

# ------------------------------------------------------------------ 4
print("4. Do the other columns of Table 3 follow from the two reaction times of their row?")
print("   Equation (2) of the paper: log T = 2.9641 - 0.1837 log C (T in s, C in EU/mL); CV = sample SD / mean x 100")
good_cv = good_c = n_cv = n_c = 0
detail = []
for r in rows:
    n = int(r["row"])
    t = [float(r["Reaction Time (s) 1"]), float(r["Reaction Time (s) 2"])]
    m = sum(t) / 2
    cv = st.stdev(t) / m * 100
    c = 10 ** ((2.9641 - math.log10(m)) / 0.1837)
    cvp, cp = r["Coefficient of Variation (%)"], r["Contained (EU/mL)"]
    ok_cv = ok_c = None
    if cvp != "-":
        ok_cv = f"{cv:.2f}" == cvp
    if not cp.startswith("<"):
        ok_c = f"{c:.4f}" == cp
    detail.append((n, cvp, f"{cv:.2f}", ok_cv, cp, f"{c:.4f}", ok_c))
for lo, hi, label in ((1, 15, "rows 1-15"), (16, 21, "rows 16-21")):
    sel = [d for d in detail if lo <= d[0] <= hi]
    cvs = [d for d in sel if d[3] is not None]
    cs = [d for d in sel if d[6] is not None]
    print(f"   {label}: CV recomputed exactly in {sum(d[3] for d in cvs)} of {len(cvs)} printed cells; "
          f"'Contained' in {sum(d[6] for d in cs)} of {len(cs)} printed cells")
for d in detail:
    if d[0] >= 16:
        print(f"     row {d[0]}: CV printed {d[1]}, recomputed {d[2]}; Contained printed {d[4]}, recomputed {d[5]}")
exp_a = [d for d in detail if d[0] <= 15]
expect(all(d[3] in (True, None) and d[6] in (True, None) for d in exp_a), "rows 1-15 no longer follow equation (2)")
expect(not any(d[3] or d[6] for d in detail if d[0] >= 16), "a row 16-21 cell now follows equation (2)")
print("   so the reaction-time, CV and 'Contained' columns agree with each other for rows 1-15, the rows where")
print("   'Recovery (%)' is reproduced, and for none of the printed cells of rows 16-21 (the Recovery values there")
print("   are not reproduced).")

# ------------------------------------------------------------------ 5
print("5. Rows 16-21 of 'Recovery (%)': is there an affine window a + b z of the first 20000 MATLAB draws?")
r16 = np.array([float(rec[i]) for i in range(16, 22)])
hits = 0
for s in range(0, len(z) - 6):
    for target in (r16, r16[::-1]):
        A = np.vstack([np.ones(6), z[s:s + 6]]).T
        c = np.linalg.lstsq(A, target, rcond=None)[0]
        if np.abs(A @ c - target).max() < 0.0051:
            hits += 1
print(f"   {hits} windows (both directions, any a, b) reproduce the six values {[float(x) for x in r16]} at 2 decimals")
expect(hits == 0, "rows 16-21 unexpectedly reproduce")
chance = [j for j in range(400) if f"{100 + 20 * z[j]:.2f}" == rec[16]]
print(f"   (row 16's value 109.76 equals round(100 + 20 z, 2) at draw(s) {chance} of the first 400; a single printed value matching one draw is"
      " not evidence by itself)")

# ------------------------------------------------------------------ 6
print("6. Range of the column")
v = [float(x) for x in rec.values()]
print(f"   min {min(v)}, max {max(v)}, mean {st.mean(v):.2f}, SD {st.stdev(v):.2f} (all 21 rows); "
      f"rows 1-15 only: mean {st.mean(v[:15]):.2f}, SD {st.stdev(v[:15]):.2f}")

# ------------------------------------------------------------------ 7
print("7. Does the article text mention recovery?")
xml = HERE / "sources" / "10.3390--molecules21101352.xml"
if xml.exists():
    s = xml.read_text(encoding="utf-8")
    import re
    body = re.sub(r"<[^>]+>", " ", s)
    n = len(re.findall(r"ecover", body))
    print(f"   'ecover' occurs {n} time(s) in the article XML text (the Table 3 column heading)")
    expect(n == 1, "recovery mentioned elsewhere than the column heading")
else:
    print("   (sources/ not present: skipped)")

print()
print("all recorded expectations hold" if not failed else f"{len(failed)} expectation(s) failed")
sys.exit(1 if failed else 0)
