"""Regenerate the intensity columns of Supplementary Figs. 1 and 2 in the Source Data file of Wen
et al. (2024), Nat. Commun. 15, "Zn/Pt dual-site single-atom driven difunctional
superimposition-augmented sonosensitizer for sonodynamic therapy boosted ferroptosis of cancer"
(https://doi.org/10.1038/s41467-024-53488-8), and compare every cell with the published value.

The sheets hold two electron paramagnetic resonance (EPR) spectra, TiO2 and D-TiO2, on a 1,024-point
magnetic-field grid. Each intensity is a smooth line plus Gaussian noise from MATLAB's default stream:

    rng(0)
    x     = linspace(3300, 3600, 1024)';           % magnetic field (G)
    d     = x - x(491);                            % centre: grid point 491 (1-based), 3443.695 G
    W     = 3.455 * sqrt(3) / 2;                   % peak-to-peak width 3.455 G
    line  = A * d ./ (d.^2 + W^2).^2;              % derivative of a Lorentzian
    TiO2   = line_B + sigma_B * z(13327:14350);    % z = randn stream after rng(0)
    D-TiO2 = line_D + sigma_D * z(15377:16400);

(A and sigma were estimated from the published values; see README.md.) The values come out of
MATLAB with five decimals. Supplementary Fig. 2 holds the D-TiO2 spectrum again, rows 64-1008 of
it, as g-factor against intensity rounded to five significant digits.

MATLAB's `randn` is a ziggurat transform of the Mersenne Twister stream and has no NumPy
equivalent, so its values are read from `matlab_randn_seed0.csv`: the first 16,000 values of
`rng(0); randn(16000,1)`, exported from MATLAB R2026b. D-TiO2 needs values up to 16,400, so only its
first 624 rows (and the first 561 rows of its copy in Supplementary Fig. 2) can be regenerated here;
the rest are listed as "not covered". `replay.m` calls `randn` itself in MATLAB.

Writes compare.csv (published, exact generated value, diff = published - generated). A cell is
reproduced when the generated value rounded to the printed precision equals the published value.
Cells that differ from it by one unit of the last printed digit are listed in NEAR_MISS below
(README, "Not explained"); the script fails if any other covered cell does not reproduce, or if
the list is not exactly the set of near-misses.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

N_POINTS = 1024
CENTRE = 490                      # 0-based grid index of the line centre
DELTA_HPP = 3.455                 # peak-to-peak width of the line (G)
W = DELTA_HPP * np.sqrt(3) / 2    # Lorentzian half-width parameter
N_DRAWS = 16000                   # draws available in matlab_randn_seed0.csv

# spectrum -> (column in supp_fig1.csv, 0-based stream position of its first value, A, sigma)
SPECTRA = {
    "TiO2": ("TiO2 Intensity (a.u.)", 13326, -44546.790564, 430.529915542),
    "D-TiO2": ("D-TiO2 Intensity (a.u.)", 15376, -783141.17869, 442.1409381),
}
FIG2_SHIFT = 63                   # Supplementary Fig. 2 row 0 = D-TiO2 row 63

# covered cells that differ from the generated value by one unit of the last printed digit:
# {spectrum: [0-based row within the sheet's data block]}
NEAR_MISS = {
    "TiO2": [11, 30, 37, 44, 70, 103, 109, 110, 118, 127, 171, 183, 185, 195, 208, 251, 264, 288, 312, 329,
        348, 384, 389, 392, 403, 453, 457, 459, 473, 500, 509, 531, 540, 548, 558, 570, 620,
        629, 645, 652, 728, 736, 748, 753, 789, 797, 820, 846, 854, 858, 932, 969, 976, 984,
        1023],
    "D-TiO2": [7, 40, 42, 59, 71, 131, 144, 149, 188, 191, 234, 251, 287, 303, 323, 339, 344, 346, 413, 414,
        439, 444, 507, 549, 562],
    "Fig2": [],
}


def round_sig(v, n=5):
    return float(f"{v:.{n}g}")


def reproduces(kind, pub, gen):
    """Generated value rounded to the printed precision equals the published value."""
    if kind == "fig2":
        return abs(round_sig(gen) - pub) < 1e-9 * max(1.0, abs(pub))
    return int(round(gen * 1e5)) == int(round(pub * 1e5))


def main():
    z = np.array([float(r["randn"]) for r in csv.DictReader(open(HERE / "matlab_randn_seed0.csv"))])
    assert len(z) == N_DRAWS
    f1 = list(csv.DictReader(open(HERE / "supp_fig1.csv", encoding="utf-8")))
    f2 = list(csv.DictReader(open(HERE / "supp_fig2.csv", encoding="utf-8")))

    x = 3300 + 300 * np.arange(N_POINTS) / (N_POINTS - 1)
    d = x - x[CENTRE]
    line = d / (d ** 2 + W ** 2) ** 2

    gen = {}                      # spectrum -> generated values (rows covered by the stored draws)
    for name, (col, start, A, sigma) in SPECTRA.items():
        n = min(N_POINTS, N_DRAWS - start)
        gen[name] = A * line[:n] + sigma * z[start:start + n]
    gen["Fig2"] = gen["D-TiO2"][FIG2_SHIFT:]

    # name, rounding rule, table, intensity column, field column, sheet, stream position of row 0
    blocks = (
        ("TiO2", "fig1", f1, "TiO2 Intensity (a.u.)", "TiO2 Magnetic Field (G)", "Supplementary Fig. 1", SPECTRA["TiO2"][1]),
        ("D-TiO2", "fig1", f1, "D-TiO2 Intensity (a.u.)", "D-TiO2 Magnetic Field (G)", "Supplementary Fig. 1", SPECTRA["D-TiO2"][1]),
        ("Fig2", "fig2", f2, "Intensity (a.u.)", "g-factor", "Supplementary Fig. 2", SPECTRA["D-TiO2"][1] + FIG2_SHIFT),
    )
    rows, report = [], []
    for name, rule, table, col, xcol, sheet, start in blocks:
        g = gen[name]
        ok, near, wrong, max_near = 0, [], [], 0.0
        for i, r in enumerate(table):
            rec = {"sheet": sheet, "column": col, "sheet_row": r["sheet_row"],
                   "x": r[xcol], "stream_position": "", "published": r[col], "generated": "", "diff": ""}
            if i < len(g):
                pub, v = float(r[col]), float(g[i])
                rec["stream_position"] = start + i
                rec["generated"] = repr(v)
                rec["diff"] = "0" if pub == v else f"{pub - v:.2e}"
                if reproduces(rule, pub, v):
                    ok += 1
                elif i in NEAR_MISS[name]:
                    near.append(i)
                    max_near = max(max_near, abs(pub - v))
                else:
                    wrong.append(i)
            rows.append(rec)
        listed_but_ok = [i for i in NEAR_MISS[name] if i not in near]
        report.append((name, ok, near, wrong, listed_but_ok, len(g), len(table) - len(g), max_near))

    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    total = claimed = n_near = 0
    bad = False
    for name, ok, near, wrong, listed_but_ok, covered, uncovered, max_near in report:
        print(f"{name}: {ok} of {covered} covered cells equal the generated value at the printed precision; "
              f"{len(near)} listed near-misses (largest |published - generated| {max_near:.2e}); "
              f"{uncovered} cells beyond the stored draws, not covered")
        if wrong or listed_but_ok:
            bad = True
            print(f"   UNLISTED mismatches (0-based rows): {wrong[:20]}; listed but reproduced: {listed_but_ok[:20]}")
        total += ok
        claimed += ok + len(wrong)
        n_near += len(near)
    print(f"\n{total} of {claimed} claimed cells reproduced at the printed precision "
          f"(Supplementary Figs. 1 and 2, intensity columns; {n_near} one-unit near-misses listed separately).")
    sys.exit(1 if bad or total != claimed else 0)


if __name__ == "__main__":
    main()
