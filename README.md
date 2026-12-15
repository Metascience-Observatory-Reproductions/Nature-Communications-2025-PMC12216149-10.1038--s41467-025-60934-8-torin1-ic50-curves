# Reproducing data in "Generation of mature epicardium derived from human-induced pluripotent stem cells via inhibition of mTOR signaling" with a random number generator

**Summary**

- The source-data workbook gives two Torin1 dose-response tables: Supplementary Fig. 2a (MEC1 cells) and Supplementary Fig. 3f (hiPSC-epicardium). All 24 `Std_dev` values in them are equal to NumPy's normal draws after `np.random.seed(1)`: `normal(3, 0.5, 12)` for MEC1, then the next 12 draws as `normal(5, 1, 12)` for hiPSC-epi.
- The other two columns of the same tables are formulas. `log_uM` is `np.linspace(-4, 2, 12)`, and `Relative_growth_mean` is an exact logistic curve (IC50 60 nM with Hill slope 1.2, and IC50 2.3 µM with slope 1.0). All 72 cells reproduce to the 15 digits the workbook stores.
- The paper presents these tables as MTT/crystal-violet cytotoxicity assays ("Cells were seeded individually into 96-well plates at a density of 5000 cells per well", Methods). It does not say that any values were simulated or modelled.
- The published panels do not plot these values. Of the 24 source-data points, 1 has a plotted dot within ±0.05 log µM and ±3 %. The panels show 11 doses about 0.30 log units apart (log_uM −1.72 to 1.30), and MEC1 levels off at 6.5–8.9 %. The file has doses 0.545 log units apart (−4 to 2), and MEC1 falls to 0.01 %.

## Paper

