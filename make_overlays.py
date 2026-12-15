"""Compare the source-data IC50 tables with the published Supplementary Figs. 2a and 3f.

Reads the Supplementary Information PDF (sources/41467_2025_60934_MOESM1_ESM.pdf; each figure is
one embedded JPEG), ic50_source_data.csv and compare.csv (run replay.py first).

* Axis calibration: two labelled ticks per axis, measured in the embedded JPEG's pixels (the
  constants below). Nothing is fitted to the data.
* Published dots: filled circles of the series colour (blue MEC1, grey hiPSC-epi) found as
  local maxima of the distance transform of a colour mask (radius >= 4 px), one per plotted
  column; written to figure_points.csv.
* Pairing: a source-data point "has a plotted dot" if a dot of the same series lies within
  TOL_X log units and TOL_Y growth-% of it. Counts go to figure_comparison.csv.
* Images:
  - overlays/figure_S2a_replot.png, overlays/figure_S3f_replot.png (committed): the
    source-data values replotted on the figure's axis limits, with the dot positions measured
    from the published panel. No part of the published image is reproduced in them.
  - sources/overlays_local/figure_*_overlay.png (not committed: the article's licence,
    CC BY-NC-ND 4.0, does not allow sharing adapted figures): the published panel, and the
    same panel with the source-data values drawn on top.
"""

import csv
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf
from PIL import Image
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "41467_2025_60934_MOESM1_ESM.pdf"
TOL_X, TOL_Y = 0.05, 3.0     # log10(uM), growth %

# Panel crops and tick calibrations, in pixels of the page's embedded JPEG.
PANELS = {
    "S2a": dict(
        page=3,                                  # PDF page 4: Supplementary Figure 2
        crop=(0, 40, 520, 470),
        plot_box=(125, 90, 400, 346),            # where dots are searched
        exclude=[],                              # legend areas
        # x: tick "-4" at column 170, tick "2" at column 387
        X_TICK_A=(-4.0, 170.0), X_TICK_B=(2.0, 387.0),
        # y: tick "0" at row 346, tick "110" at row 99
        Y_TICK_A=(0.0, 346.0), Y_TICK_B=(110.0, 99.0),
        series={"MEC1": "blue"},
        panels_in_file={"MEC1": "SFig 2a"},
        xlim=(-5.3, 2.3), ylim=(0, 110),
        title="Supplementary Fig. 2a (MEC1)",
    ),
    "S3f": dict(
        page=5,                                  # PDF page 6: Supplementary Figure 3
        crop=(0, 980, 690, 1400),
        plot_box=(120, 1010, 640, 1318),
        exclude=[(120, 1230, 320, 1318)],        # legend "MEC1 / hiPSC-epi"
        # x: tick "-4" at column 196, tick "2" at column 609
        X_TICK_A=(-4.0, 196.0), X_TICK_B=(2.0, 609.0),
        # y: tick "0" at row 1317.5, tick "120" at row 1023
        Y_TICK_A=(0.0, 1317.5), Y_TICK_B=(120.0, 1023.0),
        series={"MEC1": "blue", "hiPSC-epi": "grey"},
        panels_in_file={"MEC1": "SFig 2a", "hiPSC-epi": "SFig 3f"},
        xlim=(-5.3, 2.3), ylim=(0, 120),
        title="Supplementary Fig. 3f (MEC1 and hiPSC-epi)",
    ),
}


def page_image(page_index):
    doc = pymupdf.open(PDF)
    xref = doc[page_index].get_images(full=True)[0][0]
    return Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB")


def to_data(p, px, py):
    (xa, pxa), (xb, pxb) = p["X_TICK_A"], p["X_TICK_B"]
    (ya, pya), (yb, pyb) = p["Y_TICK_A"], p["Y_TICK_B"]
    return xa + (px - pxa) * (xb - xa) / (pxb - pxa), ya + (py - pya) * (yb - ya) / (pyb - pya)


def to_pixel(p, x, y):
    (xa, pxa), (xb, pxb) = p["X_TICK_A"], p["X_TICK_B"]
    (ya, pya), (yb, pyb) = p["Y_TICK_A"], p["Y_TICK_B"]
    return pxa + (x - xa) * (pxb - pxa) / (xb - xa), pya + (y - ya) * (pyb - pya) / (yb - ya)


