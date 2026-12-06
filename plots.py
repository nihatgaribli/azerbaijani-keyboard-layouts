#!/usr/bin/env python3
"""Məqalə qrafikləri (PDF + PNG 300 dpi), results/figures/ qovluğuna.

  fig_kcurve       — k dəyişmə əyrisi: xərc və SFB, 3 korpus (results/kcurve.csv)
  fig_sfb          — SFB %, 4 düzülüş × 3 korpus, bootstrap 95% CI (results/bootstrap_ci.csv)
  fig_key_heatmap  — hər düymənin yükü (kitab korpusu), 4 düzülüş
  fig_finger_load  — barmaq yükü % (kitab korpusu), 4 düzülüş
  fig_tradeoff     — öyrənmə yükü (yerini dəyişən hərflərin basma payı) və xərc A/B, kitab (results/learning_burden.csv)

Cədvəl ekvivalentləri: results/finger_load.csv, results/key_load.csv.
Əvvəlcə: analysis.py, kcurve.py, bootstrap.py, learning_burden.py. Təsadüfilik yoxdur.

İstifadə: python plots.py
"""
import csv
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, Normalize  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from analysis import CORPORA, DATA, LAYOUTS, RESULTS  # noqa: E402
from kbd_eval import finger, load_stats  # noqa: E402

FIG = os.path.join(RESULTS, "figures")

# Etiketlər (ingiliscə draft üçün; Azərbaycan dilinə keçmək üçün yalnız bunu dəyiş)
NAME = {"QÜERTY-Az": "QWERTY-Az", "PÜŞUD": "PÜŞUD", "QÜERTY+6": "QWERTY+6", "Optimal": "Optimal (SA)"}
CORPUS = {"kitab": "Books", "şərh": "Comments", "vikipediya": "Wikipedia"}
FINGERS = ["L pinky", "L ring", "L middle", "L index", "R index", "R middle", "R ring", "R pinky"]
COST, SFB = "Xərc (aşağı=yaxşı)", "Eyni barmaq bigram %"

# Kateqorial palitra (validate_palette.js: light, adjacent — PASS; aqua/sarı < 3:1 →
# birbaşa etiketlər və CSV cədvəlləri). Rəng düzülüşə bağlıdır, bütün qrafiklərdə eyni.
COLOR = {"QÜERTY-Az": "#2a78d6", "PÜŞUD": "#eb6834", "QÜERTY+6": "#1baf7a", "Optimal": "#eda100"}
SAMEHAND = "#e87ba4"   # 5-ci kateqorial yer (magenta); 5 rəngli palitra da validate_palette.js ilə PASS
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
GRID, AXIS, SURFACE = "#e1e0d9", "#c3c2b7", "#ffffff"
SEQ = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

plt.rcParams.update({
    "font.family": "Arial", "font.size": 8,  # PLOS ONE: Arial/Times, 8–12 pt
    "axes.titlesize": 9, "axes.labelsize": 8,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.linewidth": 0.6,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.5,
    "axes.axisbelow": True, "legend.frameon": False, "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE, "pdf.fonttype": 42,
})


