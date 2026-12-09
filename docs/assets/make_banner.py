"""Draws the README banner (docs/assets/Lumaire_Banner.png) with Matplotlib.

The mark is the app's launcher icon: a teal TV frame on a stand.
Colors come from app/src/main/res/drawable/ic_launcher.xml and ui/theme/Color.kt.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parent / "Lumaire_Banner.png"

BG = "#07090D"
PANEL = "#101418"
TEAL = "#4FD1C5"
TEXT = "#F4F7F8"
MUTED = "#B8C4C8"

W, H = 16, 4
fig, ax = plt.subplots(figsize=(W, H))
fig.patch.set_facecolor(BG)
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

# Launcher icon, scaled: 108-unit viewport -> about 2.3 banner units.
s = 2.3 / 108
ox, oy = 1.0, 0.85


def rect(x, y, w, h, color):
    # Android vector y runs down; flip it.
    ax.add_patch(Rectangle((ox + x * s, oy + (108 - y - h) * s), w * s, h * s, fc=color, ec="none"))


rect(0, 0, 108, 108, PANEL)
rect(18, 23, 72, 54, TEAL)
rect(25, 30, 58, 40, PANEL)
rect(38, 84, 32, 6, TEAL)

ax.text(4.0, 2.35, "Lumaire", fontsize=62, fontweight="bold", color=TEXT, ha="left", va="center")
ax.text(4.05, 1.2, "An Android TV media client for the provider you already use",
        fontsize=21, color=MUTED, ha="left", va="center")

fig.savefig(OUT, dpi=100, facecolor=BG)
print("wrote", OUT)