def find_dots(img, p, colour):
    a = np.asarray(img).astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    if colour == "blue":
        m = (B > 110) & (B - R > 60) & (B - G > 30)
    else:
        hi, lo = np.maximum(np.maximum(R, G), B), np.minimum(np.minimum(R, G), B)
        m = (hi - lo < 30) & (hi > 110) & (hi < 215)
    x0, y0, x1, y1 = p["plot_box"]
    mm = np.zeros_like(m)
    mm[y0:y1, x0:x1] = m[y0:y1, x0:x1]
    for ex0, ey0, ex1, ey1 in p["exclude"]:
        mm[ey0:ey1, ex0:ex1] = False
    mm = nd.binary_closing(mm, structure=np.ones((3, 3)))
    dt = nd.distance_transform_edt(mm)
    peaks = (dt == nd.maximum_filter(dt, size=9)) & (dt >= 4)
    lab, n = nd.label(peaks)
    cand = [(c[1], c[0], dt[int(round(c[0])), int(round(c[1]))])
            for c in nd.center_of_mass(peaks, lab, range(1, n + 1))]
    cand.sort()
    dots = []                       # one dot per plotted column: keep the widest peak
    for c in cand:
        if dots and abs(c[0] - dots[-1][0]) < 6:
            if c[2] > dots[-1][2]:
                dots[-1] = c
        else:
            dots.append(c)
    return [(px, py) for px, py, _ in dots]


def main():
    data = list(csv.DictReader(open(HERE / "ic50_source_data.csv", encoding="utf-8")))
    comp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    reproduced = {(r["panel"], r["row"]): r["Std_dev_diff"] == "0" or
                  abs(float(r["Std_dev_diff"])) < 1e-13 for r in comp}
    (HERE / "overlays").mkdir(exist_ok=True)
    local = HERE / "sources" / "overlays_local"
    local.mkdir(exist_ok=True)
    pts_rows, cmp_rows = [], []
    for key, p in PANELS.items():
        img = page_image(p["page"])
        found = {}
        for series, colour in p["series"].items():
            dots = find_dots(img, p, colour)
            found[series] = [(px, py) + to_data(p, px, py) for px, py in dots]
            for px, py, x, y in found[series]:
                pts_rows.append({"figure": key, "series": series, "px": f"{px:.1f}", "py": f"{py:.1f}",
                                 "log_uM": f"{x:.3f}", "growth_pct": f"{y:.2f}"})
        file_pts = {}
        for series, fpanel in p["panels_in_file"].items():
            file_pts[series] = [r for r in data if r["panel"] == fpanel]
            pub = found[series]
            n_match = n_match_sd = 0
            used = set()
            for r in file_pts[series]:
                x, y = float(r["log_uM"]), float(r["Relative_growth_mean"])
                hit = [k for k, (_, _, dx, dy) in enumerate(pub) if abs(dx - x) <= TOL_X and abs(dy - y) <= TOL_Y]
                if hit:
                    n_match += 1
                    n_match_sd += reproduced[(r["panel"], r["row"])]
                    used.update(hit)
            xs = [d[2] for d in pub]
            in_range = sum(min(xs) - TOL_X <= float(r["log_uM"]) <= max(xs) + TOL_X for r in file_pts[series])
            cmp_rows.append({
                "figure": key, "series": series, "source_data_panel": fpanel,
                "plotted_dots": len(pub),
                "plotted_x_range": f"{min(xs):.2f} to {max(xs):.2f}",
                "plotted_y_range": f"{min(d[3] for d in pub):.1f} to {max(d[3] for d in pub):.1f}",
                "file_points": len(file_pts[series]),
                "file_x_range": f"{min(float(r['log_uM']) for r in file_pts[series]):.2f} to "
                                f"{max(float(r['log_uM']) for r in file_pts[series]):.2f}",
                "file_y_range": f"{min(float(r['Relative_growth_mean']) for r in file_pts[series]):.1f} to "
                                f"{max(float(r['Relative_growth_mean']) for r in file_pts[series]):.1f}",
                "file_points_in_plotted_x_range": in_range,
                "file_points_with_dot_within_tol": n_match,
                "reproduced_std_dev_rows_with_dot": n_match_sd,
                "plotted_dots_without_file_point": len(pub) - len(used),
                "tolerance": f"+-{TOL_X} log uM, +-{TOL_Y} %",
            })
        draw_local(key, p, img, found, file_pts, local)
        draw_replot(key, p, found, file_pts, cmp_rows)

    with open(HERE / "figure_points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(pts_rows[0]))
        w.writeheader()
        w.writerows(pts_rows)
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(cmp_rows[0]))
        w.writeheader()
        w.writerows(cmp_rows)
    for r in cmp_rows:
        print(f"{r['figure']} {r['series']}: {r['plotted_dots']} plotted dots, {r['file_points']} file points; "
              f"{r['file_points_with_dot_within_tol']} file points have a dot within {r['tolerance']}")


