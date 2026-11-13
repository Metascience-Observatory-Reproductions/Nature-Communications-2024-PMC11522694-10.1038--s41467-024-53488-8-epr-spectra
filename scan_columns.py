"""Look for the noise of the two EPR spectra in the other numeric columns of the Source Data file.

The Source Data workbook (sources/41467_2024_53488_MOESM6_ESM.xlsx, kept locally, not committed)
has several hundred numeric runs of at least 200 numbers. The noise of a spectrum is invisible to an affine
fit (the line sits on top of it), so this scan correlates the third differences of the first and
last 150 values of each column (the line is smooth, its third differences are small) with the
third differences of every window of MATLAB randn streams. A column built like the two EPR
spectra gives a correlation close to 1.

usage: python scan_columns.py                  seed 0 only, from matlab_randn_seed0.csv (16,000 draws)
       python scan_columns.py --export DIR     every seed of the rngdetect MATLAB export in DIR
                                               (seeds.txt, randn.bin, legacy_v5normal.bin,
                                               legacy_v4normal.bin; 1,105 seeds x 16,000 draws)
Prints the best correlation per segment, strongest first. Needs numpy and openpyxl.
"""

import csv
import sys
from pathlib import Path

import numpy as np
import openpyxl

HERE = Path(__file__).resolve().parent
K, M, N = 3, 150, 16384            # difference order, segment length, FFT size


def segments():
    wb = openpyxl.load_workbook(HERE / "sources" / "41467_2024_53488_MOESM6_ESM.xlsx", data_only=True)
    segs, n_runs = [], 0
    for ws in wb:
        for c in range(1, ws.max_column + 1):
            vals = [ws.cell(r, c).value for r in range(1, ws.max_row + 1)]
            runs, cur = [], []
            for v in vals + [None]:
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    cur.append(float(v))
                else:
                    if len(cur) >= 200:
                        runs.append(cur)
                    cur = []
            n_runs += len(runs)
            for y in runs:
                y = np.array(y)
                for part, sl in (("head", y[:M]), ("tail", y[-M:])):
                    dy = np.diff(sl, K)
                    if dy.std() > 0:
                        segs.append((ws.title, c, part, len(y), (dy - dy.mean()) / np.linalg.norm(dy - dy.mean())))
    return segs, n_runs


def scan(streams, segs):
    """streams: list of (label, 1-D array). Returns, per segment, (best |r|, label, 0-based position)."""
    U = np.zeros((len(segs), N))
    for j, s in enumerate(segs):
        U[j, :len(s[4])] = s[4][::-1]
    FU = np.fft.rfft(U, axis=1)
    best = [(0.0, None, None)] * len(segs)
    for label, z in streams:
        dz = np.diff(z, K)
        L = len(dz)
        c2 = np.r_[0, np.cumsum(dz ** 2)]
        C = np.fft.irfft(FU * np.fft.rfft(dz, N), N, axis=1)
        for j, s in enumerate(segs):
            m = len(s[4])
            nrm = np.sqrt(c2[m:] - c2[:L - m + 1])
            cc = np.abs(C[j, m - 1:L]) / np.where(nrm > 0, nrm, np.inf)
            k = int(np.argmax(cc))
            if cc[k] > best[j][0]:
                best[j] = (float(cc[k]), label, k)
    return best


def report(best, segs, top=8):
    for j in np.argsort([-b[0] for b in best])[:top]:
        t, c, part, n, _ = segs[j]
        r, label, k = best[j]
        print(f"  {r:.3f}  {label}  position {k}   {t}, column {c}, {part} of {n} values")


def main():
    segs, n_runs = segments()
    print(f"{n_runs} runs of at least 200 numbers; {len(segs)} segments (their first and last 150 values, non-constant after differencing)")
    if "--export" in sys.argv:
        d = Path(sys.argv[sys.argv.index("--export") + 1])
        seeds = [int(s) for s in (d / "seeds.txt").read_text().split()]
        for fname in ("randn.bin", "legacy_v5normal.bin", "legacy_v4normal.bin"):
            arr = np.memmap(d / fname, dtype="<f8", mode="r").reshape(len(seeds), -1)
            print(fname, f"({len(seeds)} seeds, {arr.shape[1]} draws each)")
            report(scan(((f"seed {s}", np.asarray(arr[i])) for i, s in enumerate(seeds)), segs), segs)
    else:
        z = np.array([float(r["randn"]) for r in csv.DictReader(open(HERE / "matlab_randn_seed0.csv"))])
        print("MATLAB randn, seed 0 (16,000 draws)")
        report(scan([("seed 0", z)], segs), segs, top=12)


if __name__ == "__main__":
    main()
