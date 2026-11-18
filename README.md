# Reproducing data in "Zn/Pt dual-site single-atom driven difunctional superimposition-augmented sonosensitizer for sonodynamic therapy boosted ferroptosis of cancer" with a random number generator

## Summary

- **What is reproduced.** 2,129 intensity cells of two electron paramagnetic resonance (EPR)
  spectra in the paper's Source Data workbook (`41467_2024_53488_MOESM6_ESM.xlsx`), sheets
  "Supplementary Fig. 1" (TiO2 and D-TiO2, 1,024 rows each) and "Supplementary Fig. 2" (D-TiO2
  again). Each cell equals the generated value rounded to the printed precision; 80 further cells
  differ from it by one unit of the last printed digit.
- **The recipe.** Each spectrum is a smooth line (the derivative of a Lorentzian, centre 3443.695 G,
  peak-to-peak width 3.455 G) plus Gaussian noise: MATLAB `rng(0)`, then `sigma * randn`, with the
  TiO2 noise at draws 13,327-14,350 and the D-TiO2 noise at draws 15,377 onwards.
- **What the paper says.** The spectra support the statement that "the g value of D-TiO2 is 2.004,
  which can be attributed to the oxygen vacancies" (Results, "Synthesis and characterization of the high-performance Zn/Pt SATs"). The paper describes EPR measurements
  on a Bruker A300 and does not say that any values were simulated.
- **Supporting observation.** With `sigma * randn` subtracted, a published column leaves a line
  that is antisymmetric about one grid point (to about 1e-5), and the third differences of the TiO2
  column correlate with those of the stream at 1.000000 against at most 0.74 at any other position
  (`checks.py`, checks 3 and 4).
- **Limit.** The amplitude and noise scale of each spectrum are estimates. Only 16,000 MATLAB draws
  are stored here, so 784 cells are not covered.

## Paper

