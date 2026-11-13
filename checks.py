"""Supporting observations on the EPR spectra in Supplementary Figs. 1 and 2 of Wen et al. (2024),
Nat. Commun. 15 (doi:10.1038/s41467-024-53488-8). Needs numpy only; run after `python replay.py`
(it reads compare.csv). Checks 3 to 6 use the stored MATLAB randn values (matlab_randn_seed0.csv).
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
import replay  # constants of the recipe (replay.py does not run on import)

f1 = list(csv.DictReader(open(HERE / "supp_fig1.csv", encoding="utf-8")))
f2 = list(csv.DictReader(open(HERE / "supp_fig2.csv", encoding="utf-8")))
z = np.array([float(r["randn"]) for r in csv.DictReader(open(HERE / "matlab_randn_seed0.csv"))])
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))

N, C, W = replay.N_POINTS, replay.CENTRE, replay.W
x = 3300 + 300 * np.arange(N) / (N - 1)
d = x - x[C]
line = d / (d ** 2 + W ** 2) ** 2
cols = {k: np.array([float(r[k]) for r in f1]) for k in f1[0] if k != "sheet_row"}
fig2_g = np.array([float(r["g-factor"]) for r in f2])
fig2_y = np.array([float(r["Intensity (a.u.)"]) for r in f2])
B, Dd = cols["TiO2 Intensity (a.u.)"], cols["D-TiO2 Intensity (a.u.)"]
(_, sB0, AB, sgB), (_, sD0, AD, sgD) = replay.SPECTRA["TiO2"], replay.SPECTRA["D-TiO2"]
zB, zD = z[sB0:sB0 + N], z[sD0:]          # D-TiO2: only 624 draws are stored
nD = len(zD)
shift = replay.FIG2_SHIFT

print("1. Field grid and g-factor (Supplementary Figs. 1 and 2)")
for k in ("TiO2 Magnetic Field (G)", "D-TiO2 Magnetic Field (G)"):
    ok = int((np.round(x * 1e5) == np.round(cols[k] * 1e5)).sum())
    err = np.abs(cols[k] - x)
    print(f"   {k}: {ok} of {N} values equal 3300 + 300*k/1023 rounded to 5 decimals; the other {N - ok} differ by "
          f"{err[err > 5e-6].min():.2e} to {err.max():.2e} (one unit of the 5th decimal; no random number is involved)")
same = bool((cols["TiO2 Magnetic Field (G)"] == cols["D-TiO2 Magnetic Field (G)"]).all())
print(f"   the two field columns are identical: {same}")
H = x[shift:shift + len(fig2_g)]
K = 6902.857143
okg = int((np.round(K / H * 1e5) == np.round(fig2_g * 1e5)).sum())
print(f"   Fig. 2 g-factor = {K}/field rounded to 5 decimals: {okg} of {len(fig2_g)} "
      f"(the constant is feasible between {max((fig2_g - 5e-6) * H):.6f} and {min((fig2_g + 5e-6) * H):.6f})")
print(f"   g at the line centre ({x[C]:.5f} G): {K / x[C]:.5f}; the paper's text gives 'the g value of D-TiO2 is 2.004'")

print("2. Supplementary Fig. 2 is the D-TiO2 spectrum of Supplementary Fig. 1")
def round_sig_printf(v, n=5):
    """Round to n significant digits the way printf("%.5g") does, i.e. on the exact binary value."""
    return float(f"{float(v):.{n}g}")


rs = np.array([round_sig_printf(v) for v in Dd[shift:shift + len(fig2_y)]])
ok2 = int((np.abs(rs - fig2_y) < 1e-9 * np.maximum(1, np.abs(fig2_y))).sum())
print(f"   Fig. 2 intensity (945 values) = D-TiO2 rows {shift + 1} to {shift + len(fig2_y)} (0-based {shift} to "
      f"{shift + len(fig2_y) - 1}) rounded to 5 significant digits: {ok2} of {len(fig2_y)}")
print(f"   largest rounding difference {np.abs(Dd[shift:shift + len(fig2_y)] - fig2_y).max():.5f}")
bad2 = np.where(np.abs(rs - fig2_y) >= 1e-9 * np.maximum(1, np.abs(fig2_y)))[0]
for i in bad2:
    print(f"   differs: Fig. 2 row {i + 1} (sheet row {f2[i]['sheet_row']}): D-TiO2 {f1[shift + i]['D-TiO2 Intensity (a.u.)']} -> Fig. 2 {f2[i]['Intensity (a.u.)']}")

print("3. Third differences of the published columns against the stored randn stream")
for nm, y, start in (("TiO2", B, sB0), ("D-TiO2", Dd[:nD], sD0)):
    dy = np.diff(y, 3)
    dz = np.diff(z, 3)
    m = len(dy)
    cc = np.array([np.corrcoef(dy, dz[s:s + m])[0, 1] for s in range(0, len(dz) - m + 1)])
    at = abs(cc[start])
    other = np.delete(np.abs(cc), start)
    slope = (dy @ dz[start:start + m]) / (dz[start:start + m] @ dz[start:start + m])
    print(f"   {nm}: correlation {cc[start]:.6f} at stream position {start} (slope {slope:.4f}); best of the other "
          f"{len(other)} positions {other.max():.3f}")

print("4. The part of each spectrum that is not noise: published - sigma*randn")
for nm, y, zz, sg in (("TiO2", B, zB, sgB), ("D-TiO2", Dd[:nD], zD, sgD)):
    r = y - sg * zz
    k = min(C, len(r) - 1 - C)
    ks = np.arange(1, k + 1)
    anti = np.abs(r[C + ks] + r[C - ks]).max()
    print(f"   {nm}: |r(centre)| = {abs(r[C]):.2e}; r is antisymmetric about grid point {C + 1} (1-based) for "
          f"{k} pairs: largest |r(c+k) + r(c-k)| = {anti:.2e}")
print(f"   the same line shape fits both: peak-to-peak width {replay.DELTA_HPP} G; extremes of the noise-free line at "
      f"+-{W / np.sqrt(3):.4f} G from the centre; heights {abs(AB * line).max():.2f} (TiO2) and {abs(AD * line).max():.2f} (D-TiO2) on the grid")

print("5. Noise level against line height")
for nm, A, sg in (("TiO2", AB, sgB), ("D-TiO2", AD, sgD)):
    ptp = np.ptp(A * line)
    print(f"   {nm}: noise SD {sg:.4f}, line peak-to-peak {ptp:.1f}, ratio {sg / ptp:.4f}")

print("6. D-TiO2 rows beyond the stored draws (not reproduced here)")
zi = (Dd[nD:] - AD * line[nD:]) / sgD
print(f"   implied noise (published - line)/sigma for rows {nD + 1} to {N} (1-based {nD + 1}..{N}): "
      f"{len(zi)} values, mean {zi.mean():.3f}, SD {zi.std(ddof=1):.3f}, largest |value| {abs(zi).max():.2f}; "
      f"for the {nD} covered rows the same quantity equals the stored draws to {np.abs((Dd[:nD] - AD * line[:nD]) / sgD - zD).max():.1e}")

print("7. Stream positions")
print(f"   TiO2 starts at 0-based position {sB0} = 13*1025 + {sB0 - 13 * 1025}; D-TiO2 at {sD0} = 15*1025 + {sD0 - 15 * 1025}; "
      f"each spectrum uses {N} values; positions {sB0 + N} to {sD0 - 1} ({sD0 - sB0 - N} draws) lie between them")

print("8. Cells that differ from the generated value by one unit of the last printed digit")
for nm in ("TiO2", "D-TiO2"):
    sub = [r for r in cmp_rows if r["column"].startswith(nm + " ") and r["generated"] != ""]
    diffs = np.array([float(r["published"]) - float(r["generated"]) for r in sub])
    miss = np.abs(diffs) > 5e-6
    print(f"   {nm}: {int(miss.sum())} of {len(sub)} covered cells; |diff| in [{np.abs(diffs[miss]).min():.2e}, "
          f"{np.abs(diffs).max():.2e}]; all other cells within 5e-6 (half a unit of the 5th decimal); "
          f"{int((diffs[miss] > 0).sum())} positive, {int((diffs[miss] < 0).sum())} negative")

print("9. Does an intermediate rounding to 6 decimals explain the one-unit differences?")
def txt(v):
    return f"{v:.5f}".rstrip("0").rstrip(".")
cols_txt = {k: [r[k] for r in f1] for k in ("TiO2 Magnetic Field (G)",)}
xs = [txt(round(float(v), 6)) for v in x]
print(f"   field grid: {sum(a == b for a, b in zip(xs, cols_txt['TiO2 Magnetic Field (G)']))} of {N} equal when the exact grid is first "
      f"rounded to 6 decimals and then written with 5 (without the 6-decimal step: "
      f"{sum(txt(float(v)) == b for v, b in zip(x, cols_txt['TiO2 Magnetic Field (G)']))})")
for nm in ("TiO2", "D-TiO2"):
    sub = [r for r in cmp_rows if r["column"].startswith(nm + " ") and r["generated"] != ""]
    a = sum(txt(float(r["generated"])) == r["published"] for r in sub)
    b = sum(txt(round(float(r["generated"]), 6)) == r["published"] for r in sub)
    print(f"   {nm} intensities: {a} of {len(sub)} equal when written with 5 decimals directly; {b} when first rounded to 6 decimals")