def read_csv(name):
    with open(os.path.join(RESULTS, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save(fig, name):
    os.makedirs(FIG, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    # PLOS ONE: TIFF, RGB (alfa kanalı yox), LZW, 300 dpi, en 789–2250 piksel
    from PIL import Image
    im = Image.open(os.path.join(FIG, f"{name}.png")).convert("RGB")
    assert 789 <= im.width <= 2250 and im.height <= 2625, (name, im.size)
    im.save(os.path.join(FIG, f"{name}.tif"), compression="tiff_lzw", dpi=(300, 300))
    print(f"  {name}.pdf / .png")


def fig_kcurve():
    rows = read_csv("kcurve.csv")
    ref = {(r["korpus"], r["düzülüş"], r["metrika"]): float(r["dəyər"])
           for r in read_csv("metrics_long.csv")}
    fig, axes = plt.subplots(2, 3, figsize=(7.2, 4.4), sharex=True, sharey="row")
    for j, c in enumerate(CORPORA):
        rc = [r for r in rows if r["korpus"] == c]
        ks = [int(r["k"]) for r in rc]
        for i, (key, ylabel) in enumerate([(COST, "Cost (lower = better)"),
                                           (SFB, "Same-finger bigrams (%)")]):
            ax = axes[i, j]
            ys = [float(r[key]) for r in rc]
            # PÜŞUD etiketi xəttin üstündə, Optimal altında; ikisi də panelin içində, sağda
            for n, va, dy in (("PÜŞUD", "bottom", 2), ("Optimal", "top", -2)):
                v = ref[(c, n, key)]
                ax.axhline(v, color=COLOR[n], lw=1.2, zorder=1)
                ax.annotate(NAME[n], (12.4, v), xytext=(0, dy), textcoords="offset points",
                            color=INK2, va=va, ha="right", fontsize=8)
            ax.plot(ks, ys, color=COLOR["QÜERTY-Az"], lw=1.6, marker="o", ms=3, mew=0,
                    zorder=3, label="QWERTY-Az + k swaps")
            ax.plot([6], [ys[6]], marker="o", ms=8, color=COLOR["QÜERTY+6"], mec=SURFACE,
                    mew=1.5, zorder=4, ls="none", label="QWERTY+6 (proposal)")
            ax.annotate(f"{ys[6]:.2f}", (6, ys[6]), xytext=(-6, -6) if i == 0 else (0, -12),
                        textcoords="offset points", ha="right" if i == 0 else "center",
                        va="top" if i == 0 else "baseline", fontsize=8, color=INK)
            if i == 0:
                ax.set_title(CORPUS[c] + (" (train)" if c == "kitab" else " (test)"), color=INK)
            if j == 0:
                ax.set_ylabel(ylabel)
            if i == 1:
                ax.set_xlabel("Number of swaps k")
                ax.set_xticks(range(0, 13, 2))
            ax.set_xlim(-0.5, 12.5)
    axes[0, 0].set_ylim(1.0, 2.4)
    axes[1, 0].set_ylim(0, 16)
    h, lab = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.03), fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    save(fig, "fig_kcurve")


def fig_tradeoff():
    """Öyrənmə yükü (yerini dəyişən hərflərin basma payı) və xərc, kitab korpusu (learning_burden.csv)."""
    rows = [r for r in read_csv("learning_burden.csv") if r["korpus"] == "kitab"]
    x = lambda r: float(r["basma payı %"])  # noqa: E731
    # bir sütunluq qrafik (IEEE sütunu ~3,5 düym): iki panel üst-üstə, ümumi x oxu
    fig, axes = plt.subplots(2, 1, figsize=(3.5, 4.6), sharex=True)
    par = read_csv("pareto.csv")
    for ax, key, ylabel, model in ((axes[0], "xərc A", "Cost A", "A"),
                                   (axes[1], "xərc B (ms)", "Cost B (ms)", "B")):
        # Pareto cəbhəsi (pareto.py): pilləli xətt, neytral rəngdə (identifikasiya yox, istinad xətti)
        fr = sorted((float(r["R (yerini dəyişən basma %)"]), float(r["xərc"])) for r in par
                    if r["model"] == model and r["cəbhədə"] == "True")
        ax.step([p[0] for p in fr], [p[1] for p in fr], where="post", color=MUTED, lw=1.0, ls="--",
                zorder=2, label="Pareto front (cost vs. relocated share)")
        g = [r for r in rows if r["seriya"] == "acgöz"]
        sh = [g[0]] + [r for r in rows if r["seriya"] == "acgöz, eyni əl"]
        for ser, color, lab in ((g, COLOR["QÜERTY-Az"], "QWERTY-Az + k swaps"),
                                (sh, SAMEHAND, "QWERTY-Az + k same-hand swaps")):
            ax.plot([x(r) for r in ser], [float(r[key]) for r in ser], color=color, lw=1.6,
                    marker="o", ms=3, mew=0, zorder=3, label=lab)
        # QWERTY+6 etiketi nöqtənin solunda-altında, eyni əl variantı sağında-üstündə (xətlərdən uzaq)
        q6 = ((-7, -7), "right", "top") if model == "A" else ((6, -7), "left", "top")   # B: Pareto pilləsindən uzaq
        for r, name, color, off, ha, va in ((g[6], "QWERTY+6", COLOR["QÜERTY+6"], *q6),
                                            (sh[6], "same-hand +6", SAMEHAND, (4, 7), "left", "bottom")):
            ax.plot([x(r)], [float(r[key])], marker="o", ms=8, color=color, mec=SURFACE, mew=1.5,
                    zorder=4, ls="none")
            ax.annotate(name, (x(r), float(r[key])), xytext=off, textcoords="offset points",
                        ha=ha, va=va, fontsize=8, color=INK)
        for n in ("PÜŞUD", "Optimal"):
            r = next(r for r in rows if r["seriya"] == n)
            ax.plot([x(r)], [float(r[key])], marker="D", ms=6, color=COLOR[n], mec=SURFACE, mew=1.2,
                    zorder=4, ls="none")
            # PÜŞUD etiketi markerin altında (eyni əl etiketi ilə toqquşmasın), Optimal solunda
            # Optimal: A panelində Pareto xətti markerin solundan keçir, ona görə etiket sol-aşağıdadır
            off, ha, va = (((4, -7), "right", "top") if n == "PÜŞUD" else
                           ((-6, -5), "right", "top") if model == "A" else ((-6, 0), "right", "center"))
            ax.annotate(NAME[n], (x(r), float(r[key])), xytext=off, textcoords="offset points",
                        ha=ha, va=va, fontsize=8, color=INK)
        ax.annotate("QWERTY-Az", (0, float(g[0][key])), xytext=(4, 5), textcoords="offset points",
                    ha="left", va="bottom", fontsize=8, color=INK)
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo - (0.04 * (hi - lo) if model == "A" else 0), hi + 0.06 * (hi - lo))
        ax.set_xlim(-3, 103)
        ax.set_ylabel(ylabel)
    axes[1].set_xlabel("Keystrokes on relocated letters (%)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=1, bbox_to_anchor=(0.5, 1.02), fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, "fig_tradeoff")


def fig_sfb():
    ci = {(r["korpus"], r["müqayisə"]): r for r in read_csv("bootstrap_ci.csv") if r["metrika"] == SFB}
    fig, ax = plt.subplots(figsize=(5.2, 2.8))
    width, gap = 0.19, 0.02
    for j, c in enumerate(CORPORA):
        for i, n in enumerate(LAYOUTS):
            r = ci[(c, n)]
            v, lo, hi = float(r["nöqtə"]), float(r["CI 2.5%"]), float(r["CI 97.5%"])
            x = j + (i - 1.5) * (width + gap)
            ax.bar(x, v, width, color=COLOR[n], label=NAME[n] if j == 0 else None, zorder=2)
            ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], color=INK, lw=0.8, capsize=1.5, zorder=3)
            ax.text(x, hi + 0.25, f"{v:.1f}", ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(range(len(CORPORA)), [CORPUS[c] for c in CORPORA])
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Same-finger bigrams (%)")
    ax.set_ylim(0, 16.5)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.14), fontsize=8)
    fig.tight_layout()
    save(fig, "fig_sfb")


