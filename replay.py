"""Regenerate the IC50 dose-response tables of Supplementary Figs. 2a and 3f.

The source-data workbook (SourceData.xlsx, sheets 'Supplementary Figure 2' cells B4:E15 and
'Supplementary Figure 3' cells M4:P15) lists, for each cell type, 12 doses (`log_uM`), a mean
relative growth (`Relative_growth_mean`) and a standard deviation (`Std_dev`).

This script rebuilds all three columns:
  * log_uM               = np.linspace(-4, 2, 12)
  * Relative_growth_mean = 100 / (1 + 10 ** ((log_uM - log10(IC50)) * Hill))
                           MEC1: IC50 = 0.06 uM, Hill = 1.2;  hiPSC-epi: IC50 = 2.3 uM, Hill = 1.0
  * Std_dev              = NumPy legacy normal draws after np.random.seed(1):
                           MEC1 = normal(3, 0.5, 12) (draws 0-11), then
                           hiPSC-epi = normal(5, 1, 12) (draws 12-23)

The workbook holds each value as Python prints it (the shortest round-trip repr) cut, not
rounded, to 15 significant digits, which is what Excel does with longer numbers typed or pasted
into a cell. A cell counts as reproduced only if that 15-digit value equals the workbook's
value exactly. Writes compare.csv and exits non-zero on any mismatch.
"""

import csv
import sys
from decimal import Decimal, ROUND_DOWN
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def excel_15_digits(value):
    """Python's repr of a float, cut (not rounded) to 15 significant digits."""
    d = Decimal(repr(float(value)))
    if d == 0:
        return 0.0
    step = Decimal(1).scaleb(d.adjusted() - 14)
    return float(d.quantize(step, rounding=ROUND_DOWN))


# --- the program -------------------------------------------------------------------------
np.random.seed(1)
log_uM = np.linspace(-4, 2, 12)
generated = {}
for panel, ic50_uM, hill, sd_mean, sd_sd in [('SFig 2a', 0.06, 1.2, 3, 0.5),     # MEC1
                                              ('SFig 3f', 2.3, 1.0, 5, 1)]:      # hiPSC-epi
    growth = 100 / (1 + 10 ** ((log_uM - np.log10(ic50_uM)) * hill))
    std_dev = np.random.normal(sd_mean, sd_sd, 12)    # draws 0-11, then 12-23
    generated[panel] = {'log_uM': log_uM, 'Relative_growth_mean': growth, 'Std_dev': std_dev}

# --- compare with the workbook -----------------------------------------------------------
COLS = ['log_uM', 'Relative_growth_mean', 'Std_dev']
rows = list(csv.DictReader(open(HERE / 'ic50_source_data.csv', encoding='utf-8')))
out, ok, n = [], {c: 0 for c in COLS}, {c: 0 for c in COLS}
seen = {}
for r in rows:
    i = seen.get(r['panel'], 0)
    seen[r['panel']] = i + 1
    rec = {'panel': r['panel'], 'sheet': r['sheet'], 'row': r['row'], 'Cell_type': r['Cell_type']}
    for c in COLS:
        pub = float(r[c])
        gen = float(generated[r['panel']][c][i])
        n[c] += 1
        ok[c] += excel_15_digits(gen) == pub
        d = pub - gen
        rec[f'{c}_published'] = r[c]
        rec[f'{c}_generated'] = repr(gen)
        rec[f'{c}_diff'] = '0' if d == 0 else f'{d:.2e}'
    out.append(rec)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print('Supplementary Figs. 2a and 3f, SourceData.xlsx (24 rows, 2 cell types)')
print(f"log_uM:               {ok['log_uM']} of {n['log_uM']} equal np.linspace(-4, 2, 12)")
print(f"Relative_growth_mean: {ok['Relative_growth_mean']} of {n['Relative_growth_mean']} equal the logistic formula")
print(f"Std_dev:              {ok['Std_dev']} of {n['Std_dev']} equal np.random.seed(1) normal draws 0-23")
print('(each compared at the 15 significant digits the workbook stores; compare.csv has every cell)')
total_ok, total = sum(ok.values()), sum(n.values())
print(f'\n{total_ok} of {total} cells reproduced ({ok["Std_dev"]} of {n["Std_dev"]} Std_dev values by the generator).')
sys.exit(0 if total_ok == total else 1)
