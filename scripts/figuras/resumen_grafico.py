"""Resumen grafico (graphical abstract) para Ingenieria e Investigacion.

La revista pide una imagen aparte de al menos 531 x 1328 px (alto x ancho). Se guarda a 2656 x 1062 px.
Si existe figures/foto_montaje.jpg, el primer panel muestra esa foto; si no, un esquema del mecanismo.
Las cifras del tercer panel salen de results/metricas_corrida.csv.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rutas import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import *
COL={"A":"#257de0","B":"#f47230","C":"#00b894","D":"#f2a600"}   # paleta propia del resumen grafico (sin cambios)
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch

df = pd.read_csv(os.path.join(RES, "metricas_corrida.csv")); df["ts1"] = df.ts1.clip(1 / 60)
sq = df[df.tarea == "Cuadrado"]
cont = {e: sq[sq.est == e].cont_rms.mean() for e in "ABCD"}
ts = {e: float(np.exp(np.log(sq[sq.est == e].ts1).mean())) for e in "ABCD"}

W, H = 13.28, 5.31                      # pulgadas; a 200 dpi da 2656 x 1062 px
fig = plt.figure(figsize=(W, H))
F = 1.6                                  # escala de letra frente a las figuras del articulo
AZUL, GRIS = COL["A"], "#555555"
LEY = r"Damping law" + "\n" + r"$\Delta q \propto -(\hat{\omega}-\dot{q}_{\mathrm{ref}})$"


def caja(ax, x, y, w, h, texto, fc, ec, fs=7.4, peso="normal", color=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.025", fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs * F, fontweight=peso, color=color,
            linespacing=1.35)


def flecha(ax, p, q, color=GRIS, lw=1.8):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, color=color, lw=lw, shrinkA=0, shrinkB=0))


# ---------- panel 1: robot ----------
a1 = fig.add_axes([0.012, 0.04, 0.25, 0.82])
foto = os.path.join(FIGS, "foto_montaje.jpg")
if os.path.exists(foto):
    import json
    img = plt.imread(foto); a1.imshow(img); a1.axis("off")
    # posicion de la IMU en la foto (pixeles), en figures/foto_montaje.json: {"imu_px": [x, y]}
    cfg = os.path.join(FIGS, "foto_montaje.json")
    if os.path.exists(cfg):
        x, y = json.load(open(cfg, encoding="utf8"))["imu_px"]
        a1.add_patch(Circle((x, y), img.shape[1] * 0.035, fc="none", ec=AZUL, lw=3, zorder=5))
        a1.annotate("IMU (BNO055)\ninside the\nright distal link", xy=(x + img.shape[1] * 0.03, y),
                    xytext=(img.shape[1] * 0.985, img.shape[0] * 0.53), ha="right", va="center",
                    fontsize=7 * F, color="white", fontweight="bold", linespacing=1.25,
                    bbox=dict(boxstyle="round,pad=0.35", fc=AZUL, ec="none"),
                    arrowprops=dict(arrowstyle="-|>", color=AZUL, lw=2.2, mutation_scale=16))
else:
    a1.set_aspect("equal")
    L1 = L4 = 120; L2 = L3 = 180; D = 150; E = np.array([75., 215.])

    def codo(base, Lp, Ld, E, s):
        d = np.hypot(*(E - base)); a = (Lp**2 - Ld**2 + d**2) / (2 * d); h = np.sqrt(Lp**2 - a**2); u = (E - base) / d
        return base + a * u + s * h * np.array([-u[1], u[0]])

    A1, A2 = np.array([0, 0.]), np.array([D, 0.]); B1 = codo(A1, L1, L2, E, +1); B2 = codo(A2, L4, L3, E, -1)
    a1.plot([-30, 180], [0, 0], color="#9a9a9a", lw=2)
    for p, q, lw, c in ((A1, B1, 7, "#555555"), (A2, B2, 7, "#555555"), (B1, E, 5, "#8a8a8a"), (B2, E, 5, "#8a8a8a")):
        a1.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=lw, solid_capstyle="round", zorder=3)
    for p in (A1, A2):
        a1.add_patch(Circle(p, 9, fc="white", ec=INK, lw=1.5, zorder=4))
    for p in (B1, B2):
        a1.add_patch(Circle(p, 6, fc="white", ec=INK, lw=1.3, zorder=4))
    a1.add_patch(Circle(E, 10, fc=INK, zorder=5))
    u = (B2 - E) / np.hypot(*(B2 - E)); I = E + 33.5 * u
    a1.add_patch(FancyBboxPatch((I[0] - 11, I[1] - 7), 22, 14, boxstyle="round,pad=1", fc=AZUL, ec="none", zorder=6))
    a1.annotate("one IMU\n(BNO055)", xy=I, xytext=(175, 275), fontsize=7.2 * F, ha="center", color=AZUL,
                fontweight="bold", arrowprops=dict(arrowstyle="-", color=AZUL, lw=1.4))
    a1.text(A1[0], -16, "servo 1", ha="center", va="top", fontsize=6.8 * F)
    a1.text(A2[0], -16, "servo 2", ha="center", va="top", fontsize=6.8 * F)
    a1.text(75, 70, "STEP/DIR\npulses only", ha="center", va="center", fontsize=6.8 * F, color=GRIS, style="italic")
    a1.set_xlim(-75, 245); a1.set_ylim(-70, 320); a1.axis("off")
fig.text(0.015, 0.93, "Five-bar robot, closed servo drives", fontsize=8 * F, fontweight="bold")

# ---------- panel 2: metodo ----------
a2 = fig.add_axes([0.285, 0.04, 0.38, 0.82]); a2.set_xlim(-0.03, 1.03); a2.set_ylim(0, 1); a2.axis("off")
fig.text(0.29, 0.93, "Damping through the pulse reference", fontsize=8 * F, fontweight="bold")
caja(a2, 0.00, 0.60, 0.27, 0.24, "IMU on distal link\n+ emitted pulses", "#eef4fc", AZUL)
caja(a2, 0.36, 0.60, 0.26, 0.24, "7-state EKF\n(joint rates)", "#eef4fc", AZUL, peso="bold")
caja(a2, 0.71, 0.60, 0.29, 0.24, LEY, "#e6f7f2", COL["C"], peso="bold")
caja(a2, 0.36, 0.14, 0.26, 0.24, "Feedforward\n(model inversion)", "#fdf0e8", COL["B"])
caja(a2, 0.71, 0.14, 0.29, 0.24, "Pulse reference\nto servo drives", "#f2f2f2", GRIS)
flecha(a2, (0.27, 0.72), (0.36, 0.72)); flecha(a2, (0.62, 0.72), (0.71, 0.72))
flecha(a2, (0.855, 0.60), (0.855, 0.38), COL["C"]); flecha(a2, (0.62, 0.26), (0.71, 0.26), COL["B"])
a2.text(0.135, 0.26, "64 runs, blocked\nfactorial design,\n60 fps video\nreference", ha="center", va="center",
        fontsize=6.6 * F, color=GRIS, linespacing=1.3)

# ---------- panel 3: resultados ----------
fig.text(0.695, 0.93, "Results, 100 mm square", fontsize=8 * F, fontweight="bold")
nom = {"A": "Baseline", "B": "FF", "C": "IMU", "D": "FF + IMU"}
for k, (dic, tit, fmt) in enumerate(((cont, "Contour error (mm)", "%.1f"), (ts, "Settling ±1 mm (s)", "%.2f"))):
    ax = fig.add_axes([0.70 + k * 0.155, 0.25, 0.13, 0.54])
    xs = np.arange(4)
    ax.bar(xs, [dic[e] for e in "ABCD"], color=[COL[e] for e in "ABCD"], width=0.72)
    for x, e in zip(xs, "ABCD"):
        ax.text(x, dic[e] * 1.03, fmt % dic[e], ha="center", va="bottom", fontsize=6.4 * F)
    ax.set_xticks(xs); ax.set_xticklabels([nom[e] for e in "ABCD"], rotation=35, ha="right", fontsize=6.4 * F)
    ax.set_ylim(0, max(dic.values()) * 1.22); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_title(tit, fontsize=7 * F, loc="left")
fig.text(0.70, 0.025, "IMU alone: −25 % contour error, −64 % settling time.\nBest result when combined with feedforward.",
         fontsize=6.4 * F, color=INK, linespacing=1.3)

fig.savefig(os.path.join(FIGS, "resumen_grafico.png"), dpi=200)
fig.savefig(os.path.join(FIGS, "resumen_grafico.pdf"))
print({e: (round(cont[e], 2), round(ts[e], 3)) for e in "ABCD"})
