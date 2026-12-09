"""Diagram-as-code for the Lumaire system overview (Matplotlib).

Run:  python docs/assets/make_diagrams.py  ->  writes Lumaire_System_Overview.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent

INK = "#1b2f45"
MUTED = "#3f4c5e"
LINE = "#5b677a"
FILL = {
    "person": "#eaf3f6",
    "app": "#deeaf4",
    "data": "#dfefe4",
    "outside": "#f8e9cb",
}


def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.text(0.4, h - 0.5, title, fontsize=22, fontweight="bold", color=INK, ha="left", va="center")
    return fig, ax


def box(ax, x0, y0, x1, y1, title, body, kind, dashed=False):
    ax.add_patch(FancyBboxPatch(
        (x0, y0), x1 - x0, y1 - y0,
        boxstyle="round,pad=0,rounding_size=0.14",
        fc=FILL[kind], ec=INK, lw=2, ls=(0, (5, 3)) if dashed else "-", zorder=2))
    ax.text(x0 + 0.22, y1 - 0.22, title, fontsize=15, fontweight="bold", color=INK,
            ha="left", va="top", zorder=3)
    ax.text(x0 + 0.22, y1 - 0.68, body, fontsize=12, color=MUTED, ha="left", va="top",
            linespacing=1.35, zorder=3)


def arrow(ax, start, end, label=None, side="above", label_at=0.5, gap=0.12):
    """Draw an arrow; its label sits right against the line on the given side."""
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=20,
                                 lw=2.2, color=LINE, shrinkA=0, shrinkB=0, zorder=1))
    if label:
        lx = start[0] + (end[0] - start[0]) * label_at
        ly = start[1] + (end[1] - start[1]) * label_at
        dx, dy, ha, va = {
            "above": (0, gap, "center", "bottom"),
            "below": (0, -gap, "center", "top"),
            "right": (gap, 0, "left", "center"),
            "left": (-gap, 0, "right", "center"),
        }[side]
        ax.text(lx + dx, ly + dy, label, fontsize=12, color=INK, ha=ha, va=va,
                linespacing=1.25, zorder=4)


# Four columns, 3.4 wide with 2.0 gaps.
C1, C2, C3, C4 = (0.4, 3.8), (5.8, 9.2), (11.2, 14.6), (16.6, 20.0)


def system_overview():
    fig, ax = canvas(20.4, 9.6, "Lumaire system overview")

    top = (5.9, 8.1)      # row 1: y0, y1
    bottom = (1.4, 3.8)   # row 2: y0, y1

    viewer = (C1[0], top[0], C1[1], top[1])
    screens = (C2[0], top[0], C2[1], top[1])
    player = (C3[0], top[0], C3[1], top[1])
    provider = (C4[0], bottom[0], C4[1], top[1])
    discovery = (C1[0], bottom[0], C1[1], bottom[1])
    room = (C2[0], bottom[0], C2[1], bottom[1])
    sync = (C3[0], bottom[0], C3[1], bottom[1])

    box(ax, *viewer, "Viewer", "Uses a TV remote", "person")
    box(ax, *screens, "App screens", "Compose for TV: Home,\nSearch, Shows, Movies,\nMy List, Live TV, Settings", "app")
    box(ax, *player, "Player (Media3)", "Plays the stream and\ncan switch to a backup\naddress if it fails", "app")
    box(ax, *provider, "Your provider", "Not included.\n\nYou enter its address\nand your login in\nSettings. Lumaire talks\nto it through the\nXtream Codes API.", "outside", dashed=True)
    box(ax, *discovery, "IMDb data", "Genre and rating data,\nprepared by a script and\nbuilt into the app\n(personal use only)", "data")
    box(ax, *room, "Room database", "On the device: the\ncatalog, your watchlist,\nand watch progress", "data")
    box(ax, *sync, "Catalog sync", "Runs when you save your\nprovider in Settings, then\nevery 24 hours\n(WorkManager)", "app")

    r1 = 7.0
    r2 = 2.6
    arrow(ax, (viewer[2], r1), (screens[0], r1), "browses with\nthe remote")
    arrow(ax, (screens[2], r1), (player[0], r1), "plays a title")
    arrow(ax, (provider[0], r1), (player[2], r1), "streams\nthe video")
    arrow(ax, (provider[0], r2), (sync[2], r2), "sends movie\nand series\nlists")
    arrow(ax, (sync[0], r2), (room[2], r2), "saves the\ncatalog")
    arrow(ax, (discovery[2], r2), (room[0], r2), "adds genres\nfor Home rows")
    arrow(ax, (6.6, room[3]), (6.6, screens[1]), "shows the catalog,\nlists, and progress", side="right")
    arrow(ax, (12.0, player[1]), (9.0, room[3]), "saves watch\nprogress", side="right", label_at=0.4, gap=0.45)

    fig.savefig(OUT / "Lumaire_System_Overview.png", dpi=120, facecolor="white",
                bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)


if __name__ == "__main__":
    system_overview()
    print("wrote Lumaire_System_Overview.png")
