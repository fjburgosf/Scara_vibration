"""Figura de flujo de la metodologia: fases de la investigacion con sus metodos principales y su producto.
Estilo de diagrama de ingenieria: lineas negras, esquinas rectas, sin rellenos de color."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rutas import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import *
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

FASES = [
    ("1. Platform and model",
     ["Five-bar arm, iHSV57\nservos, ESP32-S3, BNO055", "Servo model (1), fixed", "LED delay test, 240 fps"],
     "Delay τ = 25.7 ms"),
    ("2. Estimation and control",
     ["Seven-state EKF", "Damping law (2)", "Feedforward (3)", "Off, shadow and\nactive modes"],
     "Firmware"),
    ("3. Verification",
     ["EKF in shadow mode\nagainst video (7 runs)", "Feedforward gain pilot", "Tap tests, α = 0–0.3"],
     "FF gain 1.0, α = 0.3"),
    ("4. Experiments",
     ["2 × 2 × 2 factorial", "Square and transfer", "64 runs in 16 blocks", "Circles, A vs C"],
     "IMU logs, 60 fps video"),
    ("5. Evaluation",
     ["Marker tracking", "Gyro synchronization", "Contour, settling,\novershoot, RP", "Block models, Holm"],
     "Effects and contrasts"),
]
LW = 0.7; FS = 6.4; LH = 1.75; GAP = 2.7
fig = plt.figure(figsize=(17.5 * CM, 5.4 * CM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 31); ax.axis("off")
w, gap, x0, y0, h = 17.5, 2.95, 0.5, 1.0, 29.0
for k, (tit, met, prod) in enumerate(FASES):
    x = x0 + k * (w + gap)
    ax.add_patch(Rectangle((x, y0), w, h, fc="white", ec="black", lw=LW))
    ax.plot([x, x + w], [y0 + h - 5.0] * 2, color="black", lw=LW)
    ax.plot([x, x + w], [y0 + 5.0] * 2, color="black", lw=LW)
    ax.text(x + w / 2, y0 + h - 2.5, tit, ha="center", va="center", fontsize=6.7, fontweight="bold", color="black")
    alto = sum(LH * (1 + m.count("\n")) for m in met) + GAP * (len(met) - 1)
    y = y0 + h / 2 + alto / 2
    for m in met:
        n = 1 + m.count("\n")
        ax.text(x + w / 2, y - n * LH / 2, m, ha="center", va="center", fontsize=FS, color="black", linespacing=1.25)
        y -= n * LH + GAP
    ax.text(x + w / 2, y0 + 2.5, prod, ha="center", va="center", fontsize=FS, style="italic", color="black")
    if k < len(FASES) - 1:
        ax.annotate("", xy=(x + w + gap - 0.15, y0 + h / 2), xytext=(x + w + 0.15, y0 + h / 2),
                    arrowprops=dict(arrowstyle="-|>", color="black", lw=LW, mutation_scale=7, shrinkA=0, shrinkB=0))
fig.savefig(os.path.join(FIGS, "fig0_metodologia.png")); fig.savefig(os.path.join(FIGS, "fig0_metodologia.pdf"))
