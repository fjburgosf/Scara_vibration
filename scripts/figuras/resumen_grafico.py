"""Graphical abstract.

Saved at 2656 x 1062 px (width x height) and as PDF.
If figures/foto_montaje.jpg exists, the first panel shows that photo; otherwise, a sketch of the mechanism.
The values in the third panel are computed from results/metricas_corrida.csv.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rutas import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import *
import json
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch

df = pd.read_csv(os.path.join(RES, "metricas_corrida.csv")); df["ts1"] = df.ts1.clip(1 / 60)
sq = df[df.tarea == "Cuadrado"]
cont = {e: sq[sq.est == e].cont_rms.mean() for e in "ABCD"}
ts = {e: float(np.exp(np.log(sq[sq.est == e].ts1).mean())) for e in "ABCD"}

W, H = 13.28, 5.31                      # inches; 2656 x 1062 px at 200 dpi
fig = plt.figure(figsize=(W, H))
F = 1.6                                  # font scale relative to the article figures
LEY = r"Damping law" + "\n" + r"$\Delta q \propto -(\hat{\omega}-\dot{q}_{\mathrm{ref}})$"


def caja(ax, x, y, w, h, texto, fs=6.6, peso="normal", gris=False):
    ax.add_patch(Rectangle((x, y), w, h, fc="#eeeeee" if gris else "white", ec="black", lw=1.2))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs * F, fontweight=peso, color=INK,
            linespacing=1.35)


def flecha(ax, p, q):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=15, color="black", lw=1.3, shrinkA=0, shrinkB=0))


# ---------- panel 1: robot ----------
a1 = fig.add_axes([0.012, 0.04, 0.25, 0.82])
foto = os.path.join(FIGS, "foto_montaje.jpg")
if os.path.exists(foto):
    Y0 = 180                             # same crop as Fig. 2a
    img = plt.imread(foto)[Y0:]; a1.imshow(img); a1.axis("off")
    # IMU position in the photo (pixels), from figures/foto_montaje.json: {"imu_px": [x, y]}
    cfg = os.path.join(FIGS, "foto_montaje.json")
    if os.path.exists(cfg):
        x, y = json.load(open(cfg, encoding="utf8"))["imu_px"]; y -= Y0
        a1.add_patch(Circle((x, y), 48, fc="none", ec="black", lw=2.0, zorder=5))
        a1.annotate("BNO055 IMU\n(inside the right\ndistal link)", xy=(x + 40, y - 25), xytext=(x + 330, y - 230),
                    ha="center", va="center", fontsize=6.8 * F, color=INK, linespacing=1.25,
                    bbox=dict(boxstyle="square,pad=0.3", fc="white", ec="black", lw=1.0),
                    arrowprops=dict(arrowstyle="-", color="black", lw=1.4, shrinkA=0, shrinkB=0), zorder=6)
else:
    a1.set_aspect("equal")
    L1 = L4 = 120; L2 = L3 = 180; D = 150; E = np.array([75., 215.])

    def codo(base, Lp, Ld, E, s):
        d = np.hypot(*(E - base)); a = (Lp**2 - Ld**2 + d**2) / (2 * d); h = np.sqrt(Lp**2 - a**2); u = (E - base) / d
        return base + a * u + s * h * np.array([-u[1], u[0]])

    A1, A2 = np.array([0, 0.]), np.array([D, 0.]); B1 = codo(A1, L1, L2, E, +1); B2 = codo(A2, L4, L3, E, -1)
    a1.plot([-30, 180], [0, 0], color="#9a9a9a", lw=2)
    for p, q, lw, c in ((A1, B1, 7, "#555555"), (A2, B2, 7, "#555555"), (B1, E, 5, "#888888"), (B2, E, 5, "#888888")):
        a1.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=lw, solid_capstyle="round", zorder=3)
    for p in (A1, A2):
        a1.add_patch(Circle(p, 9, fc="white", ec=INK, lw=1.5, zorder=4))
    for p in (B1, B2):
        a1.add_patch(Circle(p, 6, fc="white", ec=INK, lw=1.3, zorder=4))
    a1.add_patch(Circle(E, 10, fc=INK, zorder=5))
    u = (B2 - E) / np.hypot(*(B2 - E)); I = E + 33.5 * u
    a1.add_patch(Rectangle((I[0] - 11, I[1] - 7), 22, 14, fc="black", ec="none", zorder=6))
    a1.annotate("BNO055 IMU", xy=I, xytext=(175, 275), fontsize=7.2 * F, ha="center", color=INK,
                arrowprops=dict(arrowstyle="-", color="black", lw=1.2))
    a1.text(A1[0], -16, "servo 1", ha="center", va="top", fontsize=6.8 * F)
    a1.text(A2[0], -16, "servo 2", ha="center", va="top", fontsize=6.8 * F)
    a1.text(75, 70, "STEP/DIR\npulses only", ha="center", va="center", fontsize=6.8 * F, color=MUTED, style="italic")
    a1.set_xlim(-75, 245); a1.set_ylim(-70, 320); a1.axis("off")
fig.text(0.015, 0.93, "Five-bar robot with closed servo drives", fontsize=8 * F)

# ---------- panel 2: method ----------
a2 = fig.add_axes([0.285, 0.04, 0.38, 0.82]); a2.set_xlim(-0.03, 1.03); a2.set_ylim(0, 1); a2.axis("off")
fig.text(0.29, 0.93, "Damping through the pulse reference", fontsize=8 * F)
caja(a2, 0.00, 0.60, 0.27, 0.24, "IMU on distal link\n+ emitted pulses")
caja(a2, 0.36, 0.60, 0.26, 0.24, "7-state EKF\n(joint rates)")
caja(a2, 0.71, 0.60, 0.29, 0.24, LEY)
caja(a2, 0.36, 0.14, 0.26, 0.24, "Feedforward\n(model inversion)")
caja(a2, 0.71, 0.14, 0.29, 0.24, "Pulse reference\nto servo drives", gris=True)
flecha(a2, (0.27, 0.72), (0.36, 0.72)); flecha(a2, (0.62, 0.72), (0.71, 0.72))
flecha(a2, (0.855, 0.60), (0.855, 0.38)); flecha(a2, (0.62, 0.26), (0.71, 0.26))
a2.text(0.135, 0.26, "64 runs, blocked\nfactorial design,\n60 fps video\nreference", ha="center", va="center",
        fontsize=6.6 * F, color=MUTED, linespacing=1.3)

# ---------- panel 3: results ----------
fig.text(0.695, 0.93, "Results, 100 mm square", fontsize=8 * F)
nom = {"A": "Baseline", "B": "FF", "C": "IMU", "D": "FF + IMU"}
for k, (dic, tit, fmt) in enumerate(((cont, "Contour error (mm)", "%.1f"), (ts, "Settling ±1 mm (s)", "%.2f"))):
    ax = fig.add_axes([0.70 + k * 0.155, 0.25, 0.13, 0.54])
    xs = np.arange(4)
    ax.bar(xs, [dic[e] for e in "ABCD"], color=[COL[e] for e in "ABCD"], width=0.65, edgecolor="black", lw=0.6)
    for x, e in zip(xs, "ABCD"):
        ax.text(x, dic[e] * 1.03, fmt % dic[e], ha="center", va="bottom", fontsize=6.4 * F)
    ax.set_xticks(xs); ax.set_xticklabels([nom[e] for e in "ABCD"], rotation=35, ha="right", fontsize=6.4 * F)
    ax.set_ylim(0, max(dic.values()) * 1.22); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.text(0, 1.02, tit, transform=ax.transAxes, fontsize=7 * F, ha="left", va="bottom")
fig.text(0.70, 0.025, "IMU alone: −25 % contour error, −64 % settling time.\nBest result when combined with feedforward.",
         fontsize=6.4 * F, color=INK, linespacing=1.3)

fig.savefig(os.path.join(FIGS, "resumen_grafico.png"), dpi=200)
fig.savefig(os.path.join(FIGS, "resumen_grafico.pdf"))
print({e: (round(cont[e], 2), round(ts[e], 3)) for e in "ABCD"})