Yu Tian, Antonio Lucena-Cacace, Kanae Tani, Amanda Putri Elvandari, Rodolfo S. Allendes Osorio, Megumi Narita, Yasuko Matsumura, Ian Costa Paixao, Yutaro Miyoshi, Azusa Inagaki, Julia Junghof and Yoshinori Yoshida, "Generation of mature epicardium derived from human-induced pluripotent stem cells via inhibition of mTOR signaling", *Nature Communications* 16, article 5902 (2025). DOI: [10.1038/s41467-025-60934-8](https://doi.org/10.1038/s41467-025-60934-8). Europe PMC: [PMC12216149](https://europepmc.org/article/PMC/PMC12216149).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-025-60934-8 and download the "Source data" file under Supplementary information (`41467_2025_60934_MOESM4_ESM.zip`). The same file is in the PMC Open Access copy, PMC12216149. Unzip it and open `SourceData.xlsx`. The values are in two places:
   - sheet `Supplementary Figure 2`, block "SFig 2a / IC50", columns `log_uM`, `Relative_growth_mean`, `Std_dev`, `Cell_type` (cells B4:E15, MEC1);
   - sheet `Supplementary Figure 3`, block "SFig 3f / IC50", the same four columns (cells M4:P15, hiPSC-epi).

   `ic50_source_data.csv` in this repository transcribes those 24 rows, with the sheet row of each, so you can check it against the workbook.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2025-PMC12216149-10.1038--s41467-025-60934-8-torin1-ic50-curves.git
   cd Nature-Communications-2025-PMC12216149-10.1038--s41467-025-60934-8-torin1-ic50-curves
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`, `np.random.normal`). Its stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Supplementary Figs. 2a and 3f, SourceData.xlsx (24 rows, 2 cell types)
   log_uM:               24 of 24 equal np.linspace(-4, 2, 12)
   Relative_growth_mean: 24 of 24 equal the logistic formula
   Std_dev:              24 of 24 equal np.random.seed(1) normal draws 0-23
   (each compared at the 15 significant digits the workbook stores; compare.csv has every cell)

   72 of 72 cells reproduced (24 of 24 Std_dev values by the generator).
   ```
   Success means the last line reads `72 of 72 cells reproduced` and the exit status is 0. It also writes `compare.csv`, with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a Python session that has NumPy:
   ```python
   import numpy as np
   np.random.seed(1)
   mec1 = np.random.normal(3, 0.5, 12)    # Std_dev, Supplementary Fig. 2a (MEC1)
   hipsc = np.random.normal(5, 1, 12)     # Std_dev, Supplementary Fig. 3f (hiPSC-epi)
   for v in mec1[:3]: print(f'{v:.15g}')
   for v in hipsc[:2]: print(f'{v:.15g}')
   ```
   It prints `3.81217268183162`, `2.69412179317496`, `2.73591412386827`, `4.67758279598649` and `4.61594564533158`. These are the values of `Supplementary Figure 2` cells D4, D5 and D6 and of `Supplementary Figure 3` cells O4 and O5.

## Dataset

`SourceData.xlsx` gives each IC50 panel as a 12-row table: `log_uM`, `Relative_growth_mean`, `Std_dev` and `Cell_type`. Below the hiPSC-epi table, the `Supplementary Figure 3` sheet says: "(The IC50 of Torin1 on MEC1 is the same as in Supplementary Figure 2a.)"

- Results: "We defined the IC 50 of Torin1 using monolayers of an established mouse epicardial cell line (MEC1). The IC 50 elucidated that Torin1 can inhibit 50% of cellular growth at a concentration of 60 nM in a span of 96 h (Supplementary Fig. 2a )." On hiPSC-epicardium: "we assessed the cytotoxic effects of Torin1 at various dosage levels over a 96-h period in vitro using an MTT assay (Supplementary Fig. 3f )."
- Methods, "Cytotoxic assay": "Cells were seeded individually into 96-well plates at a density of 5000 cells per well. To assess treatment efficacy, diminishing concentrations of Torin1 were applied to rapidly dividing cells in a consistent 1:3 ratio. A day after seeding, cells were treated with the designated Torin1 dilutions. After 96 h, cell viability was gauged using crystal violet." And: "Based on these results, IC50 values were calculated using the GraphPad Prism 7 software."
- Supplementary Information, caption of Supplementary Fig. 2a: "MTT assay showing cellular viability and IC50 in MEC1 after 96 hours of treatment with Torin1 in decreasing concentrations at fixed dilutions (1:3)". Caption of 3f: "MTT assay showing cellular viability and IC50 in hiPSC-epicardium after 96 hours of treatment with Torin1 in decreasing concentrations at fixed 1:3 dilutions."
- Data availability: "All data supporting this study are available within this publication as source data."
- No sentence of the article calls these values simulated, synthetic, random or illustrative.

## Finding

The complete program, in the order of the draws:

```python
import numpy as np

np.random.seed(1)                         # one seed for both panels
log_uM = np.linspace(-4, 2, 12)           # column log_uM: 12 doses from -4 to 2 (both sheets)

# Supplementary Fig. 2a, MEC1 (sheet 'Supplementary Figure 2', cells B4:D15)
ic50_uM = 0.06                            # 60 nM
hill = 1.2
mec1_growth = 100 / (1 + 10 ** ((log_uM - np.log10(ic50_uM)) * hill))   # Relative_growth_mean
mec1_sd = np.random.normal(3, 0.5, 12)                                  # Std_dev, draws 0-11

# Supplementary Fig. 3f, hiPSC-epi (sheet 'Supplementary Figure 3', cells M4:O15)
ic50_uM = 2.3                             # 2.3 uM
hill = 1.0
hipsc_growth = 100 / (1 + 10 ** ((log_uM - np.log10(ic50_uM)) * hill))  # Relative_growth_mean
hipsc_sd = np.random.normal(5, 1, 12)                                   # Std_dev, draws 12-23

# the rows as they appear in the workbook
for i in range(12):
    print(float(log_uM[i]), float(mec1_growth[i]), float(mec1_sd[i]), 'MEC1')
for i in range(12):
    print(float(log_uM[i]), float(hipsc_growth[i]), float(hipsc_sd[i]), 'hiPSC-epi')
```

- **Std_dev:** normal draws with mean 3 and SD 0.5 for MEC1 and mean 5 and SD 1 for hiPSC-epi. They are draws 0–11 and 12–23 of one stream, consistent with one program seeded once that drew MEC1 first.
- **Relative_growth_mean** is a noise-free logistic curve from 100 % to 0 %, with the IC50s the paper reports (60 nM; 2.3 µM printed on Supplementary Fig. 3f).
- **log_uM:** 12 equally spaced log doses, 6/11 = 0.545 log units apart (a 3.51-fold step).
- **Storage:** every cell holds Python's printed value cut, not rounded, to 15 significant digits, as Excel does with a longer number pasted into a cell (observation 3).
- The paper does not say that these values were simulated or computed from a model.

"How to reproduce" above shows how to run it and check it.

## Published vs generated values

All 24 rows, from `compare.csv`. The generated value is the full double; the workbook holds it cut to 15 significant digits.

<table>
<tr><th rowspan="2">panel</th><th rowspan="2">sheet row</th><th rowspan="2">Cell_type</th><th colspan="2">log_uM</th><th colspan="2">Relative_growth_mean</th><th colspan="2">Std_dev</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>SFig 2a</td><td>4</td><td>MEC1</td><td>-4.0</td><td>-4.0</td><td>99.9536534754698</td><td>99.95365347546985</td><td>3.81217268183162</td><td>3.812172681831621</td></tr>
<tr><td>SFig 2a</td><td>5</td><td>MEC1</td><td>-3.45454545454545</td><td>-3.4545454545454546</td><td>99.7911396811497</td><td>99.79113968114972</td><td>2.69412179317496</td><td>2.694121793174962</td></tr>
<tr><td>SFig 2a</td><td>6</td><td>MEC1</td><td>-2.9090909090909</td><td>-2.909090909090909</td><td>99.0641079849052</td><td>99.06410798490522</td><td>2.73591412386827</td><td>2.7359141238682723</td></tr>
<tr><td>SFig 2a</td><td>7</td><td>MEC1</td><td>-2.36363636363636</td><td>-2.3636363636363638</td><td>95.9100411318804</td><td>95.91004113188042</td><td>2.46351568892191</td><td>2.4635156889219147</td></tr>
<tr><td>SFig 2a</td><td>8</td><td>MEC1</td><td>-1.81818181818181</td><td>-1.8181818181818183</td><td>83.8583903804645</td><td>83.85839038046451</td><td>3.43270381466233</td><td>3.4327038146623394</td></tr>
<tr><td>SFig 2a</td><td>9</td><td>MEC1</td><td>-1.27272727272727</td><td>-1.272727272727273</td><td>53.508786955993</td><td>53.50878695599303</td><td>1.84923065155985</td><td>1.8492306515598587</td></tr>
<tr><td>SFig 2a</td><td>10</td><td>MEC1</td><td>-0.727272727272727</td><td>-0.7272727272727275</td><td>20.3175542827737</td><td>20.31755428277375</td><td>3.87240588210824</td><td>3.87240588210824</td></tr>
<tr><td>SFig 2a</td><td>11</td><td>MEC1</td><td>-0.181818181818182</td><td>-0.1818181818181821</td><td>5.34685454041967</td><td>5.346854540419672</td><td>2.61939654955244</td><td>2.6193965495524485</td></tr>
<tr><td>SFig 2a</td><td>12</td><td>MEC1</td><td>0.363636363636363</td><td>0.3636363636363633</td><td>1.23599455866485</td><td>1.2359945586648573</td><td>3.15951954802854</td><td>3.159519548028549</td></tr>
<tr><td>SFig 2a</td><td>13</td><td>MEC1</td><td>0.909090909090908</td><td>0.9090909090909083</td><td>0.276483992275914</td><td>0.2764839922759149</td><td>2.87531481226129</td><td>2.875314812261295</td></tr>
<tr><td>SFig 2a</td><td>14</td><td>MEC1</td><td>1.45454545454545</td><td>1.4545454545454541</td><td>0.0613847204948897</td><td>0.06138472049488977</td><td>3.73105396852248</td><td>3.7310539685224873</td></tr>
<tr><td>SFig 2a</td><td>15</td><td>MEC1</td><td>2.0</td><td>2.0</td><td>0.0136057475160427</td><td>0.013605747516042706</td><td>1.96992964525117</td><td>1.969929645251173</td></tr>
<tr><td>SFig 3f</td><td>4</td><td>hiPSC-epi</td><td>-4.0</td><td>-4.0</td><td>99.9956523629407</td><td>99.99565236294075</td><td>4.67758279598649</td><td>4.677582795986493</td></tr>
<tr><td>SFig 3f</td><td>5</td><td>hiPSC-epi</td><td>-3.45454545454545</td><td>-3.4545454545454546</td><td>99.984736279149</td><td>99.98473627914908</td><td>4.61594564533158</td><td>4.615945645331585</td></tr>
<tr><td>SFig 3f</td><td>6</td><td>hiPSC-epi</td><td>-2.9090909090909</td><td>-2.909090909090909</td><td>99.9464266842362</td><td>99.94642668423629</td><td>6.13376944233543</td><td>6.133769442335438</td></tr>
<tr><td>SFig 3f</td><td>7</td><td>hiPSC-epi</td><td>-2.36363636363636</td><td>-2.3636363636363638</td><td>99.8121465411612</td><td>99.81214654116124</td><td>3.90010873268596</td><td>3.900108732685969</td></tr>
<tr><td>SFig 3f</td><td>8</td><td>hiPSC-epi</td><td>-1.81818181818181</td><td>-1.8181818181818183</td><td>99.3435074003599</td><td>99.3435074003599</td><td>4.82757179244956</td><td>4.8275717924495645</td></tr>
<tr><td>SFig 3f</td><td>9</td><td>hiPSC-epi</td><td>-1.27272727272727</td><td>-1.272727272727273</td><td>97.732313213944</td><td>97.73231321394405</td><td>4.12214158207862</td><td>4.122141582078628</td></tr>
<tr><td>SFig 3f</td><td>10</td><td>hiPSC-epi</td><td>-0.727272727272727</td><td>-0.7272727272727275</td><td>92.4667074980688</td><td>92.46670749806886</td><td>5.04221374671559</td><td>5.042213746715593</td></tr>
<tr><td>SFig 3f</td><td>11</td><td>hiPSC-epi</td><td>-0.181818181818182</td><td>-0.1818181818181821</td><td>77.7569953515859</td><td>77.75699535158591</td><td>5.58281521371582</td><td>5.582815213715822</td></tr>
<tr><td>SFig 3f</td><td>12</td><td>hiPSC-epi</td><td>0.363636363636363</td><td>0.3636363636363633</td><td>49.8901364956936</td><td>49.89013649569365</td><td>3.89938082278707</td><td>3.8993808227870788</td></tr>
<tr><td>SFig 3f</td><td>13</td><td>hiPSC-epi</td><td>0.909090909090908</td><td>0.9090909090909083</td><td>22.0913638515101</td><td>22.09136385151016</td><td>6.14472370983961</td><td>6.144723709839614</td></tr>
<tr><td>SFig 3f</td><td>14</td><td>hiPSC-epi</td><td>1.45454545454545</td><td>1.4545454545454541</td><td>7.47229758946512</td><td>7.47229758946512</td><td>5.90159072059279</td><td>5.901590720592796</td></tr>
<tr><td>SFig 3f</td><td>15</td><td>hiPSC-epi</td><td>2.0</td><td>2.0</td><td>2.24828934506353</td><td>2.2482893450635384</td><td>5.50249433890186</td><td>5.502494338901868</td></tr>
</table>

## Supplementary Figs. 2a and 3f compared with the source data

`make_overlays.py` reads the two panels in the Supplementary Information PDF, which are raster images. It calibrates each axis on two labelled ticks (±1 pixel, about ±0.03 log µM and ±0.5 %), finds the plotted dots by colour, and pairs every source-data point with the dots of its own series (`figure_comparison.csv`, `figure_points.csv`).

| panel | series | plotted dots (log µM; growth) | source-data points (log µM; growth) | file points with a dot within ±0.05 log µM, ±3 % |
|---|---|---|---|---|
| Suppl. Fig. 2a | MEC1 | 12 (−5.00 to 1.23; 7.6 to 100.0 %) | 12 (−4.00 to 2.00; 0.0 to 100.0 %) | 0 of 12 |
| Suppl. Fig. 3f | MEC1 | 12 (−4.99 to 1.29; 6.5 to 99.9 %) | 12 (−4.00 to 2.00; 0.0 to 100.0 %) | 0 of 12 |
| Suppl. Fig. 3f | hiPSC-epi | 11 (−1.72 to 1.30; 11.6 to 107.0 %) | 12 (−4.00 to 2.00; 2.2 to 100.0 %) | 1 of 12 |

- **Doses differ.** The panels plot 11 doses 0.298–0.304 log units apart (−1.72 to about 1.3), plus a MEC1 dot at the y axis; the file has 12 doses 0.545 apart (−4 to 2). Neither is the stated 1:3 step, 0.477 (observation 2).
- **Levels differ.** Published MEC1 levels off at 6.5–8.9 % above log µM 0.5, where the file has 0.276, 0.061 and 0.014 %. Published hiPSC-epi sits at 99–107 % below log µM −0.5; the file never exceeds 100 %.
- **One point agrees:** hiPSC-epi at log µM 0.364 (file 49.9 %; dot at 0.402, 50.3 %), where the file's curve crosses 50 %.
- **The IC50s agree:** the file's curves use exactly the IC50s printed on the panels (60 nM, 2.3 µM). Supplementary Fig. 2a also prints "IC50 72h = 10^-1.227 = 0.060 µM = 60 nM"; log10(0.06) = −1.2218.

The article's licence (CC BY-NC-ND 4.0) does not allow sharing adapted material, so the overlays on the published panels stay in the local `sources/` folder. The images below replot the source-data values with the dot positions measured from the panels; they contain no part of the published images.

![Supplementary Fig. 2a: source data and the measured published dots](overlays/figure_S2a_replot.png)

![Supplementary Fig. 3f: source data and the measured published dots](overlays/figure_S3f_replot.png)

## Supporting observations (`python checks.py`)

1. **Exact logistic.** Fitting `log10(100/y − 1)` against log_uM gives Hill slope 1.200000 and IC50 60.0000 nM (MEC1), and slope 1.000000 and IC50 2300.0000 nM (hiPSC-epi). The largest residuals are 2.4e-13 and 2.6e-12 log units.
2. **Dose spacing.** Every step of log_uM is 0.545455, a 3.511-fold dilution. A 1:3 series has a step of 0.4771. The published dots are 0.298–0.304 apart (log10 2 = 0.301).
3. **15-digit cut.** In the 48 `log_uM` and `Relative_growth_mean` cells, Python's printed value cut to 15 digits equals the workbook value in 48 of 48 cells. Rounding to 15 digits matches 32 of 48. The two rules differ in 16 cells.
4. **Std_dev.** MEC1: mean 2.935, SD 0.682, Pearson r with the mean growth +0.001, mean − Std_dev below 0 in 4 of 12 rows. hiPSC-epi: mean 5.029, SD 0.824, r −0.470, 1 of 12 rows below 0.
5. **Figure comparison:** the table above.
6. **qPCR panels in the same workbook.** In Supplementary Fig. 2d (Cdh1, Cdh2), the 12 fold changes are listed to 2–3 digits (0.85, 1.05, 1.25, …). In 3c (WT1, TBX18, ALDH1A2) the 9 fold changes have up to 10 decimal places. In both panels, 2^−ΔΔCt from the listed Ct values equals each fold change to within 3.0e-13. The target Ct columns that set the fold change hold 13–15 significant digits; the other Ct columns hold 6.
7. **p-values in those panels.** Five of the seven printed p-values equal Student's t-test on the listed fold changes against 1, 1, 1 (0.6873, 0.5946, 0.0099, 0.0062, 0.0074). Cdh1 TGFb's printed 0.0012 equals Welch's test (0.001151). Cdh2 TGFb's printed 0.0478 matches neither test (Student 0.01559, Welch 0.05612).

## Not explained

- **Which values the panels plot.** The published dots are not the file's points (table above), and the file holds no other dose-response values for these panels. The raw absorbance readings are not in the source data.
- **The error bars.** The published error-bar lengths were not measured or compared with `Std_dev`.
- **The qPCR Ct columns** (observation 6): the target Ct values are exactly those that give the listed fold changes. No generator is involved.
- **Cdh2 TGFb p-value 0.0478** (observation 7) is not reproduced by either t-test.
- The screen tested 187 numeric sequences of the workbook and matched only these two columns; no use of draws past 23 was found.

## Open checks

- Whether the authors have the plate readings behind Supplementary Figs. 2a and 3f, and the Prism files they plotted from.
- Whether another source-data version (for example the one submitted for peer review) differs.
- No earlier version of the paper was found: a Europe PMC search for the title and for preprints by A. Lucena-Cacace returned only this article.

## Technical notes

- Legacy `np.random.normal(loc, scale, n)` returns `loc + scale·z`, z from the polar method on MT19937, made in pairs; the 12/12 split falls on a pair boundary (kit label `numpy_legacy:normal:even`).

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-12).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | SourceData.xlsx, sheet Supplementary Figure 2, D4:D15 | `np.random.seed(1)`, then `np.random.normal(3, 0.5, 12)` | — | 0–11 | 12 of 12 |
| F2B1 | SourceData.xlsx, sheet Supplementary Figure 3, O4:O15 | `np.random.seed(1)`, then `np.random.normal(5, 1, 24)` | — | 12–23 | 12 of 12 |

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
| `README.md` | this write-up |
| `ic50_source_data.csv` | `SourceData.xlsx`, Supplementary Figs. 2a and 3f IC50 tables, transcribed (24 rows) |
| `other_source_data.csv` | `SourceData.xlsx`, Supplementary Figs. 2d and 3c (qPCR), every non-empty cell |
| `replay.py` | regenerates the three columns and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and difference for every cell |
| `checks.py` | the supporting observations |
| `make_overlays.py` | reads the published panels, writes `figure_points.csv`, `figure_comparison.csv` and `overlays/` |
| `figure_points.csv` | dots measured on the published Supplementary Figs. 2a and 3f |
| `figure_comparison.csv` | per-panel counts |
| `overlays/` | the two replots |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # needs sources/41467_2025_60934_MOESM1_ESM.pdf (Supplementary Information, PMC12216149)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by a grant from the Leducq Foundation (18CVD05), JSPS KAKENHI Grants (22K16137 (A.L-C.), 24K11267 (A.L-C.), and 21H02912 (Y.Y.)), the Research Center Network for Realization of Regenerative Medicine, Japan Agency of Medical Research and Development (AMED) (JP19bm0104001 and JP20bm0804022) (Y.Y.), the Acceleration Program of R&D and implementation for Regenerative Medicine and Cell and Gene Therapy, AMED (JP23bm1423011, JP23bm1323001, and JP24bm1123054) (Y.Y.), the Research on Regulatory Science of Pharmaceuticals and Medical Devices, AMED (JP22mk0101241, JP 24mk0121280) (Y.Y.), Program for Creating Deep Tech Startups with Global Reach, Japan Science and Technology Agency (JPMJSF2323) (Y.Y.), and the iPS Cell Research Fund (A.L-C and Y.Y.)."
