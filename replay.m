% Regenerate Source Data sheets Fig 2I, Fig 3C, Fig 4A, Fig 4B, Fig 4C and Fig 5B of
% Acari et al., "A plasmonic biosensor pre-diagnostic tool for Familial Mediterranean Fever",
% Nature Communications 15, 8515 (2024), https://doi.org/10.1038/s41467-024-52961-8.
% Runs in MATLAB and in GNU Octave:   octave --no-gui --quiet replay.m
%
% MATLAB: rng(0) (= rng('default'), the Mersenne Twister seeded with 5489), then rand and randn.
% Octave: its randn is a different algorithm, so the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded for rand, and
% zig_randn_from_state.m rebuilds MATLAB's ziggurat randn from it.
% Indices are 1-based here (draw k in replay.py is element k+1 here).

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
  U = rand(6336, 1);
  Z = zig_randn_from_state(610, 'mt19937_seed5489_state.txt');
else
  rng(0); U = rand(6336, 1);
  rng(0); Z = randn(610, 1);
end
printf('first randn draws: %.4f %.4f %.4f %.4f  (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)\n', Z(1:4));

sig5 = @(x) round(x .* 10 .^ (4 - floor(log10(abs(x))))) ./ 10 .^ (4 - floor(log10(abs(x))));
r4 = @(x) round(x * 1e4) / 1e4;
r5 = @(x) round(x * 1e5) / 1e5;
tol = 1e-9;

% cells inside the blocks that the draw at their position does not reproduce (as in replay.py)
skip4A = {'J2'};
skip4C = {'A6','A12','A13','B4','B5','B11','B12','B13','D8','D13','K6','K7','K13','M10','M11'};
skip5B = {'L7','L13','L16','Z8','Z12','Z14','AB16','AD8','AD12','AF15','AF16','AH7','AH12', ...
          'AJ9','AJ11','AL7','AL9','AL11','AL15','AN9','AN10','AN15','AP13','AP15','AR9', ...
          'AR12','AR14','AT8','AT11','AX14','AX15','AX16','AZ8','AZ10','AZ13','BB7','BB8', ...
          'BD7','BD8','BD13','BD16'};
letters = {'A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U', ...
           'V','W','X','Y','Z','AA','AB','AC','AD','AE','AF','AG','AH','AI','AJ','AK','AL','AM', ...
           'AN','AO','AP','AQ','AR','AS','AT','AU','AV','AW','AX','AY','AZ','BA','BB','BC','BD', ...
           'BE','BF','BG','BH'};
ok_all = 0; n_all = 0;

% ---- Fig 2I (uniform draws 1001-1050, 1151-1200, 1601-1650)
D = dlmread('source_data_fig2I.csv', ',', 1, 0);
G = [518.5 + 6.65 * U(1001:1050), 49.5 + 3.5 * U(1151:1200), 61 + 11.5 * U(1601:1650)];
ok = sum(sum(abs(r5(G) - D(:, 2:4)) < tol)); n = 150;
printf('Fig 2I: %d of %d cells reproduced\n', ok, n); ok_all += ok; n_all += n;

% ---- Fig 3C (uniform draws 5570-5770 and 6173-6336; curve constants fitted, see replay.py)
D = dlmread('source_data_fig3C.csv', ',', 1, 0);
t = D(:, 2); G = zeros(365, 1);
G(1:80) = -1.5744105 + 4 * U(5570:5649);
G(81:201) = 20.05296962 - 19.62738076 * exp(-0.14962762 * (t(81:201) - 8.1)) + 4 * U(5650:5770);
G(202:365) = 17.4947169 + 4 * U(6173:6336);
ok = sum(abs(r5(G) - D(:, 3)) < tol); n = 365;
printf('Fig 3C: %d of %d cells reproduced\n', ok, n); ok_all += ok; n_all += n;

