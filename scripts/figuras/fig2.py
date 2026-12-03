"""Diagrama de bloques del estimador y los controladores (Fig. 3).
Estilo de diagrama de ingenieria: lineas negras, esquinas rectas, sin rellenos de color, senales sobre las flechas."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rutas import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import *
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

LW = 0.7; FS = 6.4
fig = plt.figure(figsize=(17.5 * CM, 7.0 * CM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 40); ax.axis("off")


def caja(x, y, w, h, titulo, sub="", ls="-"):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec="black", lw=LW, ls=ls))
    if sub:
        ax.text(x + w / 2, y + h / 2 + 1.3, titulo, ha="center", va="center", fontsize=6.8, fontweight="bold")
        ax.text(x + w / 2, y + h / 2 - 1.5, sub, ha="center", va="center", fontsize=FS, linespacing=1.2)
    else:
        ax.text(x + w / 2, y + h / 2, titulo, ha="center", va="center", fontsize=6.8, fontweight="bold")


def linea(pts, flecha=True, ls="-"):
    xs, ys = zip(*pts)
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color="black", lw=LW, ls=ls, solid_capstyle="butt")
    p, q = pts[-2], pts[-1]
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>" if flecha else "-", color="black", lw=LW, ls=ls,
                                                    mutation_scale=7, shrinkA=0, shrinkB=0))


def rotulo(x, y, s, ha="center", va="bottom"):
    ax.text(x, y, s, ha=ha, va=va, fontsize=FS)


# recuadros de agrupacion
ax.add_patch(Rectangle((0.6, 1.0), 60.0, 34.0, fc="none", ec="black", lw=LW, ls=(0, (4, 2))))
ax.text(1.6, 33.6, "ESP32-S3 firmware", fontsize=FS, style="italic", va="top")
ax.add_patch(Rectangle((62.6, 1.0), 36.8, 34.0, fc="none", ec="black", lw=LW, ls=(0, (4, 2))))
ax.text(63.6, 33.6, "Robot", fontsize=FS, style="italic", va="top")

# fila superior: referencia
caja(2.5, 21, 10.5, 8, "Planner", "Cartesian path\n→ joint plan")
caja(18.5, 21, 14.0, 8, "Feedforward", "Eq. (3)\n(B, D)")
ax.add_patch(Circle((37.5, 25), 1.6, fc="white", ec="black", lw=LW)); ax.text(37.5, 25, "+", ha="center", va="center", fontsize=7)
caja(43.0, 21, 13.0, 8, "Pulse generator", "STEP/DIR")
caja(67.0, 21, 13.5, 8, "iHSV57 servos", "internal position\nand velocity loops")
caja(85.0, 21, 12.5, 8, "Five-bar", "mechanism")
# fila inferior: estimacion y amortiguamiento
caja(18.5, 5, 14.0, 8, "Damping law", "Eq. (2)\n(C, D)")
caja(42.0, 5, 13.0, 8, "EKF", "seven states")
caja(72.5, 5, 12.5, 8, "BNO055 IMU", "right distal link")

# senales de la fila superior
linea([(13.0, 25), (18.5, 25)]); rotulo(15.75, 25.4, "$q_{plan}$")
linea([(32.5, 25), (35.9, 25)])
linea([(39.1, 25), (43.0, 25)]); rotulo(41.0, 25.4, "$q_c$")
linea([(56.0, 25), (67.0, 25)]); rotulo(58.3, 25.4, "pulses")
linea([(80.5, 25), (85.0, 25)]); rotulo(82.75, 25.4, "$q$")
# referencia de velocidad al amortiguamiento
linea([(7.75, 21), (7.75, 9), (18.5, 9)]); rotulo(13.1, 9.4, "$\\dot{q}_{ref}$")
# movimiento del eslabon a la IMU y medicion al EKF
linea([(91.25, 21), (91.25, 9), (85.0, 9)]); rotulo(91.75, 15, "link\nmotion", ha="left", va="center")
linea([(72.5, 9), (55.0, 9)]); rotulo(67.6, 9.4, "$g_z, a_x, a_y$")
# angulo emitido al EKF (con retardo tau dentro del filtro)
linea([(41.0, 25), (41.0, 17), (48.5, 17), (48.5, 13)]); ax.plot([41.0], [25], "o", color="black", ms=2.2); rotulo(49.0, 15.0, "$q_c(t-\\tau)$", ha="left", va="center")
# estimacion al amortiguamiento y correccion al sumador
linea([(42.0, 9), (32.5, 9)]); rotulo(37.25, 9.4, "$\\hat{\\omega}$")
linea([(25.5, 13), (25.5, 17.5), (37.5, 17.5), (37.5, 23.4)]); rotulo(31.5, 17.9, "$\\Delta q$")
# referencia independiente
ax.add_patch(Rectangle((84.0, 36.2), 15.4, 3.2, fc="white", ec="black", lw=LW, ls=(0, (4, 2))))
ax.text(91.7, 37.8, "60 fps video (evaluation)", ha="center", va="center", fontsize=FS)
linea([(91.25, 29), (91.25, 36.2)], ls=(0, (4, 2)))
fig.savefig(os.path.join(FIGS, "fig2_arquitectura.png")); fig.savefig(os.path.join(FIGS, "fig2_arquitectura.pdf"))
