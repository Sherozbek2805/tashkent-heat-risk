"""Figure 1: analysis pipeline. Run with the project venv: python pipeline_figure.py"""
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

INK, INK_2, MUTED, LINE = "#0b0b0b", "#52514e", "#898781", "#c3c2b7"
H_C, E_C, V_C, OUT_C = "#eb6834", "#2a78d6", "#4a3aa7", "#1baf7a"
mpl.rcParams.update({"font.family": "sans-serif",
                     "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial"]})

fig, ax = plt.subplots(figsize=(12, 5.6))
ax.set_xlim(0, 120); ax.set_ylim(0, 56); ax.axis("off")


def box(x, y, w, h, title, sub="", color=LINE, fill="white", dashed=False, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                lw=1.6, ec=color, fc=fill, ls="--" if dashed else "-"))
    cy = y + h / 2
    if sub:
        n = sub.count("\n") + 1                       # lines in the subtitle
        ax.text(x + w / 2, cy + 1.3 + 1.2 * (n - 1), title, ha="center", va="center",
                fontsize=9.5, color=INK, fontweight="bold" if bold else "normal")
        ax.text(x + w / 2, cy - 1.6 + 1.2 * (n - 1), sub, ha="center", va="top" if n > 1
                else "center", fontsize=8, color=INK_2, linespacing=1.5)
    else:
        ax.text(x + w / 2, cy, title, ha="center", va="center", fontsize=9.5,
                color=INK, fontweight="bold" if bold else "normal")
    return (x, y, w, h)


def arrow(a, b, color=MUTED, dashed=False, start="r", end="l"):
    def pt(bx, side):
        x, y, w, h = bx
        return {"r": (x + w + 0.4, y + h / 2), "l": (x - 0.4, y + h / 2),
                "t": (x + w / 2, y + h + 0.4), "b": (x + w / 2, y - 0.4)}[side]
    ax.annotate("", xy=pt(b, end), xytext=pt(a, start),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3,
                                ls="--" if dashed else "-", shrinkA=0, shrinkB=0,
                                mutation_scale=11))


def header(x, text):
    ax.text(x, 54.5, text, ha="center", va="center", fontsize=10.5, color=MUTED,
            fontweight="bold")


# column headers
for x, t in [(11, "1  Data"), (37, "2  Indicators"), (60, "3  Normalise"),
             (82, "4  Composite"), (106, "5  Robustness & outputs")]:
    header(x, t)

# 1 data
lst  = box(2, 43, 18, 7, "Landsat 8/9 LST", "58 scenes, Jun–Sep 2025")
cnt  = box(2, 33, 18, 7, "Mahalla register", "585 units, 2023 residents")
age  = box(2, 23, 18, 7, "District age data", "12 districts, 2023")
s2   = box(2, 13, 18, 7, "Sentinel-2", "NDVI, NDBI (131 scenes)")
wp   = box(2, 3, 18, 7, "WorldPop R2025A", "density, age–sex", dashed=True)

# 2 indicators
H = box(28, 43, 18, 7, "Hazard (H)", "mahalla mean LST", color=H_C)
E = box(28, 33, 18, 7, "Exposure (E)", "log population density", color=E_C)
V = box(28, 23, 18, 7, "Vulnerability (V)", "share aged <6 and 65+", color=V_C)
arrow(lst, H); arrow(cnt, E); arrow(age, V)

# 3 normalise
N = box(52, 28, 16, 17, "Min–max", "baseline;\npercentile rank\nas alternative")
for c in (H, E, V):
    arrow(c, N, color={H: H_C, E: E_C, V: V_C}[c])

# 4 composite
C = box(74, 28, 16, 17, "HEV index", "(H + E + V) / 3\nrank of 585\nmahallas", color=INK)
arrow(N, C, color=INK)

# 5 robustness and outputs
spec = box(96, 43, 21, 7, "6 specifications", "log/raw · min–max/rank · V±")
oat  = box(96, 33, 21, 7, "Weighting sweep", "each weight 0 to 2/3")
prof = box(96, 23, 21, 7, "8 risk profiles", "median split H± E± V±", color=OUT_C)
rel  = box(96, 13, 21, 7, "NDVI–LST analysis", "correlation, regression", color=OUT_C)
test = box(96, 3, 21, 7, "Accuracy tests", "vs register and official ages",
           dashed=True)
for t in (spec, oat, prof):
    arrow(C, t, color=INK)

# side paths: NDVI/NDBI are not in the index; WorldPop is tested, then rejected
ax.annotate("", xy=(95.6, 16.5), xytext=(20.4, 16.5),
            arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.3, mutation_scale=11))
ax.text(58, 17.6, "not part of the index", ha="center", va="bottom", fontsize=8,
        color=MUTED, style="italic")
ax.annotate("", xy=(95.6, 6.5), xytext=(20.4, 6.5),
            arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.3, ls="--",
                            mutation_scale=11))
ax.text(58, 7.6, "tested, then rejected", ha="center", va="bottom", fontsize=8,
        color=MUTED, style="italic")

out = Path(__file__).resolve().parent.parent / "figs"
out.mkdir(exist_ok=True)
for ext in ("png", "pdf", "svg"):
    fig.savefig(out / f"00_pipeline.{ext}", dpi=300, bbox_inches="tight", facecolor="white")
print("saved", out / "00_pipeline.png")