def title_counts(key, rows):
    parts = [f"{r['series']} {r['file_points_with_dot_within_tol']} of {r['file_points']}"
             for r in rows if r["figure"] == key]
    return "; ".join(parts)


def draw_replot(key, p, found, file_pts, cmp_rows):
    fig, ax = plt.subplots(figsize=(6.4, 4.6), dpi=150)
    colours = {"MEC1": "#1f3fbf", "hiPSC-epi": "#777777"}
    for series in p["panels_in_file"]:
        c = colours[series]
        xs = [d[2] for d in found[series]]
        ys = [d[3] for d in found[series]]
        ax.plot(xs, ys, "x", color=c, ms=7, mew=1.6, label=f"{series}: dot measured on published panel")
        fx = np.array([float(r["log_uM"]) for r in file_pts[series]])
        fy = np.array([float(r["Relative_growth_mean"]) for r in file_pts[series]])
        fs = np.array([float(r["Std_dev"]) for r in file_pts[series]])
        ax.errorbar(fx, fy, yerr=fs, fmt="none", ecolor="red", elinewidth=1.2, capsize=3)
        ax.plot(fx, fy, "o", mfc="none", mec=c, ms=7, mew=1.4,
                label=f"{series}: SourceData.xlsx mean (red bar: Std_dev)")
    ax.set_xlim(*p["xlim"])
    ax.set_ylim(*p["ylim"])
    ax.set_xlabel("log [µM]")
    ax.set_ylabel("Relative growth (%)")
    ax.set_title(f"{p['title']}: replotted from SourceData.xlsx\n"
                 f"file points with a published dot within ±{TOL_X} log µM, ±{TOL_Y:g} %: "
                 f"{title_counts(key, cmp_rows)}", fontsize=8.5)
    ax.legend(fontsize=7, loc="lower left")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(HERE / "overlays" / f"figure_{key}_replot.png")
    plt.close(fig)


def draw_local(key, p, img, found, file_pts, outdir):
    x0, y0, x1, y1 = p["crop"]
    crop = img.crop(p["crop"])
    fig, axes = plt.subplots(1, 2, figsize=(2 * (x1 - x0) / 60, (y1 - y0) / 60), dpi=120)
    for ax in axes:
        ax.imshow(crop, extent=(x0, x1, y1, y0))
        ax.set_axis_off()
    ax = axes[1]
    for series in p["panels_in_file"]:
        for r in file_pts[series]:
            px, py = to_pixel(p, float(r["log_uM"]), float(r["Relative_growth_mean"]))
            _, top = to_pixel(p, 0, float(r["Relative_growth_mean"]) + float(r["Std_dev"]))
            _, bot = to_pixel(p, 0, float(r["Relative_growth_mean"]) - float(r["Std_dev"]))
            ax.plot([px, px], [top, bot], color="red", lw=1.2)
            ax.plot([px - 3, px + 3], [top, top], color="red", lw=1.2)
            ax.plot([px - 3, px + 3], [bot, bot], color="red", lw=1.2)
            ax.plot(px, py, "o", mfc="none", mec="blue" if series == "MEC1" else "black", ms=6, mew=1.2)
    axes[0].set_title(f"{p['title']} as published", fontsize=9)
    axes[1].set_title("with SourceData.xlsx means (circles) and Std_dev (red bars)", fontsize=9)
    fig.tight_layout()
    fig.savefig(outdir / f"figure_{key}_overlay.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
