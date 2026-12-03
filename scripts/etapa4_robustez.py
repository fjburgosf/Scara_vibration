"""Etapa 4: robustez de la etapa 3.
(a) Terminos FF x carga y FF x IMU x carga del modelo factorial (prueba directa de H2).
(b) Prueba de aleatorizacion exacta para los contrastes emparejados por bloque (cambio de signo, 2^8 = 256).
(c) Prueba de aleatorizacion por bloque para los efectos del modelo factorial: se permutan las cuatro estrategias
    dentro de cada bloque, como en el sorteo del DOE (Monte Carlo, 20000 permutaciones, semilla fija).
Salida: results/robustez.txt (stdout)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rutas import *
import numpy as np, pandas as pd, itertools
from scipy import stats

NPERM = 20000
SEMILLA = 20261204
df = pd.read_csv(os.path.join(RES, "metricas_corrida.csv"))
FR = 1 / 60.0
for c in ("ts1", "ts05"): df[c] = df[c].clip(lower=FR)
LOG = {"ts1", "ts05"}
MET = {"Cuadrado": ["cont_rms", "sobrepaso", "ts1", "ts05", "est_error", "vib24"],
       "Transferencia": ["sobrepaso", "ts1", "ts05", "est_error", "RP", "vib24"]}
PRINC = {"Cuadrado": ["cont_rms", "sobrepaso", "ts1", "est_error"],
         "Transferencia": ["sobrepaso", "ts1", "est_error", "RP"]}
TERMS = ["FF", "IMU", "carga", "FFxIMU", "FFxcarga", "IMUxcarga", "FFxIMUxcarga"]
EST = {"A": (0, 0), "B": (1, 0), "C": (0, 1), "D": (1, 1)}


def diseno(ses, ff, imu, carga):
    f = ff * 2.0 - 1; i = imu * 2.0 - 1; l = carga * 2.0 - 1
    return np.column_stack([np.ones_like(f), (ses == "S7").astype(float), f, i, l, f * i, f * l, i * l, f * i * l])


def tstats(A, y):
    b = np.linalg.lstsq(A, y, rcond=None)[0]; e = y - A @ b; dof = len(y) - A.shape[1]
    se = np.sqrt(np.diag(e @ e / dof * np.linalg.inv(A.T @ A)))
    return b, se, b / se, dof


def fmt(y, x):
    return "x%.2f" % np.exp(x) if y in LOG else "%+.3f" % x


rng = np.random.default_rng(SEMILLA)
for tarea, mets in MET.items():
    d = df[df.tarea == tarea].reset_index(drop=True)
    ses = d.ses.values; carga = (d.carga == "con").astype(float).values
    A0 = diseno(ses, d.FF.values.astype(float), d.IMU.values.astype(float), carga)
    # permutaciones dentro de bloque de la etiqueta de estrategia (la carga y la sesion son del bloque)
    grupos = [np.flatnonzero(d.bloque.values == b) for b in sorted(d.bloque.unique())]
    perms = []
    for _ in range(NPERM):
        idx = np.arange(len(d))
        for g in grupos: idx[g] = rng.permutation(g)
        perms.append(idx)
    print("\n================", tarea, "n=%d, bloques=%d, permutaciones=%d (semilla %d)" % (len(d), len(grupos), NPERM, SEMILLA))
    print("-- (a)+(c) modelo factorial: efecto [IC95] p_t | p_aleatorizacion")
    pr = {}
    for y in mets:
        v = d[y].values.astype(float); yy = np.log(v) if y in LOG else v
        b, se, t, dof = tstats(A0, yy); q = stats.t.ppf(0.975, dof)
        pt = 2 * stats.t.sf(np.abs(t), dof)
        # p de aleatorizacion: se permuta la estrategia dentro de bloque (FF e IMU viajan juntos)
        cnt = np.zeros(len(TERMS))
        for idx in perms:
            Ap = diseno(ses, d.FF.values[idx].astype(float), d.IMU.values[idx].astype(float), carga)
            cnt += np.abs(tstats(Ap, yy)[2][2:]) >= np.abs(t[2:]) - 1e-12
        prand = (cnt + 1) / (NPERM + 1)
        prand[TERMS.index("carga")] = np.nan   # la carga es del bloque: no se permuta, su p no es de aleatorizacion
        txt = []
        for k, nm in enumerate(TERMS):
            n = k + 2
            txt.append("%s %s [%s, %s] p=%.2g|%.2g" % (nm, fmt(y, 2 * b[n]), fmt(y, 2 * (b[n] - q * se[n])), fmt(y, 2 * (b[n] + q * se[n])), pt[n], prand[k]))
        pr[y] = dict(zip(TERMS, prand))
        print("%-10s " % y + " | ".join(txt))
    for fac in ("FF", "IMU"):
        ps = sorted([(y, pr[y][fac]) for y in PRINC[tarea]], key=lambda z: z[1]); k = len(ps)
        print("-- Holm sobre p de aleatorizacion (%s):" % fac,
              ", ".join("%s p=%.2g -> %s" % (y, pv, "sig" if pv < 0.05 / (k - i) else "ns") for i, (y, pv) in enumerate(ps)))
    print("-- (b) contrastes por bloque: media [IC95 t] p_t | p_exacta(cambio de signo, 256)")
    signos = np.array(list(itertools.product([-1, 1], repeat=8)))
    for y in mets:
        p = d.pivot_table(index="bloque", columns="est", values=y)
        if y in LOG: p = np.log(p)
        txt = []
        for a_, b_ in (("C", "A"), ("B", "A"), ("D", "B"), ("D", "C")):
            x = (p[a_] - p[b_]).dropna().values; m = x.mean()
            h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)); pt = stats.ttest_1samp(x, 0).pvalue
            pex = np.mean(np.abs((signos[:, :len(x)] * x).mean(1)) >= abs(m) - 1e-12)
            if y in LOG: txt.append("%s/%s x%.2f [%.2f,%.2f] p=%.2g|%.3g" % (a_, b_, np.exp(m), np.exp(m - h), np.exp(m + h), pt, pex))
            else: txt.append("%s-%s %+.3f [%+.3f,%+.3f] p=%.2g|%.3g" % (a_, b_, m, m - h, m + h, pt, pex))
        print("%-10s " % y + " | ".join(txt))
    # medias de B por carga (lectura de H2)
    g = d.groupby(["est", "carga"])
    print("-- medias por estrategia y carga (geometricas en tiempos):")
    for y in mets:
        if y in LOG: m = g[y].apply(lambda s: np.exp(np.log(s).mean()))
        else: m = g[y].mean()
        print("%-10s " % y + "  ".join("%s/%s %.3f" % (e, c, m[(e, c)]) for e in "ABCD" for c in ("sin", "con")))
print("\nNotas: con 8 bloques el p exacto minimo del cambio de signo es 2/256 = 0.0078. El efecto principal de la"
      " carga no tiene p de aleatorizacion (nan): la carga es constante dentro del bloque.")
# piso de resolucion: tiempos de asentamiento bajo un cuadro de video (1/60 s)
raw = pd.read_csv(os.path.join(RES, "metricas_corrida.csv"))
for t in ("Cuadrado", "Transferencia"):
    x = raw[raw.tarea == t]
    for c in ("ts1", "ts05"):
        n = (x[c] <= FR + 1e-9).groupby([x.est, x.carga]).sum()
        print("corridas bajo 1 cuadro, %s %s:" % (t, c), {"%s/%s" % k: int(v) for k, v in n.items() if v})