% ---- Fig 4A and Fig 4B: Z reshaped as randn(10, 18); column k+1 = draws 10k+1 .. 10k+10
M = reshape(Z(1:180), 10, 18);
D = dlmread('source_data_fig4A.csv', ',', 1, 0);
slot = [3 16 17 6 7 8 9 10 11 12];
a = [94.1254 97.0754 94.2 94.2 94.32 94.39 94.35 94.35 94.2032 97.2121];
b = [0.13 0.10 0.10 0.13 0.11 0.11 0.12 0.14 0.11 0.14];
ok = 0; n = 0;
for j = 1:10
  g = a(j) + b(j) * M(:, slot(j) + 1);
  for i = 1:10
    cell = sprintf('%s%d', letters{j}, i + 1);
    if any(strcmp(cell, skip4A)), continue; end
    n += 1; ok += abs(r4(g(i)) - D(i, j + 1)) < tol;
  end
end
printf('Fig 4A: %d of %d cells reproduced\n', ok, n); ok_all += ok; n_all += n;
D = dlmread('source_data_fig4B.csv', ',', 1, 0);
G = [94.0832 + 0.11 * M(:, 14), 97.1221 + 0.14 * M(:, 15), 97.1433 + 0.14 * M(:, 16)];
ok = sum(sum(abs(r4(G) - D(:, 2:4)) < tol)); n = 30;
printf('Fig 4B: %d of %d cells reproduced\n', ok, n); ok_all += ok; n_all += n;

% ---- Fig 4C: randn(10, 19); slot 13 (draws 121-130) is not in the sheet
M = reshape(Z(1:190), 10, 19);
D = dlmread('source_data_fig4C.csv', ',', 1, 0);
cols = {'A','B','C','D','E','F','G','H','J','K','L','M','N','O','P','Q','R','S'};
slot = [0 1 2 3 4 5 6 7 8 9 10 11 13 14 15 16 17 18];
a = [2.70 2.65 2.78 2.71 2.69 2.00 1.10 0.50 2.90 2.93 2.95 2.88 2.92 2.90 2.88 2.10 1.20 0.70];
b = [0.10 0.12 0.09 0.13 0.11 0.08 0.05 0.04 0.10 0.14 0.11 0.10 0.11 0.09 0.12 0.08 0.05 0.04];
ok = 0; n = 0;
for j = 1:18
  g = a(j) + b(j) * M(:, slot(j) + 1);
  for i = 1:10
    cell = sprintf('%s%d', cols{j}, i + 3);
    if any(strcmp(cell, skip4C)), continue; end
    n += 1; ok += abs(r4(g(i)) - D(i, j + 1)) < tol;
  end
end
printf('Fig 4C: %d of %d cells reproduced\n', ok, n); ok_all += ok; n_all += n;

% ---- Fig 5B: randn(10, 61); sheet column c = matrix column c+1; value = mean + mean*cv*z
M = reshape(Z(1:610), 10, 61);
D = dlmread('source_data_fig5B.csv', ',', 1, 0);
mean_ = [73 333 88 178 100 152 60 180 59 92 107 458 47 224 72 168 109 335 50 229 85 318 78 132 ...
         85 1299 101 1660 84 2001 80 1362 85 1430 78 1589 55 1345 84 1530 82 1498 100 1585 67 ...
         1378 70 1469 88 1551 70 1650 100 1741 77 1400 85 1300 55 1345];
cv = [.075 .105 .085 .095 .07 .11 .1 .1 .09 .105 .095 .11 .075 .095 .1 .11 .09 .105 .09 .105 ...
      .075 .11 .1 .105 .085 .11 .1 .12 .075 .13 .09 .135 .105 .13 .08 .135 .08 .125 .085 .125 ...
      .09 .12 .105 .13 .105 .13 .09 .115 .095 .11 .08 .09 .085 .11 .09 .11 .075 .12 .11 .105];
ok = 0; n = 0;
for c = 1:60
  g = mean_(c) + mean_(c) * cv(c) * M(:, c + 1);
  for i = 1:10
    cell = sprintf('%s%d', letters{c}, i + 6);
    if any(strcmp(cell, skip5B)), continue; end
    if c <= 25, p = r4(g(i)); else, p = sig5(g(i)); end
    n += 1; ok += abs(p - D(i, c + 1)) < tol;
  end
end
printf('Fig 5B: %d of %d cells reproduced\n', ok, n); ok_all += ok; n_all += n;

printf('\n%d of %d claimed cells reproduced in MATLAB/Octave.\n', ok_all, n_all);
