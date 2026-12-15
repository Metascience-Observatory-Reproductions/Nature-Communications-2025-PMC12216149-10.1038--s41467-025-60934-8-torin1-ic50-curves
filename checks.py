"""Consistency checks that need no random-number generator.

Reads ic50_source_data.csv (Supplementary Figs. 2a and 3f), other_source_data.csv (the qPCR
panels Supplementary Figs. 2d and 3c from the same workbook), figure_points.csv and
figure_comparison.csv (written by make_overlays.py from the published figures).
"""

import csv
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_EVEN
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ic50 = list(csv.DictReader(open(HERE / "ic50_source_data.csv", encoding="utf-8")))
other = {(r["panel"], r["cell"]): r["value"] for r in csv.DictReader(open(HERE / "other_source_data.csv", encoding="utf-8"))}
points = list(csv.DictReader(open(HERE / "figure_points.csv", encoding="utf-8")))
figcmp = list(csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")))


def col(panel, name):
    return np.array([float(r[name]) for r in ic50 if r["panel"] == panel])


def v(panel, cell):
    return float(other[(panel, cell)])


def digits(panel, cols, rows):
    """Range of significant digits of the listed cells, as stored."""
    n = [len(other[(panel, f"{c}{r}")].lstrip("-").replace(".", "").lstrip("0").rstrip("0"))
         for c in cols for r in rows]
    return f"{min(n)}-{max(n)}" if min(n) != max(n) else f"{n[0]}"


PANELS = [("SFig 2a", "MEC1"), ("SFig 3f", "hiPSC-epi")]
n = 0


def obs(text):
    global n
    n += 1
    print(f"\n{n}. {text}")


# 1. The mean growth column is an exact logistic curve
obs("Relative_growth_mean is an exact logistic curve of log_uM (top 100, bottom 0):")
for panel, cell in PANELS:
    x, y = col(panel, "log_uM"), col(panel, "Relative_growth_mean")
    t = np.log10(100 / y - 1)                      # = Hill * (x - log10 IC50) for a 0-100 logistic
    hill, c0 = np.polyfit(x, t, 1)
    log_ic50 = -c0 / hill
    resid = np.max(np.abs(t - (hill * x + c0)))
    print(f"   {panel} ({cell}): Hill slope {hill:.6f}, log10 IC50 {log_ic50:.6f} "
          f"(IC50 {10 ** log_ic50 * 1000:.4f} nM), largest residual {resid:.1e} log units")
    print(f"      growth runs from {y.max():.4f} % at log_uM {x[np.argmax(y)]:g} to {y.min():.4f} % at log_uM {x[np.argmin(y)]:g}")

# 2. Dose spacing
obs("Dose spacing of the log_uM column, the stated dilution, and the plotted dots:")
for panel, cell in PANELS:
    x = col(panel, "log_uM")
    d = np.diff(x)
    print(f"   {panel} ({cell}): 12 doses from {x[0]:g} to {x[-1]:g}, step {d.mean():.6f} log units "
          f"(range of steps {d.min():.12f} to {d.max():.12f}) = dilution factor {10 ** d.mean():.3f}")
print(f"   a 1:3 dilution series (Methods and both captions) has a step of log10(3) = {np.log10(3):.4f}")
for fig, series in [("S2a", "MEC1"), ("S3f", "MEC1"), ("S3f", "hiPSC-epi")]:
    xs = np.array([float(p["log_uM"]) for p in points if p["figure"] == fig and p["series"] == series])
    inner = xs[xs > -4.5]                           # leave out the dot drawn at the y axis (log_uM about -5)
    print(f"   published Supplementary Fig. {fig[1:]} {series}: {len(xs)} dots; {len(inner)} at log_uM "
          f"{inner.min():.2f} to {inner.max():.2f}, median step {np.median(np.diff(inner)):.3f} "
          f"(log10(2) = {np.log10(2):.3f})" + (f"; one more at the y axis, log_uM {xs.min():.2f}" if len(xs) > len(inner) else ""))


# 3. How the values were stored
def cut15(s, mode):
    d = Decimal(s)
    if d == 0:
        return 0.0
    step = Decimal(1).scaleb(d.adjusted() - 14)
    return float(d.quantize(step, rounding=mode))


obs("Every value in the three columns has at most 15 significant digits. The logistic formula and "
    "linspace give the same 15 digits as the workbook when the extra digits are cut, not rounded:")
x = np.linspace(-4, 2, 12)
gen = {}
for panel, ic, h in [("SFig 2a", 0.06, 1.2), ("SFig 3f", 2.3, 1.0)]:
    gen[(panel, "log_uM")] = x
    gen[(panel, "Relative_growth_mean")] = 100 / (1 + 10 ** ((x - np.log10(ic)) * h))
cut_ok = round_ok = differ = total = 0
for (panel, name), g in gen.items():
    pub = col(panel, name)
    for p, q in zip(pub, g):
        c, r = cut15(repr(float(q)), ROUND_DOWN), cut15(repr(float(q)), ROUND_HALF_EVEN)
        total += 1
        cut_ok += c == p
        round_ok += r == p
        differ += c != r
print(f"   log_uM and Relative_growth_mean, 48 cells: cut to 15 digits matches {cut_ok} of {total}; "
      f"rounded to 15 digits matches {round_ok} of {total} (the two differ in {differ} cells)")
print("   (Excel keeps 15 significant digits of a longer number typed or pasted into a cell and drops "
      "the rest; replay.py shows the same for Std_dev)")

# 4. Std_dev against the mean
obs("Std_dev against the mean growth:")
for panel, cell in PANELS:
    y, s = col(panel, "Relative_growth_mean"), col(panel, "Std_dev")
    print(f"   {panel} ({cell}): Std_dev mean {s.mean():.3f}, SD {s.std(ddof=1):.3f}, range {s.min():.3f} to {s.max():.3f}; "
          f"Pearson r with the mean growth {np.corrcoef(y, s)[0, 1]:+.3f}; "
          f"rows where mean - Std_dev < 0: {int(np.sum(y - s < 0))} of {len(y)}")

# 5. Figure comparison (make_overlays.py)
obs("Source-data points against the dots of the published panels (figure_comparison.csv; "
    "calibration from the axis ticks, about +-1 pixel):")
for r in figcmp:
    print(f"   Supplementary Fig. {r['figure'][1:]} {r['series']}: {r['plotted_dots']} dots plotted at log_uM "
          f"{r['plotted_x_range']} and growth {r['plotted_y_range']} %; file {r['file_points']} points at log_uM "
          f"{r['file_x_range']} and growth {r['file_y_range']} %; {r['file_points_with_dot_within_tol']} of "
          f"{r['file_points']} file points have a dot within {r['tolerance']}; "
          f"{r['plotted_dots_without_file_point']} dots have no file point")
mec = [p for p in points if p["series"] == "MEC1" and float(p["log_uM"]) > 0.5]
print(f"   MEC1 dots at log_uM > 0.5 (both figures): growth {min(float(p['growth_pct']) for p in mec):.1f} "
      f"to {max(float(p['growth_pct']) for p in mec):.1f} %; the file's MEC1 values at log_uM > 0.5: "
      f"{', '.join(f'{t:.3f}' for t in col('SFig 2a', 'Relative_growth_mean')[col('SFig 2a', 'log_uM') > 0.5])} %")

# 6. qPCR target Ct values back-calculated from the fold changes
obs("qPCR panels in the same workbook: each target Ct gives exactly the listed fold change by 2^-ddCt:")
worst = []
for gene, rows in [("Cdh1", (3, 4, 5)), ("Cdh2", (8, 9, 10))]:
    for r in rows:
        H, I = v("SFig 2d", f"H{r}"), v("SFig 2d", f"I{r}")
        for grp, hk, tg, fc in [("TGFb+Torin1", "J", "K", "P"), ("TGFb", "L", "M", "Q")]:
            calc = 2 ** -((v("SFig 2d", f"{tg}{r}") - v("SFig 2d", f"{hk}{r}")) - (I - H))
            worst.append(abs(calc - v("SFig 2d", f"{fc}{r}")))
print(f"   Supplementary Fig. 2d (Cdh1, Cdh2): 12 fold changes listed to 2-3 digits (e.g. "
      f"{v('SFig 2d', 'P3'):g}, {v('SFig 2d', 'P4'):g}, {v('SFig 2d', 'P5'):g}); 2^-ddCt from the Ct columns equals "
      f"them within {max(worst):.1e}; significant digits stored: target Ct with Torin1 or TGFb (columns K, M) "
      f"{digits('SFig 2d', 'KM', (3, 4, 5, 8, 9, 10))}, the other Ct columns (H, I, J, L) {digits('SFig 2d', 'HIJL', (3, 4, 5, 8, 9, 10))}")
worst = []
rows3 = (3, 4, 5, 8, 9, 10, 13, 14, 15)
for gene, r0 in [("WT1", 3), ("TBX18", 8), ("ALDH1A2", 13)]:
    for r in range(r0, r0 + 3):
        B, C, D, E = (v("SFig 3c", f"{c}{r}") for c in "BCDE")
        worst.append(abs(2 ** -((E - D) - (C - B)) - v("SFig 3c", f"H{r}")))
print(f"   Supplementary Fig. 3c (WT1, TBX18, ALDH1A2): 9 fold changes listed to 10 decimal places or fewer; 2^-ddCt from the "
      f"Ct columns equals them within {max(worst):.1e}; significant digits stored: day-24 target Ct (column E) "
      f"{digits('SFig 3c', 'E', rows3)}, the other Ct columns (B, C, D) {digits('SFig 3c', 'BCD', rows3)}")

# 7. p-values printed in the qPCR panels
obs("p-values printed in the qPCR panels, recomputed from the listed fold changes (control = 1, 1, 1):")
for gene, rows, pcells in [("Cdh1", (3, 4, 5), ("S4", "U4")), ("Cdh2", (8, 9, 10), ("S12", "U12"))]:
    for grp, c, pc in [("TGFb+Torin1", "P", pcells[0]), ("TGFb", "Q", pcells[1])]:
        fc = [v("SFig 2d", f"{c}{r}") for r in rows]
        st = stats.ttest_ind([1, 1, 1], fc).pvalue
        we = stats.ttest_ind([1, 1, 1], fc, equal_var=False).pvalue
        print(f"   Supplementary Fig. 2d {gene} {grp}: printed {v('SFig 2d', pc):g}; Student t {st:.4g}; Welch t {we:.4g}")
for gene, r0 in [("WT1", 3), ("TBX18", 8), ("ALDH1A2", 13)]:
    fc = [v("SFig 3c", f"H{r}") for r in range(r0, r0 + 3)]
    print(f"   Supplementary Fig. 3c {gene}: printed {v('SFig 3c', f'I{r0}'):g}; Student t {stats.ttest_ind([1, 1, 1], fc).pvalue:.4g}")
