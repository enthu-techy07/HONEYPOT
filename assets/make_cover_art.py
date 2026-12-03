"""Generate a clean vector-style honeypot + cyber-hex illustration for Slides 1 & 13."""
from pathlib import Path
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.path import Path as MplPath

OUT_PATH = Path(__file__).parent / "cover_honey_cyber.png"

# Palette matching HACKR B33 deck
BG_CREAM = "#F5E6C4"
HONEY_GOLD = "#F4A21D"
HONEY_AMBER = "#D96B27"
DARK_BROWN = "#432818"
MID_BROWN = "#6F4529"
SOFT_GOLD = "#FCE3A6"


def hexagon_verts(cx: float, cy: float, r: float) -> np.ndarray:
    angles = np.linspace(0, 2 * math.pi, 7)[:-1] + math.pi / 6
    return np.column_stack([cx + r * np.cos(angles), cy + r * np.sin(angles)])


def main() -> None:
    fig, ax = plt.subplots(figsize=(6.667, 7.5), dpi=200)
    fig.patch.set_facecolor(BG_CREAM)
    ax.set_facecolor(BG_CREAM)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11.25)
    ax.axis("off")

    # Subtle radial web lines from honey jar center (1.5, 5.4)
    jar_cx, jar_cy = 1.6, 5.4
    for angle_deg in np.linspace(-55, 55, 9):
        rad = math.radians(angle_deg)
        x2 = jar_cx + 10.5 * math.cos(rad)
        y2 = jar_cy + 10.5 * math.sin(rad)
        ax.plot([jar_cx, x2], [jar_cy, y2], color=MID_BROWN, alpha=0.22, lw=1.2, zorder=1)

    for radius in [2.6, 4.3, 6.0, 7.7]:
        arc_angles = np.linspace(-math.radians(52), math.radians(52), 80)
        ax.plot(
            jar_cx + radius * np.cos(arc_angles),
            jar_cy + radius * np.sin(arc_angles),
            color=MID_BROWN,
            alpha=0.18,
            lw=1.1,
            zorder=1,
        )

    # Honey jar body (left edge)
    jar_body = patches.FancyBboxPatch(
        (-0.4, 2.3),
        3.5,
        5.8,
        boxstyle="round,pad=0.1,rounding_size=0.65",
        facecolor=SOFT_GOLD,
        edgecolor=HONEY_GOLD,
        linewidth=3.0,
        alpha=0.95,
        zorder=3,
    )
    ax.add_patch(jar_body)

    # Inner golden honey fill
    honey_fill = patches.FancyBboxPatch(
        (-0.2, 2.5),
        3.1,
        4.3,
        boxstyle="round,pad=0.05,rounding_size=0.5",
        facecolor=HONEY_GOLD,
        edgecolor="none",
        alpha=0.92,
        zorder=4,
    )
    ax.add_patch(honey_fill)

    # Jar rim & lid
    rim = patches.FancyBboxPatch(
        (0.0, 8.15),
        2.7,
        0.55,
        boxstyle="round,pad=0.05,rounding_size=0.2",
        facecolor="#E9D3A4",
        edgecolor=HONEY_AMBER,
        linewidth=2.0,
        zorder=5,
    )
    ax.add_patch(rim)
    lid = patches.FancyBboxPatch(
        (-0.15, 8.65),
        3.0,
        0.55,
        boxstyle="round,pad=0.05,rounding_size=0.2",
        facecolor=HONEY_AMBER,
        edgecolor=DARK_BROWN,
        linewidth=1.8,
        zorder=5,
    )
    ax.add_patch(lid)

    # Circuit traces inside honey
    traces = [
        [(0.2, 3.3), (1.1, 3.3), (1.4, 3.7), (2.2, 3.7)],
        [(0.1, 4.3), (1.4, 4.3), (1.8, 4.7), (2.5, 4.7)],
        [(0.2, 5.4), (1.2, 5.4), (1.6, 5.0), (2.4, 5.0)],
        [(0.1, 6.2), (1.0, 6.2), (1.4, 5.8), (2.3, 5.8)],
    ]
    for pts in traces:
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color="#FFF7E0", lw=2.0, alpha=0.85, zorder=6)
        ax.scatter(xs[-1], ys[-1], s=42, color="#FFF7E0", zorder=7)

    # Honeycomb nodes representing captured attacker telemetry
    nodes = [
        (5.6, 8.3, HONEY_AMBER, "0101\nBRUTE"),
        (7.5, 6.4, DARK_BROWN, "1101\nRECON"),
        (5.3, 4.7, HONEY_GOLD, "1010\nWGET"),
        (7.2, 2.7, HONEY_AMBER, "0110\nCRON"),
    ]
    for nx, ny, col, label in nodes:
        # Stream arrow to jar
        ax.annotate(
            "",
            xy=(3.15, jar_cy + (ny - jar_cy) * 0.35),
            xytext=(nx - 0.85, ny),
            arrowprops=dict(arrowstyle="->", color=HONEY_AMBER, lw=2.2, alpha=0.75),
            zorder=4,
        )
        verts = hexagon_verts(nx, ny, 1.05)
        hex_patch = patches.Polygon(
            verts, closed=True, facecolor=col, edgecolor=BG_CREAM, linewidth=2.5, zorder=6
        )
        ax.add_patch(hex_patch)
        txt_col = "#FDF6E3" if col != HONEY_GOLD else DARK_BROWN
        ax.text(
            nx,
            ny,
            label,
            ha="center",
            va="center",
            fontsize=10.5,
            fontweight="bold",
            color=txt_col,
            family="monospace",
            zorder=7,
        )

    # Subtle binary stream labels
    ax.text(3.9, 7.2, "11100101", fontsize=8.5, color=DARK_BROWN, alpha=0.65, rotation=24, family="monospace")
    ax.text(4.0, 5.95, "01011010", fontsize=8.5, color=DARK_BROWN, alpha=0.65, rotation=7, family="monospace")
    ax.text(4.1, 3.6, "10100110", fontsize=8.5, color=DARK_BROWN, alpha=0.65, rotation=-20, family="monospace")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT_PATH, dpi=200, facecolor=BG_CREAM)
    plt.close(fig)
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
