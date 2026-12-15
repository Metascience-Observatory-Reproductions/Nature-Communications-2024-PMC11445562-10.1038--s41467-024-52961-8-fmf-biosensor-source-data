# Reproducing data in "A plasmonic biosensor pre-diagnostic tool for Familial Mediterranean Fever" with a random number generator

**Summary**

- 1,368 cells in six sheets of the paper's Source Data workbook (Fig 2I, Fig 3C, Fig 4A, Fig 4B, Fig 4C, Fig 5B) equal the output of MATLAB's default random streams after `rng(0)`. That covers every value of 2I, 3C and 4B and all but 57 values of 4A, 4C and 5B.
- Recipe: each column is `mean + sd × randn` (Fig 4A–4C, Fig 5B; 10 draws per column, columns taken in order from one `randn(10, k)` matrix per figure) or `lo + range × rand` (Fig 2I). The Fig 3C time course is uniform noise `4 × rand` on a flat baseline, an exponential rise and a plateau.
- 54 of the 57 remaining cells equal the draw at their own stream position plus a round number (for example +200 or −100 in Fig 5B, +0.4 or −0.1 in Fig 4C). The published Fig. 5B plots the dots at these shifted values.
- The paper presents these values as measurements: 50 plasmonic chips (Fig. 2I), a real-time sensor trace (Fig. 3C), "n = 10 independent experiments" per bar (Fig. 4), and clinical samples from 12 healthy children and 18 patients (Fig. 5B). It does not say that any of them were simulated, and the authors' linked code contains no random-number calls.
- The Fig. 5B means are the per-sample integers in sheets Fig 5D and Fig SI2A. The published figures plot the file's values; the Fig. 4 error bars run from each bar's minimum to maximum, not "double the standard deviation" as the legend says.

## Paper

