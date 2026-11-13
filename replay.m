% Regenerate the intensity columns of Supplementary Figs. 1 and 2 in the Source Data file of Wen et
% al. (2024), Nat. Commun. 15, "Zn/Pt dual-site single-atom driven difunctional superimposition-
% augmented sonosensitizer for sonodynamic therapy boosted ferroptosis of cancer", and compare every
% cell with the published value. Runs in MATLAB and in GNU Octave.
%
% In MATLAB the recipe is (constants A and sigma were estimated from the published values; see README):
%   rng(0); z = randn(16400, 1);
%   x = linspace(3300, 3600, 1024)';  d = x - x(491);  W = 3.455 * sqrt(3) / 2;
%   line = d ./ (d.^2 + W^2).^2;                     % derivative of a Lorentzian, centre at x(491)
%   TiO2   = A_B * line + sigma_B * z(13327:14350);
%   DTiO2  = A_D * line + sigma_D * z(15377:16400);
%   Fig. 2 intensity = DTiO2(64:1008) rounded to five significant digits
% In MATLAB the script computes z itself and checks it against matlab_randn_seed0.csv. Octave's randn
% is a different transform, so under Octave z is read from matlab_randn_seed0.csv (the first 16,000
% values, exported from MATLAB R2026b); D-TiO2 rows beyond 16,000 draws are then not covered.
% A cell is reproduced when the generated value rounded to the printed precision (5 decimals for
% Supplementary Fig. 1; 5 significant digits for Supplementary Fig. 2) equals the published value.
% Cells in the near-miss lists differ by one unit of the last printed digit and are not claimed.

W = 3.455 * sqrt(3) / 2;
x = 3300 + 300 * (0:1023)' / 1023;
d = x - x(491);
line = d ./ (d.^2 + W^2).^2;

e = dlmread('matlab_randn_seed0.csv', ',', 1, 0);
if exist('OCTAVE_VERSION', 'builtin')
  zfull = e(:, 2);
  src = 'Octave: randn values read from matlab_randn_seed0.csv, first 16000 only';
else
  rng(0);
  zall = randn(16400, 1);
  fprintf('MATLAB randn equals matlab_randn_seed0.csv values 1-16000: %d\n', isequal(zall(1:16000), e(:, 2)));
  zfull = zall(1:16000);
  src = 'MATLAB: rng(0); randn';
end
nz = numel(zfull);

f1 = dlmread('supp_fig1.csv', ',', 1, 0);   % sheet_row, TiO2 field, TiO2 intensity, D-TiO2 field, D-TiO2 intensity
f2 = dlmread('supp_fig2.csv', ',', 1, 0);   % sheet_row, g-factor, intensity

% spectrum: stream position (1-based first draw), A, sigma
posB = 13327;  AB = -44546.790564;  sB = 430.529915542;
posD = 15377;  AD = -783141.17869;  sD = 442.1409381;
nearB = [12 31 38 45 71 104 110 111 119 128 172 184 186 196 209 252 265 289 313 330 349 385 390 393 404 454 458 460 474 501 510 532 541 549 559 571 621 630 646 653 729 737 749 754 790 798 821 847 855 859 933 970 977 985 1024];
nearD = [8 41 43 60 72 132 145 150 189 192 235 252 288 304 324 340 345 347 414 415 440 445 508 550 563];

total = 0; claimed = 0;

% TiO2
n = min(1024, nz - posB + 1);
g = AB * line(1:n) + sB * zfull(posB:posB + n - 1);
pub = f1(1:n, 3);
good = (round(g * 1e5) == round(pub * 1e5));
c = true(n, 1); c(nearB) = false;
fprintf('TiO2: %d of %d covered cells reproduced; %d listed near-misses, %d of them confirmed different\n', nnz(good & c), nnz(c), numel(nearB), nnz(~good(nearB)));
total = total + nnz(good & c); claimed = claimed + nnz(c);

% D-TiO2
n = min(1024, nz - posD + 1);
gD = AD * line(1:n) + sD * zfull(posD:posD + n - 1);
pub = f1(1:n, 5);
good = (round(gD * 1e5) == round(pub * 1e5));
c = true(n, 1); c(nearD) = false;
fprintf('D-TiO2: %d of %d covered cells reproduced; %d listed near-misses, %d of them confirmed different\n', nnz(good & c), nnz(c), numel(nearD), nnz(~good(nearD)));
total = total + nnz(good & c); claimed = claimed + nnz(c);

% Supplementary Fig. 2: D-TiO2 rows 64 onwards, five significant digits
n2 = numel(gD) - 63;
g2 = gD(64:64 + n2 - 1);
pub = f2(1:n2, 3);
u = 10 .^ (floor(log10(abs(g2))) - 4);
good = (abs(round(g2 ./ u) .* u - pub) < 1e-9 * max(1, abs(pub)));
fprintf('Fig. 2: %d of %d covered cells reproduced\n', nnz(good), n2);
total = total + nnz(good); claimed = claimed + n2;

if ~exist('OCTAVE_VERSION', 'builtin')
  % information only, not claimed: D-TiO2 rows 625-1024 and Supplementary Fig. 2 rows 562-945 need draws 16001-16400
  gx = AD * line(625:1024) + sD * zall(posD + 624:posD + 1023);
  fprintf('MATLAB only, beyond the stored draws: %d of 400 D-TiO2 cells equal at 5 decimals\n', nnz(round(gx * 1e5) == round(f1(625:1024, 5) * 1e5)));
  gx2 = gx(1:384);
  ux = 10 .^ (floor(log10(abs(gx2))) - 4);
  fprintf('MATLAB only, beyond the stored draws: %d of 384 Supplementary Fig. 2 cells equal at 5 significant digits\n', nnz(abs(round(gx2 ./ ux) .* ux - f2(562:945, 3)) < 1e-9 * max(1, abs(f2(562:945, 3)))));
end
fprintf('(%s)\n', src);
fprintf('\n%d of %d claimed cells reproduced in MATLAB/Octave (Supplementary Figs. 1 and 2, intensity columns).\n', total, claimed);
if total ~= claimed
  exit(1);
end