def key_xy(pos):
    r, c = pos
    return c + (0.0, 0.25, 0.75)[r], 2 - r  # ANSI pilləli sıra sürüşməsi


def fig_key_heatmap(uni):
    U = sum(uni.values())
    share = {ch: 100 * n / U for ch, n in uni.items()}
    cmap = LinearSegmentedColormap.from_list("seq_blue", SEQ)
    norm = Normalize(0, max(share.values()))
    # Düymələr kiçikdir: içində yalnız hərf; dəqiq paylar results/key_load.csv-dədir
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 2.9), gridspec_kw={"hspace": 0.15, "wspace": 0.05})
    for ax, (n, lay) in zip(axes.flat, LAYOUTS.items()):
        for ch, pos in lay.items():
            x, y = key_xy(pos)
            rgb = cmap(norm(share[ch]))
            lum = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
            tc = SURFACE if lum < 0.45 else INK
            ax.add_patch(Rectangle((x, y), 0.92, 0.92, facecolor=rgb, edgecolor=SURFACE, lw=1.5))
            ax.text(x + 0.46, y + 0.46, ch, ha="center", va="center", fontsize=8, color=tc,
                    fontweight="bold")
        ax.set_xlim(-0.1, 12.1)
        ax.set_ylim(-0.1, 3.0)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(NAME[n], color=INK, pad=2)
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, ax=axes, orientation="horizontal", fraction=0.04, pad=0.03, aspect=50)
    cb.set_label("Share of all letters, book corpus (%)", color=INK2)
    cb.outline.set_visible(False)
    save(fig, "fig_key_heatmap")


def finger_load(uni):
    U = sum(uni.values())
    out = {}
    for n, lay in LAYOUTS.items():
        load = [0.0] * 8
        for ch, cnt in uni.items():
            load[finger(lay[ch])] += 100 * cnt / U
        out[n] = load
    return out


def fig_finger_load(load):
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    width, gap = 0.19, 0.02
    for i, n in enumerate(LAYOUTS):
        xs = [f + (i - 1.5) * (width + gap) for f in range(8)]
        ax.bar(xs, load[n], width, color=COLOR[n], label=NAME[n], zorder=2)
    ax.axvline(3.5, color=AXIS, lw=0.6)
    ax.set_xticks(range(8), FINGERS)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Share of keystrokes (%)")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.15), fontsize=8)
    fig.tight_layout()
    save(fig, "fig_finger_load")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    uni, _ = load_stats(os.path.join(DATA, CORPORA["kitab"]))
    load = finger_load(uni)

    U = sum(uni.values())
    with open(os.path.join(RESULTS, "finger_load.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["düzülüş"] + FINGERS)
        for n in LAYOUTS:
            w.writerow([n] + [f"{v:.2f}" for v in load[n]])
    with open(os.path.join(RESULTS, "key_load.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["düzülüş", "hərf", "sıra", "sütun", "barmaq", "pay %"])
        for n, lay in LAYOUTS.items():
            for ch, (r, c) in sorted(lay.items(), key=lambda kv: kv[1]):
                w.writerow([n, ch, r, c, FINGERS[finger((r, c))], f"{100 * uni[ch] / U:.3f}"])

    print(f"Yazılır: {FIG}")
    fig_kcurve()
    fig_sfb()
    fig_key_heatmap(uni)
    fig_finger_load(load)
    fig_tradeoff()


if __name__ == "__main__":
    main()