Idil Karaca Acari, Fatma Kurul, Meryem Beyza Avci, S. Deniz Yasar, Seda Nur Topkaya, Ceyhun Açarı, Erbil Ünsal, Balahan Makay, Süleyman Köytepe, Burhan Ateş, İsmet Yilmaz, Turgay Seçkin, Arif E. Cetin.
"A plasmonic biosensor pre-diagnostic tool for Familial Mediterranean Fever". *Nature Communications* 15, 8515 (2024).
DOI: [10.1038/s41467-024-52961-8](https://doi.org/10.1038/s41467-024-52961-8) · Europe PMC: [PMC11445562](https://europepmc.org/article/PMC/PMC11445562)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-024-52961-8 and download the Source Data file listed under "Source data" (`41467_2024_52961_MOESM4_ESM.zip`; it contains `Source Data.xlsx`). The values are in these sheets:
   - `Fig 2I`, columns A–C (`Res. (nm)`, `fwhm (nm)`, `ratio (%)`), rows 2–51;
   - `Fig 3C`, column B (`Delta SI`), rows 2–366;
   - `Fig 4A`, columns A–J, rows 2–11;
   - `Fig 4B`, columns A–C, rows 2–11;
   - `Fig 4C`, columns A–H and J–S, rows 4–13;
   - `Fig 5B`, columns A–BH, rows 7–16.

   The files `source_data_fig*.csv` in this repository transcribe these sheets, plus `Fig 3D`, `Fig 5C`, `Fig 5D` and `Fig SI2A`, which `checks.py` uses. Each keeps the sheet row and the column letter, so you can check them against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2024-PMC11445562-10.1038--s41467-024-52961-8-fmf-biosensor-source-data.git
   cd Nature-Communications-2024-PMC11445562-10.1038--s41467-024-52961-8-fmf-biosensor-source-data
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   `replay.py` needs only NumPy. MATLAB's `rand` after `rng(0)` is the Mersenne Twister seeded with 5489, the same stream as NumPy's legacy `RandomState(5489)`, which has not changed between NumPy versions. MATLAB's `randn` is rebuilt in `replay.py` on the same generator's 32-bit words. For `replay.m` you also need GNU Octave (or MATLAB).
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   first randn draws: 0.5377 1.8339 -2.2588 0.8622  (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)
   Fig 2I: 150 of 150 cells reproduced
   Fig 3C: 365 of 365 cells reproduced
   Fig 4A: 99 of 99 cells reproduced; 1 more cell in these blocks differs (not counted)
   Fig 4B: 30 of 30 cells reproduced
   Fig 4C: 165 of 165 cells reproduced; 15 more cells in these blocks differ (not counted)
   Fig 5B: 559 of 559 cells reproduced; 41 more cells in these blocks differ (not counted)

   1368 of 1368 claimed cells reproduced.
   ```
   Success means the last line above and exit status 0. The script also writes `compare.csv`, with the published value, the generated value and their difference for every cell in the blocks (1,425 cells, including the 57 that differ).
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   u = np.random.RandomState(5489).random_sample(1650)   # = MATLAB: rng(0); u = rand(1650, 1)
   for k in range(3):
       print(f"{518.5 + 6.65 * u[1000 + k]:.5f}  {49.5 + 3.5 * u[1150 + k]:.5f}  {61 + 11.5 * u[1600 + k]:.5f}")
   ```
   prints
   ```
   522.69741  51.99751  68.73111
   520.86124  51.66418  65.96238
   525.13007  50.70151  68.98564
   ```
   These are sheet `Fig 2I`, cells A2:C4: `Res. (nm)` 522.69741, 520.86124, 525.13007; `fwhm (nm)` 51.99751, 51.66418, 50.70151; `ratio (%)` 68.73111, 65.96238, 68.98564.
6. **The other language.** `octave --no-gui --quiet replay.m` (or run `replay.m` in MATLAB) ends with `1368 of 1368 claimed cells reproduced in MATLAB/Octave.`

## Dataset

The workbook `Source Data.xlsx` has 20 sheets, one per figure panel. The data availability statement reads: "Data supporting the findings of this study are available in the article, its Supplementary information, the source data file and from the corresponding author upon request. Source data are provided with this paper."

What the paper says the six sheets are:

- **Fig 2I.** "Variations within the resonance wavelength (λ, left) and the linewidth (full-width half-maximum - FWHM, middle) of the transmission resonance supported by n = 50 plasmonic chips with different surface coverage ratios (right)." (Fig. 2 legend). Results: "Analyzing 50 plasmonic chips, we found that the surface coverage ratio centers at 66.32% with a standard deviation of 3.32%."
- **Fig 3C.** "Real-time changes in the spectral integral value for the IgG-coated nanoparticles: initial response (t = 0–6 min., blue curve), pyrin protein flowed over the sensing surface (t = 6–21 min., green curve), and surface saturation with pyrin protein (t = 21–30 min., orange curve)." (Fig. 3 legend)
- **Fig 4A–C.** Spectral integral values for anti-pyrin antibody, pyrin and other proteins (A), pyrin under PBS and artificial serum (B), and two storage methods over time (C). The legend says: "In the figures, bars correspond to the mean spectral integral values for n = 10 independent experiments, and the error bars represent double the standard deviation." (Fig. 4 legend)
- **Fig 5B.** "Corrected spectral integral (SI) values determined for the control (gray bars) and sensor (blue bars: healthy samples, red bars: patient samples) channels in the flow cell. Total number of clinical samples, e.g., n (healthy) = 12 and n (patient) = 18." "In the figure, squares correspond to the mean spectral values for ten independent experiments, and the error bars represent double the standard deviation." (Fig. 5 legend). Methods (Statistics and reproducibility): "We collected data from a group consisting of 20 FMF patients and 13 control individuals, ranging in age from 0 to 18 years."

The only simulations the paper describes are FDTD field calculations (Fig. 2C, D), which are not in these sheets. The code availability statement points to a Zenodo record (10.5281/zenodo.13731628) holding `Controller.py` (instrument GUI) and `Transmission.m` (spectrum processing). Neither file calls a random-number function.

## Finding

```matlab
% Fig. 2I and Fig. 3C: uniform draws, U(k) = k-th value of rand after rng(0)
rng(0);
U = rand(6336, 1);

% Fig. 2I: 50 plasmonic chips
resonance = 518.5 + 6.65 * U(1001:1050);   % 'Res. (nm)'
fwhm      = 49.5  + 3.5  * U(1151:1200);   % 'fwhm (nm)'
ratio     = 61    + 11.5 * U(1601:1650);   % 'ratio (%)'

% Fig. 3C: 'Delta SI' at t = 0.1 to 36.5 min in steps of 0.1, noise 4*u on three segments
t = (1:365)' / 10;
delta_si = zeros(365, 1);
for i = 1:365
  if i <= 80                         % baseline, t = 0.1-8.0
    delta_si(i) = -1.5744105 + 4 * U(5569 + i);
  elseif i <= 201                    % rise, t = 8.1-20.1 (curve constants fitted)
    delta_si(i) = 20.05296962 - 19.62738076 * exp(-0.14962762 * (t(i) - 8.1)) + 4 * U(5569 + i);
  else                               % plateau, t = 20.2-36.5
    delta_si(i) = 17.4947169 + 4 * U(5971 + i);
  end
end

% Fig. 4A and Fig. 4B: one 10 x 18 matrix of normal draws after rng(0)
rng(0);
Z = randn(10, 18);
fig4A = zeros(10, 10);
fig4A(:, 1)  = 94.1254 + 0.13 * Z(:, 4);    % Anti-Pyrin
fig4A(:, 2)  = 97.0754 + 0.10 * Z(:, 17);   % Pyrin
fig4A(:, 3)  = 94.2    + 0.10 * Z(:, 18);   % CRP
fig4A(:, 4)  = 94.2    + 0.13 * Z(:, 7);    % TNF-a
fig4A(:, 5)  = 94.32   + 0.11 * Z(:, 8);    % IL-6
fig4A(:, 6)  = 94.39   + 0.11 * Z(:, 9);    % Albumin
fig4A(:, 7)  = 94.35   + 0.12 * Z(:, 10);   % IgG
fig4A(:, 8)  = 94.35   + 0.14 * Z(:, 11);   % Transferrin
fig4A(:, 9)  = 94.2032 + 0.11 * Z(:, 12);   % Anti-Pyrin (right part)
fig4A(:, 10) = 97.2121 + 0.14 * Z(:, 13);   % Mixture
fig4B = zeros(10, 3);
fig4B(:, 1) = 94.0832 + 0.11 * Z(:, 14);    % Anti-Pyrin
fig4B(:, 2) = 97.1221 + 0.14 * Z(:, 15);    % Pyrin (PBS)
fig4B(:, 3) = 97.1433 + 0.14 * Z(:, 16);    % Pyrin (artificial serum)

% Fig. 4C: one 10 x 19 matrix after rng(0); column 13 is not in the sheet
rng(0);
Z = randn(10, 19);
mean4C = [2.70 2.65 2.78 2.71 2.69 2.00 1.10 0.50 2.90 2.93 2.95 2.88 0 2.92 2.90 2.88 2.10 1.20 0.70];
sd4C   = [0.10 0.12 0.09 0.13 0.11 0.08 0.05 0.04 0.10 0.14 0.11 0.10 0 0.11 0.09 0.12 0.08 0.05 0.04];
fig4C = zeros(10, 19);
for k = 1:19                         % columns 1-8 short-term days, 9-12 and 14-19 long-term months
  fig4C(:, k) = mean4C(k) + sd4C(k) * Z(:, k);
end

% Fig. 5B: one 10 x 61 matrix after rng(0); column 1 is not used
% sheet columns alternate control and sensor, samples 1 to 30
rng(0);
Z = randn(10, 61);
mean5B = [73 333 88 178 100 152 60 180 59 92 107 458 47 224 72 168 109 335 50 229 85 318 78 132 ...
          85 1299 101 1660 84 2001 80 1362 85 1430 78 1589 55 1345 84 1530 82 1498 100 1585 67 ...
          1378 70 1469 88 1551 70 1650 100 1741 77 1400 85 1300 55 1345];
cv5B = [.075 .105 .085 .095 .07 .11 .1 .1 .09 .105 .095 .11 .075 .095 .1 .11 .09 .105 .09 .105 ...
        .075 .11 .1 .105 .085 .11 .1 .12 .075 .13 .09 .135 .105 .13 .08 .135 .08 .125 .085 .125 ...
        .09 .12 .105 .13 .105 .13 .09 .115 .095 .11 .08 .09 .085 .11 .09 .11 .075 .12 .11 .105];
fig5B = zeros(10, 60);
for c = 1:60
  fig5B(:, c) = mean5B(c) + mean5B(c) * cv5B(c) * Z(:, c + 1);
end
```

Rounded as stored in the workbook (5 decimals in Fig 2I and 3C; 4 decimals in Fig 4 and in Fig 5B columns A–Y; 5 significant digits in Fig 5B columns Z–BH), these arrays equal 1,368 published cells. The other 57 cells are discussed below. GNU Octave also runs the program, but its `rand` and `randn` after `rng(0)` are not MATLAB's; `replay.m` shows how to get MATLAB's streams in Octave.

- **Distributions.** Uniform in Fig 2I; normal in Fig 4A–4C (means and SDs to 2–4 decimals) and Fig 5B (integer mean, SD = mean × a coefficient of variation of 0.07–0.135); in Fig 3C a constant or curve plus `4u`. Stream positions are listed under "Blocks by seed".
- **Fig 3C constants.** The baseline and plateau constants are pinned to intervals 4 × 10⁻⁷ and 2 × 10⁻⁷ wide (`checks.py` item 5). The rise curve's constants were fitted here; any constants in the reproducing range work, so the authors' exact curve is not identified.
- **Derived values.** None of these columns is derived from another. The Fig 5B means reappear in sheets Fig 5D and Fig SI2A (`checks.py` item 6).
## Published vs generated values

A sample of cells: first and last cells of blocks, and both ends of each Fig 3C segment. All 1,425 cells are in `compare.csv` (built with `python readme_table.py`).

<table>
<tr><th>sheet</th><th>cell</th><th>column</th><th>stream, draw (0-based)</th><th>published</th><th>generated, rounded as printed</th></tr>
<tr><td>Fig 2I</td><td>A2</td><td>Res. (nm)</td><td>rand 1000</td><td>522.69741</td><td>522.69741</td></tr>
<tr><td>Fig 2I</td><td>A51</td><td>Res. (nm)</td><td>rand 1049</td><td>523.83391</td><td>523.83391</td></tr>
<tr><td>Fig 2I</td><td>B2</td><td>fwhm (nm)</td><td>rand 1150</td><td>51.99751</td><td>51.99751</td></tr>
<tr><td>Fig 2I</td><td>C2</td><td>ratio (%)</td><td>rand 1600</td><td>68.73111</td><td>68.73111</td></tr>
<tr><td>Fig 3C</td><td>B2</td><td>Delta SI</td><td>rand 5569</td><td>1.50642</td><td>1.50642</td></tr>
<tr><td>Fig 3C</td><td>B81</td><td>Delta SI</td><td>rand 5648</td><td>0.28922</td><td>0.28922</td></tr>
<tr><td>Fig 3C</td><td>B82</td><td>Delta SI</td><td>rand 5649</td><td>1.61811</td><td>1.61811</td></tr>
<tr><td>Fig 3C</td><td>B202</td><td>Delta SI</td><td>rand 5769</td><td>19.92313</td><td>19.92313</td></tr>
<tr><td>Fig 3C</td><td>B203</td><td>Delta SI</td><td>rand 6172</td><td>19.98253</td><td>19.98253</td></tr>
<tr><td>Fig 3C</td><td>B366</td><td>Delta SI</td><td>rand 6335</td><td>18.16113</td><td>18.16113</td></tr>
<tr><td>Fig 4A</td><td>A2</td><td>Anti-Pyrin</td><td>randn 30</td><td>94.2409</td><td>94.2409</td></tr>
<tr><td>Fig 4A</td><td>B2</td><td>Pyrin</td><td>randn 160</td><td>97.046</td><td>97.0460</td></tr>
<tr><td>Fig 4A</td><td>J11</td><td>Mixture</td><td>randn 129</td><td>96.9248</td><td>96.9248</td></tr>
<tr><td>Fig 4B</td><td>A2</td><td>Anti-Pyrin</td><td>randn 130</td><td>94.0443</td><td>94.0443</td></tr>
<tr><td>Fig 4B</td><td>C11</td><td>Pyrin</td><td>randn 159</td><td>97.0608</td><td>97.0608</td></tr>
<tr><td>Fig 4C</td><td>A4</td><td>Short-term (days) 0</td><td>randn 0</td><td>2.7538</td><td>2.7538</td></tr>
<tr><td>Fig 4C</td><td>S13</td><td>Long-term (months) 12</td><td>randn 189</td><td>0.6973</td><td>0.6973</td></tr>
<tr><td>Fig 5B</td><td>A7</td><td>Sample 1 Control</td><td>randn 10</td><td>65.6094</td><td>65.6094</td></tr>
<tr><td>Fig 5B</td><td>B7</td><td>Sample 1 Sensor</td><td>randn 20</td><td>356.4789</td><td>356.4789</td></tr>
<tr><td>Fig 5B</td><td>Z7</td><td>Sample 13 Sensor</td><td>randn 260</td><td>1441.9</td><td>1441.9</td></tr>
<tr><td>Fig 5B</td><td>BH16</td><td>Sample 30 Sensor</td><td>randn 609</td><td>1543.4</td><td>1543.4</td></tr>
</table>

## Figures 2–5 compared with the source data

`make_overlays.py` reads the panels from the article PDF and calibrates each value axis from two labelled ticks of the figure image. It then reads the bar tops, error-bar caps, box edges and dots off the image and compares them with the same statistics recomputed from the file. The tolerance is 2.5 px for bars and about 1.5 px for boxes. All numbers are in `figure_comparison.csv`.

| panel | element | agree / compared | tolerance |
|---|---|---|---|
| Fig. 2I | box top, median, box bottom vs file quartiles (3 boxes) | 9 / 9 | 0.07 nm, 0.04 nm, 0.13 % |
| Fig. 3C | file points (t ≤ 30 min) with a plotted dot at their position | 300 / 300 | 3 px (0.14) |
| Fig. 4A | bar height vs file mean | 10 / 10 | 0.039 |
| Fig. 4A | error-bar caps vs file mean ± 2 SD / vs file min and max | 0 / 9, 8 / 9 | 0.039 |
| Fig. 4B | bar height vs file mean | 3 / 3 | 0.039 |
| Fig. 4B | caps vs mean ± 2 SD / vs min and max | 0 / 2, 2 / 2 | 0.039 |
| Fig. 4C | bar height vs file mean | 17 / 18 | 0.021 |
| Fig. 4C | caps vs mean ± 2 SD / vs min and max | 1 / 18, 18 / 18 | 0.021 |
| Fig. 5B | sensor bar height vs file mean | 25 / 30 | 10.2 |
| Fig. 5B | cells with a round offset: dot at the published value | 41 / 41 | 1.5 px (6) |

- **Fig. 3C**: reversing the order of the values within each segment gives 114 of 300, so the dot test discriminates. The axis ends at 30 min; the file has 65 more points, to 36.5 min. The legend gives segments 0–6, 6–21 and 21–30 min; in the file the rise starts at 8.1 min and the plateau at 20.2 min.
- **Fig. 4A–C**: the caps sit at each bar's minimum and maximum file value, not at mean ± 2 SD as the legend states.
- **Fig. 5B**: the grey control bars are covered by their dots and were not read. At the plain generated value of the 41 offset cells there is a dot in 6 of 41 cases, which may be other dots of the same bar.

The article is licensed CC BY-NC-ND 4.0, so the overlay images `make_overlays.py` draws go to `sources/overlays/` and are not in this repository.

## Blocks by seed

Both streams come from MATLAB's `rng(0)` (Mersenne Twister seed 5489): `rand` for two sheets and `randn` for four. The table is printed by `python readme_table.py`.

| seed | generator | blocks | cells (reproduced) | draws used (0-based) | where |
|---|---|---|---|---|---|
| `rng(0)` (MT seed 5489) | MATLAB `rand` (= NumPy `RandomState(5489)`) | 6 | 515 (515) | 1000-1049, 1150-1199, 1600-1649, 5569-5769, 6172-6335 | Fig 2I: 3 blocks; Fig 3C: 3 blocks |
| `rng(0)` (MT seed 5489) | MATLAB `randn` (ziggurat) | 91 | 910 (853) | 0-609 | Fig 4A: 10 blocks; Fig 4B: 3 blocks; Fig 4C: 18 blocks; Fig 5B: 60 blocks |
| **total** | | **97** | **1425 (1368)** | | |

The `randn` stream was restarted for each figure, so the same draws appear in several sheets (draws 100–109 give Fig 4A `Transferrin`, Fig 4C `Long-term 1 month` and Fig 5B `Sample 5 Sensor`). Each block is column *k* of a `randn(10, n)` matrix. Unused: uniform draws 0–999, the gaps between Fig 2I blocks, 1650–5568 and 5770–6171; normal columns 0–2 and 4–5 (Fig 4A/4B matrix), 12 (Fig 4C) and 0 (Fig 5B).

## Supporting observations (`python checks.py`)

1. **The randn re-implementation** gives MATLAB's documented first draws for `rng(0)`.
2. **Shifted cells.** Of the 57 cells inside the blocks that the draw at their position does not give, 54 equal that draw plus a round offset at the cell's stored precision:
   - Fig 5B, 41 cells: offsets −400 to +300, 38 of them whole multiples of 100, plus −50, −33 and −60. Cell AF15 (1169.97) is the only cell in columns Z–BH stored with 6 significant digits.
   - Fig 4C, 12 cells: offsets −0.5 to +0.4, such as +0.3, −0.4, −0.25 and +0.17.
   - Fig 4A, 1 cell: J2, published 97.2192, generated 97.6192, offset −0.4.

   Three Fig 4C cells (A13, B5, M11) differ by −0.208, −0.172 and +0.155, which are not round numbers.
3. **Fig 2I summaries.** Mean and SD from the 50 rows: resonance 521.74 / 1.91 nm, FWHM 51.43 / 0.90 nm, coverage 66.32 / 3.32 %. The Results text reports the same, except an FWHM SD of 0.91.
4. **Welch's t-tests do not match the stated p-values.**
   - Fig 4A anti-pyrin vs pyrin: p = 8.6 × 10⁻¹⁸ from the file, against 3.74 × 10⁻¹¹ in the text.
   - IL-6, albumin, IgG and transferrin each differ from anti-pyrin at p ≤ 0.0045 (≤ 0.031 after ×7 Bonferroni), against "p (anti-pyrin vs. other proteins) > 0.13".
   - Pyrin vs mixture: p = 0.051 (text 0.21).
   - Fig 4B PBS vs artificial serum: p = 0.026 (text 0.19).
5. **Fig 3C constants.**
   - Least-squares fits give `published = −1.574409 + 3.999998 u` for the baseline and `17.494717 + 4.000000 u` for the plateau.
   - The rise starts exactly 2.00000 above the baseline at t = 8.1. With the fitted curve, every rise cell is within 4.99 × 10⁻⁶ (half the printed step is 5 × 10⁻⁶).
6. **Fig 5B means are the Fig 5D / Fig SI2A values.**
   - Sheet Fig SI2A's `Control (Y)` columns equal the 30 control-column means of the recipe.
   - Its `Healthy (Y)` and `FMF+ (Y)` columns equal the 30 sensor-column means.
   - Its `Healthy (X)` / `FMF+ (X)` columns are the control mean + 1, 2 or 3.
   - Sheet Fig 5D repeats the same healthy and FMF+ points.
7. **Fig 3D.** The 10 ng/mL point of Fig 3D (SI 97.0754, Error 0.1) has the same two numbers as the mean and SD of the Fig 4A `Pyrin` column (97.0754 + 0.10 z).
8. **Stream layout.** As under "Blocks by seed".
9. **Sample counts.** Fig 5B has 30 samples (12 healthy, 18 FMF+), as the legend says. The Methods describe "20 FMF patients and 13 control individuals".
10. **Nothing else in the workbook matches.** `window_search.py` tested every run of at least 8 numbers in all 20 sheets (135 runs, 3,715 cells) against every 8-draw window of the first 20,000 `rand` and `randn` draws, with free a, b. Hits occur only in the six sheets above (`screen/window_search.txt`).
11. **Fig 5C is not the Fig 5B ratio.** Fig 5C's healthy value for sample 1 is 4.56164; the Fig 5B sensor mean / control mean is 4.48113. None of the 13 healthy values equals a Fig 5B ratio to 3 decimals.

## Not explained

- **Three Fig 4C cells** (A13, B5, M11) differ from the draw at their position by amounts that are not round (−0.208, −0.172, +0.155). They may have been edited to other values; we could not reproduce them.
- **Why 54 cells carry round offsets.** The shifted cells are the ones the published figures plot (Fig. 5B), so the offsets were present when the figure was drawn. The repository cannot say how they arose.
- **The Fig 3C rise curve.** The authors' exact formula is unknown.
- **Unused draws** (under "Blocks by seed"). We could not find them in the workbook.
- **Other sheets.** Fig 2J, 3D, 5C, 5E, 5F, SI2B and SI3 hold summaries or derived values that the window search does not match. Fig 5C (`checks.py` item 11) lists 13 healthy values against 12 healthy samples in Fig 5B.

## Open checks

- Whether the Fig. 5B control bars stand at the file means. Their dots cover the bar tops in the raster image.
- Whether the Fig. 5B error bars, like Fig. 4's, run from minimum to maximum. They were not read.
- Whether the Supplementary Information (not consulted here) describes these experiments differently.
- Whether an earlier version of this work (thesis or preprint) exists. The article cites a 2016 thesis on MEFV variations (ref. 65) but no earlier version of these experiments; we did not search further.

## Technical notes

- MATLAB's `rng(0)` and `rng('default')` both seed the Mersenne Twister with 5489. `rand` takes one 53-bit double from two 32-bit words, identical to NumPy's `RandomState(5489).random_sample()`. `randn` uses a 256-layer Marsaglia–Tsang ziggurat on pairs of words, plus extra words in the wedge and tail branches. `replay.py` re-implements it (`matlab_randn`); its first draws equal MATLAB's documented values.
- In Octave, `replay.m` loads the Mersenne Twister state from `mt19937_seed5489_state.txt` for `rand`, and `zig_randn_from_state.m` rebuilds MATLAB's `randn` from the same state. Octave's own `randn` is a different algorithm.
- Stream positions are 0-based in `replay.py` and `compare.csv`, and 1-based in `replay.m` and in the Finding program.
- The generic note under "Generator details" that normal draws use NumPy's polar method applies to NumPy streams. The normal stream here is MATLAB's ziggurat, as described above.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-12).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Source Data.xlsx | `np.random.seed(5489)`, then `518.5 + 6.65 * np.random.random_sample(1050)` | `rng('default')`, then `518.5 + 6.65 * rand(1050, 1)` | 1000–1049 | 50 of 50 |
| F1B2 | Source Data.xlsx | `np.random.seed(5489)`, then `49.5 + 3.5 * np.random.random_sample(1200)` | `rng('default')`, then `49.5 + 3.5 * rand(1200, 1)` | 1150–1199 | 50 of 50 |
| F1B3 | Source Data.xlsx | `np.random.seed(5489)`, then `61 + 11.5 * np.random.random_sample(1650)` | `rng('default')`, then `61 + 11.5 * rand(1650, 1)` | 1600–1649 | 50 of 50 |
| F2B1 | Source Data.xlsx | `np.random.seed(5489)`, then `17.4947165 + 4.0000006 * np.random.random_sample(6336)` | `rng('default')`, then `17.4947165 + 4.0000006 * rand(6336, 1)` | 6172–6335 | 164 of 164 |
| F2B2 | Source Data.xlsx | `np.random.seed(5489)`, then `-1.5744104 + 3.9999999 * np.random.random_sample(5649)` | `rng('default')`, then `-1.5744104 + 3.9999999 * rand(5649, 1)` | 5569–5648 | 80 of 80 |
| F3B1 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.1254 + 0.13 * draw` | — | 30–39 | 10 of 10 |
| F3B2 | Source Data.xlsx | `matlab:normal`, seed 0, value = `97.0754 + 0.1 * draw` | — | 160–169 | 10 of 10 |
| F3B3 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.2 + 0.1 * draw` | — | 170–179 | 10 of 10 |
| F3B4 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.2 + 0.13 * draw` | — | 60–69 | 10 of 10 |
| F3B5 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.32 + 0.11 * draw` | — | 70–79 | 10 of 10 |
| F3B6 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.39 + 0.11 * draw` | — | 80–89 | 10 of 10 |
| F3B7 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.35 + 0.12 * draw` | — | 90–99 | 10 of 10 |
| F3B8 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.35 + 0.14 * draw` | — | 100–109 | 10 of 10 |
| F3B9 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.2032 + 0.11 * draw` | — | 110–119 | 10 of 10 |
| F3B10 | Source Data.xlsx | `matlab:normal`, seed 0, value = `97.2121 + 0.14 * draw` | — | 121–128 | 8 of 8 |
| F4B1 | Source Data.xlsx | `matlab:normal`, seed 0, value = `94.0832 + 0.11 * draw` | — | 130–139 | 10 of 10 |
| F4B2 | Source Data.xlsx | `matlab:normal`, seed 0, value = `97.1433 + 0.14 * draw` | — | 150–159 | 10 of 10 |
| F4B3 | Source Data.xlsx | `matlab:normal`, seed 0, value = `97.1221 + 0.14 * draw` | — | 140–148 | 9 of 9 |
| F5B1 | Source Data.xlsx | `matlab:normal`, seed 0, value = `2.78 + 0.09 * draw` | — | 20–29 | 10 of 10 |
| F5B2 | Source Data.xlsx | `matlab:normal`, seed 0, value = `2.95 + 0.11 * draw` | — | 100–109 | 10 of 10 |
| F5B3 | Source Data.xlsx | `matlab:normal`, seed 0, value = `2.92 + 0.11 * draw` | — | 130–139 | 10 of 10 |
| F5B4 | Source Data.xlsx | `matlab:normal`, seed 0, value = `2.9 + 0.09 * draw` | — | 140–149 | 10 of 10 |
| F5B5 | Source Data.xlsx | `matlab:normal`, seed 0, value = `2.9 + 0.1 * draw` | — | 80–89 | 10 of 10 |
| F5B6 | Source Data.xlsx | `matlab:normal`, seed 0, value = `2.88 + 0.12 * draw` | — | 150–159 | 10 of 10 |
| F5B7 | Source Data.xlsx | `matlab:normal`, seed 0, value = `2.1 + 0.08 * draw` | — | 160–169 | 10 of 10 |
| F6B1 | Source Data.xlsx | `matlab:normal`, seed 0, value = `73 + 5.475 * draw` | — | 10–19 | 10 of 10 |
| F6B2 | Source Data.xlsx | `matlab:normal`, seed 0, value = `333 + 34.965 * draw` | — | 20–29 | 10 of 10 |
| F6B3 | Source Data.xlsx | `matlab:normal`, seed 0, value = `88 + 7.48 * draw` | — | 30–39 | 10 of 10 |
| F6B4 | Source Data.xlsx | `matlab:normal`, seed 0, value = `178 + 16.91 * draw` | — | 40–49 | 10 of 10 |
| F6B5 | Source Data.xlsx | `matlab:normal`, seed 0, value = `100 + 7 * draw` | — | 50–59 | 10 of 10 |
| F6B6 | Source Data.xlsx | `matlab:normal`, seed 0, value = `152 + 16.72 * draw` | — | 60–69 | 10 of 10 |
| F6B7 | Source Data.xlsx | `matlab:normal`, seed 0, value = `60 + 6 * draw` | — | 70–79 | 10 of 10 |
| F6B8 | Source Data.xlsx | `matlab:normal`, seed 0, value = `180 + 18 * draw` | — | 80–89 | 10 of 10 |
| F6B9 | Source Data.xlsx | `matlab:normal`, seed 0, value = `59 + 5.31 * draw` | — | 90–99 | 10 of 10 |
| F6B10 | Source Data.xlsx | `matlab:normal`, seed 0, value = `92 + 9.66 * draw` | — | 100–109 | 10 of 10 |
| F6B11 | Source Data.xlsx | `matlab:normal`, seed 0, value = `107 + 10.165 * draw` | — | 110–119 | 10 of 10 |
| F6B12 | Source Data.xlsx | `matlab:normal`, seed 0, value = `47 + 3.525 * draw` | — | 130–139 | 10 of 10 |
| F6B13 | Source Data.xlsx | `matlab:normal`, seed 0, value = `224 + 21.28 * draw` | — | 140–149 | 10 of 10 |
| F6B14 | Source Data.xlsx | `matlab:normal`, seed 0, value = `72 + 7.2 * draw` | — | 150–159 | 10 of 10 |
| F6B15 | Source Data.xlsx | `matlab:normal`, seed 0, value = `168 + 18.48 * draw` | — | 160–169 | 10 of 10 |
| F6B16 | Source Data.xlsx | `matlab:normal`, seed 0, value = `109 + 9.81 * draw` | — | 170–179 | 10 of 10 |
| F6B17 | Source Data.xlsx | `matlab:normal`, seed 0, value = `335 + 35.175 * draw` | — | 180–189 | 10 of 10 |
| F6B18 | Source Data.xlsx | `matlab:normal`, seed 0, value = `50 + 4.5 * draw` | — | 190–199 | 10 of 10 |
| F6B19 | Source Data.xlsx | `matlab:normal`, seed 0, value = `229 + 24.045 * draw` | — | 200–209 | 10 of 10 |
| F6B20 | Source Data.xlsx | `matlab:normal`, seed 0, value = `85 + 6.375 * draw` | — | 210–219 | 10 of 10 |
| F6B21 | Source Data.xlsx | `matlab:normal`, seed 0, value = `318 + 34.98 * draw` | — | 220–229 | 10 of 10 |
| F6B22 | Source Data.xlsx | `matlab:normal`, seed 0, value = `78 + 7.8 * draw` | — | 230–239 | 10 of 10 |
| F6B23 | Source Data.xlsx | `matlab:normal`, seed 0, value = `132 + 13.86 * draw` | — | 240–249 | 10 of 10 |
| F6B24 | Source Data.xlsx | `matlab:normal`, seed 0, value = `85 + 7.225 * draw` | — | 250–259 | 10 of 10 |
| F6B25 | Source Data.xlsx | `matlab:normal`, seed 0, value = `101 + 10.1 * draw` | — | 270–279 | 10 of 10 |
| F6B26 | Source Data.xlsx | `matlab:normal`, seed 0, value = `84 + 6.3 * draw` | — | 290–299 | 10 of 10 |
| F6B27 | Source Data.xlsx | `matlab:normal`, seed 0, value = `80 + 7.2 * draw` | — | 310–319 | 10 of 10 |
| F6B28 | Source Data.xlsx | `matlab:normal`, seed 0, value = `85 + 8.925 * draw` | — | 330–339 | 10 of 10 |
| F6B29 | Source Data.xlsx | `matlab:normal`, seed 0, value = `78 + 6.24 * draw` | — | 350–359 | 10 of 10 |
| F6B30 | Source Data.xlsx | `matlab:normal`, seed 0, value = `55 + 4.4 * draw` | — | 370–379 | 10 of 10 |
| F6B31 | Source Data.xlsx | `matlab:normal`, seed 0, value = `84 + 7.14 * draw` | — | 390–399 | 10 of 10 |
| F6B32 | Source Data.xlsx | `matlab:normal`, seed 0, value = `82 + 7.38 * draw` | — | 410–419 | 10 of 10 |
| F6B33 | Source Data.xlsx | `matlab:normal`, seed 0, value = `100 + 10.5 * draw` | — | 430–439 | 10 of 10 |
| F6B34 | Source Data.xlsx | `matlab:normal`, seed 0, value = `67 + 7.035 * draw` | — | 450–459 | 10 of 10 |
| F6B35 | Source Data.xlsx | `matlab:normal`, seed 0, value = `70 + 6.3 * draw` | — | 470–479 | 10 of 10 |
| F6B36 | Source Data.xlsx | `matlab:normal`, seed 0, value = `1469 + 168.93 * draw` | — | 480–489 | 10 of 10 |
| F6B37 | Source Data.xlsx | `matlab:normal`, seed 0, value = `88 + 8.36 * draw` | — | 490–499 | 10 of 10 |
| F6B38 | Source Data.xlsx | `matlab:normal`, seed 0, value = `70 + 5.6 * draw` | — | 510–519 | 10 of 10 |
| F6B39 | Source Data.xlsx | `matlab:normal`, seed 0, value = `100 + 8.5 * draw` | — | 530–539 | 10 of 10 |
| F6B40 | Source Data.xlsx | `matlab:normal`, seed 0, value = `77 + 6.93 * draw` | — | 550–559 | 10 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `source_data_fig2I.csv`, `_fig3C`, `_fig3D`, `_fig4A`, `_fig4B`, `_fig4C`, `_fig5B`, `_fig5C`, `_fig5D`, `_figSI2A` | transcriptions of the Source Data sheets (sheet row and column letter kept) |
| `transcribe.py` | writes the CSVs from `sources/Source Data.xlsx` |
| `replay.py` | regenerates every block with NumPy and writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | sheet, cell, column, stream, draw, published, generated, diff for all 1,425 cells in the blocks |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same replay in MATLAB / GNU Octave |
| `checks.py` | the supporting observations above |
| `window_search.py`, `screen/window_search.txt` | window search of every sheet against MATLAB's `rand` and `randn` |
| `make_overlays.py`, `figure_comparison.csv` | figure comparison (images to `sources/overlays/`, not committed) |
| `readme_table.py` | prints the README's value table and "Blocks by seed" table |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

See "How to reproduce". Also: `python checks.py`, `python make_overlays.py` (needs the article PDF in `sources/`), and `cd rngdetect_replay_kit && python replay.py`.

**Funding stated** (Acknowledgements). "A.E.C. acknowledges the support of The Scientific and Technological Research Council of Türkiye (TÜBİTAK) through the 1005 – National New Ideas and New Products Research Funding Program (Project No. 119E649). This study was also supported in part by the EU Horizon 2020 ERA Chairs Project RareBoost (Project No. 952346)."