Ding Wen, Jing Feng, Ruiping Deng, Kai Li, Hongjie Zhang. "Zn/Pt dual-site single-atom driven
difunctional superimposition-augmented sonosensitizer for sonodynamic therapy boosted ferroptosis
of cancer." *Nature Communications* 15, 9359 (2024).
[doi:10.1038/s41467-024-53488-8](https://doi.org/10.1038/s41467-024-53488-8) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11522694).

## Dataset

Two sheets of the workbook the paper calls the Source Data file are cited in the first Results
paragraph:

> "Firstly, TiO2 nanospheres were treated in a reducing atmosphere to form D-TiO2 with rich oxygen vacancies (Supplementary Fig. 1). As shown in Supplementary Fig. 2, the g value of D-TiO2 is 2.004, which can be attributed to the oxygen vacancies consistent with the above result." (Results, "Synthesis and characterization of the high-performance Zn/Pt SATs")

- **Supplementary Fig. 1** (rows 4-1027): field (G) and intensity (a.u.) of TiO2 and of D-TiO2, 1,024
  points from 3300 to 3600 G (`supp_fig1.csv`).
- **Supplementary Fig. 2** (rows 3-947): g-factor and intensity (a.u.), 945 points from 2.08013 to
  1.91996 (`supp_fig2.csv`).
- **Methods:** "Electron paramagnetic resonance (EPR) spectra and electron spin resonance (ESR)
  spectra were taken on a Bruker A300." (Characterizations)
- **Data availability:** "All data are available in the main text, Supplementary Information, or Source Data file." (Data availability)
- The paper says nothing about simulated, random or synthetic values in these figures (its only
  simulation is density functional theory). The figures' captions are in the Supplementary
  Information PDF, which we did not have.

## Finding

These lines reproduce both spectra in MATLAB:

```matlab
rng(0)
z = randn(16400,1);                     % draws 1-13326 and 14351-15376 are not used
x = linspace(3300, 3600, 1024)';        % field (G)
d = x - x(491);  W = 3.455*sqrt(3)/2;   % centre 3443.695 G, peak-to-peak width 3.455 G
shape = d ./ (d.^2 + W^2).^2;           % derivative of a Lorentzian line
TiO2  = -44546.790564*shape + 430.529915542*z(13327:14350);
DTiO2 = -783141.17869*shape + 442.1409381*z(15377:16400);
% values are printed with five decimals
% Supplementary Fig. 2 intensity = DTiO2(64:1008), to five significant digits
```

- **Distributions.** The noise is Gaussian with SD 430.53 (TiO2) and 442.14 (D-TiO2), which is 0.399
  and 0.023 of the line's peak-to-peak height (check 5).
- **Stream positions.** Consecutive draws from 0-based positions 13,326 (TiO2) and 15,376 (D-TiO2),
  that is 13 and 15 blocks of 1,025 draws plus one (check 7).
- **Derived columns.** The Supplementary Fig. 2 intensities are D-TiO2 rows 64-1008 to five
  significant digits (all 561 covered cells from the unrounded generated values; 942 of 945 from the
  printed values, check 2). Its g-factor is 6902.857143 divided by the field (945 of 945, check 1);
  g = 2.00449 at the line centre.
- **Not described as simulated.** The paper presents the spectra as measurements.

`python replay.py` (NumPy, plus MATLAB's exported `randn` values) writes `compare.csv` and prints:

```
2129 of 2129 claimed cells reproduced at the printed precision (Supplementary Figs. 1 and 2, intensity columns; 80 one-unit near-misses listed separately).
```

`replay.m` (MATLAB or Octave) prints the same count.

## Published vs generated values

Generated values are rounded as printed. `compare.csv` has the exact values and differences for
all 2,993 cells (generated is blank beyond the stored draws). The dagger marks one of the 80
one-unit near-misses (see "Not explained"); every other pair shown is identical.

TiO2 and D-TiO2, Supplementary Fig. 1 (rows around the line centre, and the end of the stored D-TiO2 draws):

<table>
  <thead>
    <tr><th rowspan="2">sheet row</th><th rowspan="2">field (G)</th><th colspan="2">TiO2: Intensity (a.u.)</th><th colspan="2">D-TiO2: Intensity (a.u.)</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>4</td><td>3300</td><td>-408.0199</td><td>-408.0199</td><td>152.38248</td><td>152.38248</td></tr>
    <tr><td>5</td><td>3300.29326</td><td>-149.2112</td><td>-149.2112</td><td>229.98127</td><td>229.98127</td></tr>
    <tr><td>6</td><td>3300.58651</td><td>-144.75615</td><td>-144.75615</td><td>520.75416</td><td>520.75416</td></tr>
    <tr><td>7</td><td>3300.87977</td><td>248.93596</td><td>248.93596</td><td>387.23756</td><td>387.23756</td></tr>
    <tr><td>8</td><td>3301.17302</td><td>105.11385</td><td>105.11385</td><td>-682.41721</td><td>-682.41721</td></tr>
    <tr><td colspan="6">&hellip;</td></tr>
    <tr><td>492</td><td>3443.1085</td><td>-215.6432</td><td>-215.6432</td><td>4482.02604</td><td>4482.02604</td></tr>
    <tr><td>493</td><td>3443.40176</td><td>-331.73719</td><td>-331.73719</td><td>3015.04928</td><td>3015.04928</td></tr>
    <tr><td>494</td><td>3443.69501</td><td>-95.09701</td><td>-95.09701</td><td>-633.15279</td><td>-633.15279</td></tr>
    <tr><td>495</td><td>3443.98827</td><td>387.23508</td><td>387.23508</td><td>-2858.3402</td><td>-2858.3402</td></tr>
    <tr><td>496</td><td>3444.28152</td><td>-277.17945</td><td>-277.17945</td><td>-4821.80172</td><td>-4821.80172</td></tr>
    <tr><td colspan="6">&hellip;</td></tr>
    <tr><td>625</td><td>3482.11144</td><td>191.207</td><td>191.207</td><td>-182.90037</td><td>-182.90037</td></tr>
    <tr><td>626</td><td>3482.40469</td><td>464.49292</td><td>464.49292</td><td>139.10693</td><td>139.10693</td></tr>
    <tr><td>627</td><td>3482.69795</td><td>232.27153</td><td>232.27153</td><td>339.31219</td><td>339.31219</td></tr>
    <tr><td>628</td><td>3482.9912</td><td>259.69548</td><td>259.69548</td><td>399.23719</td><td>—</td></tr>
    <tr><td>629</td><td>3483.28446</td><td>-731.33369</td><td>-731.33369</td><td>-534.40398</td><td>—</td></tr>
    <tr><td colspan="6">&hellip;</td></tr>
    <tr><td>1025</td><td>3599.41349</td><td>-100.34158</td><td>-100.34158</td><td>12.6024</td><td>—</td></tr>
    <tr><td>1026</td><td>3599.70675</td><td>-765.05134</td><td>-765.05134</td><td>-127.87808</td><td>—</td></tr>
    <tr><td>1027</td><td>3600</td><td>-265.30302</td><td>-265.30301&nbsp;&dagger;</td><td>-114.56576</td><td>—</td></tr>
  </tbody>
</table>

Supplementary Fig. 2 (D-TiO2 again; generated to five significant digits):

<table>
  <thead>
    <tr><th>sheet row</th><th>g-factor</th><th>published</th><th>generated (5 significant digits)</th></tr>
  </thead>
  <tbody>
    <tr><td>3</td><td>2.08013</td><td>-318.31</td><td>-318.31</td></tr>
    <tr><td>4</td><td>2.07995</td><td>-433.53</td><td>-433.53</td></tr>
    <tr><td>5</td><td>2.07976</td><td>602.39</td><td>602.39</td></tr>
    <tr><td>6</td><td>2.07958</td><td>900.38</td><td>900.38</td></tr>
    <tr><td colspan="4">&hellip;</td></tr>
    <tr><td>559</td><td>1.98271</td><td>-594.55</td><td>-594.55</td></tr>
    <tr><td>560</td><td>1.98254</td><td>103.65</td><td>103.65</td></tr>
    <tr><td>561</td><td>1.98238</td><td>-182.9</td><td>-182.9</td></tr>
    <tr><td>562</td><td>1.98221</td><td>139.11</td><td>139.11</td></tr>
    <tr><td>563</td><td>1.98204</td><td>339.31</td><td>339.31</td></tr>
    <tr><td>564</td><td>1.98188</td><td>399.24</td><td>—</td></tr>
    <tr><td>565</td><td>1.98171</td><td>-534.4</td><td>—</td></tr>
    <tr><td colspan="4">&hellip;</td></tr>
    <tr><td>947</td><td>1.91996</td><td>-549.74</td><td>—</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **Field grid.** The two field columns are identical and equal 3300 + 300k/1023 in 988 of 1,024
   cells at five decimals; the other 36 differ by one unit of the fifth decimal.
2. **Supplementary Fig. 2 is the D-TiO2 spectrum cropped.** 942 of its 945 intensities equal D-TiO2
   rows 64-1008 rounded to five significant digits (the other three are five-decimal values ending in 5).
3. **Stream match.** Third differences of the published TiO2 column against the stream: 1.000000
   at position 13,326, at most 0.736 over the other 14,976. D-TiO2 (624 values): 0.999909 against 0.756.
4. **A clean line is left.** Published minus `sigma * randn` is antisymmetric about grid point 491
   to within 1.1e-5 over 490 pairs (TiO2) and 9.9e-6 over 133 pairs (D-TiO2), with the same centre
   and width in both.
5. **Noise against signal.** The noise SD is 0.399 (TiO2) and 0.023 (D-TiO2) of the line's
   peak-to-peak height, 1079.8 and 18983.9.
6. **Rows beyond the stored draws.** For D-TiO2 rows 625-1024, (published - line)/sigma has mean
   -0.015 and SD 0.919 over 400 values; over the 624 covered rows it equals the stored draws to 1.2e-08.
7. **Stream layout.** 13,326 = 13 x 1,025 + 1; 15,376 = 15 x 1,025 + 1; 1,026 draws lie between.
8. **One-unit differences.** 80 cells (TiO2 55 of 1,024; D-TiO2 25 of 624) differ by 5.0e-06 to 5.5e-06.
9. **Possible cause.** Rounding generated values to six decimals before writing five raises the equal
   cells from 969 to 1,008 (TiO2), 599 to 609 (D-TiO2) and the field grid from 988 to 1,012, not to all.

## Not explained

- **The 80 one-unit differences.** The field grid, where no random number is involved, shows the same
  effect in 36 cells, which is consistent with a rounding step in how the table was written. We did not find it.
- **The constants.** The amplitudes and noise scales in the recipe are estimates, not recognised
  numbers; `replay.py` fixes the line width at 3.455 G and the centre at grid point 491 (found by fitting).
- **Draws beyond 16,000.** D-TiO2 rows 625-1024 (400 cells) and Supplementary Fig. 2 rows 562-945
  (384 cells) need draws 16,001-16,400. Their implied noise is close to standard normal (check 6;
  the SD 0.919 is a little low).
- **Unused draws.** Draws 1-13,326 and 14,351-15,376 feed no column of the workbook. The other
  EPR/ESR columns (Fig. 4 and others) do not match: a scan of the workbook's 138 numeric runs of
  200+ values against `randn` for seed 0, and for all 1,105 seeds of the `randn` and legacy
  generators, finds no correlation above 0.55 (seed 0) or 0.70 (any seed) beyond the four segments
  here (`screen/`).

## Open checks

- Run `replay.m` in MATLAB (not run there yet); it also reports the 784 cells beyond the stored draws.
- Compare with the raw instrument files. The Data availability statement says: "If any raw data
  files are needed in another format, they are available from the corresponding author upon
  request." We did not ask.
- Look for an earlier version of the work (not searched).

## Technical notes

- **The stream.** MATLAB's `randn` is a ziggurat transform of the Mersenne Twister stream and has no
  NumPy or Octave equivalent. `matlab_randn_seed0.csv` holds the first 16,000 values of
  `rng(0); randn(16000,1)`, exported from MATLAB R2026b; `rng(0)` is the Mersenne Twister
  seeded with 5489. The detector counts 0-based positions (13,326, 15,376, and 15,439 for
  Supplementary Fig. 2); the draws above are 1-based.
- **Why the screen found only parts.** An affine fit cannot see noise on a line. The `rngdetect`
  screen matched 17 windows in the line's far tails (12 in Supplementary Fig. 1, 5 in
  Supplementary Fig. 2). The replay kit lists them but cannot replay MATLAB `randn`, and its note on
  NumPy's polar method does not apply.
- **Rounding.** Supplementary Fig. 1 has five decimals, Supplementary Fig. 2 five significant
  digits; `replay.py` compares `round(v*1e5)` and `"%.5g"` values.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why
  the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents
as data or results exactly from a standard random-number generator with a well-known seed. The
scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used
that language), so you do not need to trust any detection tool: run them and compare the output
with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does not
reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13986–14349 | — of 364 |
| F1B2 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13326–13648 | — of 323 |
| F1B3 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15376–15645 | — of 270 |
| F1B4 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13674–13702 | — of 29 |
| F1B5 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15689–15716 | — of 28 |
| F1B6 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13700–13716 | — of 17 |
| F1B7 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15717–15733 | — of 17 |
| F1B8 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13918–13933 | — of 16 |
| F1B9 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15739–15749 | — of 11 |
| F1B10 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15983–15993 | — of 11 |
| F1B11 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13910–13919 | — of 10 |
| F1B12 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 1], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 13716–13724 | — of 9 |
| F2B1 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 2], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15439–15651 | — of 213 |
| F2B2 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 2], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15689–15716 | — of 28 |
| F2B3 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 2], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15717–15733 | — of 17 |
| F2B4 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 2], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15739–15749 | — of 11 |
| F2B5 | 41467_2024_53488_MOESM6_ESM.xlsx [Supplementary Fig. 2], column 'Intensity (a.u.)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 15983–15993 | — of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `supp_fig1.csv`, `supp_fig2.csv` | the two Source Data sheets, transcribed (1,024 and 945 rows) |
| `matlab_randn_seed0.csv` | first 16,000 values of MATLAB `rng(0); randn(16000,1)` (R2026b) |
| `replay.py` | regenerates the intensity columns and writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m` | the same recipe in MATLAB; also runs in GNU Octave |
| `checks.py` | the supporting observations |
| `scan_columns.py`, `screen/` | scan of the workbook's other columns for the same noise (needs the workbook in `sources/`), with its saved output |
| `compare.csv` | published, generated and difference for every cell |
| `requirements.txt` | `numpy`, `openpyxl` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by financial aid from the National Key Research and Development Program of China (2021YFF0701800, J.F. and 2022YFB3503700, J.F.), the National Natural Science Foundation of China (22020102003, H.Z.), the Youth Innovation Promotion Association of Chinese Academy of Sciences (Y201947, J.F.), and Jilin Province Science and Technology Development Plan Project (20220101063JC, J.F.)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
