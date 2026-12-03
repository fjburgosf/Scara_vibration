"""Figura de flujo de la metodologia: fases de la investigacion con sus materiales, metodos y productos."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rutas import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import *
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

FASES = [
    ("1  Platform and model",
     ["Parallel-SCARA\nfive-bar arm", "2 × JMC iHSV57 servos\n(STEP/DIR pulses)", "ESP32-S3\nmicrocontroller", "BNO055 IMU inside\nthe right distal link"],
     ["Servo model (1),\nfixed parameters", "Drive tuning frozen", "LED delay test, 240 fps"],
     "Model and delay τ"),
    ("2  Estimator and control",
     ["Firmware on the\nESP32-S3", "Servo model (1)"],
     ["7-state EKF\n(pulses + IMU)", "Damping law (2)", "Feedforward (3)", "Off, shadow and\nactive modes", "Watchdog; closed-loop\nsimulation"],
     "Firmware"),
    ("3  Verification",
     ["Phone camera, 60 fps", "20 mm square marker"],
     ["EKF in shadow mode\nvs video", "Feedforward gain pilot", "Gain α from taps"],
     "FF gain 1.0, α = 0.3"),
    ("4  Experiments",
     ["Square and transfer\npaths", "Payload 0 or 101 g"],
     ["2 × 2 × 2 factorial\n(FF, IMU, payload)", "2 tasks × 4 replicates\n(64 runs)", "16 randomized blocks", "Circles: A vs C\n(8 blocks)"],
     "IMU logs and videos"),
    ("5  Evaluation",
     ["Videos and IMU logs", "Python analysis\nscripts"],
     ["Marker tracking and\ngyro synchronization", "Contour, overshoot,\nsettling, static error,\nRP, vibration", "OLS with blocks, Holm", "Randomization and\nsign-flip tests"],
     "Effects and contrasts"),
]
COLS = ["#257de0", "#00b894", "#f2a600", "#f47230", "#7f63c9"]
FS = 6.0

fig = plt.figure(figsize=(17.5 * CM, 8.6 * CM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")
w, gap, x0 = 17.6, 2.6, 1.0


def lista(x, y, items, c, titulo):
    ax.text(x + 0.9, y, titulo, fontsize=6.6, fontweight="bold", color=c, va="top"); y -= 2.6
    for s in items:
        ax.text(x + 0.9, y, "· " + s.replace("\n", "\n   "), fontsize=FS, va="top", color=INK, linespacing=1.15)
        y -= 2.3 + 1.6 * s.count("\n")
    return y


for k, (tit, mat, met, prod) in enumerate(FASES):
    x = x0 + k * (w + gap); c = COLS[k]
    ax.add_patch(FancyBboxPatch((x, 7.5), w, 40.5, boxstyle="round,pad=0,rounding_size=1.2", fc="white", ec=c, lw=1.0))
    ax.add_patch(FancyBboxPatch((x, 43.0), w, 5.0, boxstyle="round,pad=0,rounding_size=1.2", fc=c, ec=c, lw=1.0))
    ax.text(x + w / 2, 45.5, tit, ha="center", va="center", color="white", fontsize=7.0, fontweight="bold")
    y = lista(x, 41.2, mat, c, "Materials")
    lista(x, y - 0.8, met, c, "Methods")
    ax.add_patch(FancyBboxPatch((x + 0.8, 8.4), w - 1.6, 4.0, boxstyle="round,pad=0,rounding_size=0.8", fc="#f3f3f3", ec="none"))
    ax.text(x + w / 2, 10.4, prod, ha="center", va="center", fontsize=6.3, color=INK, style="italic")
    if k < len(FASES) - 1:
        ax.add_patch(FancyArrowPatch((x + w + 0.3, 27.0), (x + w + gap - 0.3, 27.0), arrowstyle="-|>", mutation_scale=8, color=MUTED, lw=0.9))
ax.text(50, 3.6, "Output of each phase in the grey box. FF: feedforward; RP: position repeatability (ISO 9283).",
        ha="center", va="center", fontsize=6.3, color=MUTED)
fig.savefig(os.path.join(FIGS, "fig0_metodologia.png")); fig.savefig(os.path.join(FIGS, "fig0_metodologia.pdf"))
