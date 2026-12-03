"""Etapa 5: analisis con la estructura de bloques del sorteo y con la censura de los tiempos de asentamiento.

(a) Modelo factorial con un efecto fijo por bloque (16 bloques: 8 por tarea) en lugar del efecto de sesion. Las cuatro
    estrategias se sortearon dentro de cada bloque, y la carga es constante dentro del bloque, asi que el efecto
    principal de la carga queda absorbido; FF, IMU y sus interacciones con la carga siguen estimables.
(b) p de aleatorizacion para ese modelo: se permutan las estrategias dentro de cada bloque (20000, semilla fija), y
    Holm sobre esas p para las cuatro metricas principales de cada tarea.
(c) Censura: los asentamientos menores que un cuadro de video (1/60 s) no se miden; se cuenta, por estrategia y carga,
    cuantas corridas quedaron en ese piso. Para las metricas con censura se repite (a)-(b) sobre rangos (los empates
    del piso reciben el mismo rango), que no supone ningun valor por debajo del piso.
Salida: results/bloques_censura.txt (stdout) y results/bloques_censura.json.
"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rutas import *
import numpy as np, pandas as pd
from scipy import stats

NPERM = 20000
SEMILLA = 20261205
FR = 1 / 60.0
df = pd.read_csv(os.path.join(RES, "metricas_corrida.csv"))
LOG = {"ts1", "ts05"}
MET = {"Cuadrado": ["cont_rms", "sobrepaso", "ts1", "est_error"],
       "Transferencia": ["sobrepaso", "ts1", "ts05", "est_error", "RP"]}
PRINC = {"Cuadrado": ["cont_rms", "sobrepaso", "ts1", "est_error"],
         "Transferencia": ["sobrepaso", "ts1", "est_error", "RP"]}
TERMS = ["FF", "IMU", "FFxIMU", "FFxcarga", "IMUxcarga", "FFxIMUxcarga"]


def diseno(bloq, ff, imu, carga):
    f = ff * 2.0 - 1; i = imu * 2.0 - 1; l = carga * 2.0 - 1
    B = (bloq[:, None] == np.unique(bloq)[None, :]).astype(float)
    return np.column_stack([B, f, i, f * i, f * l, i * l, f * i * l]), B.shape[1]


def ajuste(A, y):
    b = np.linalg.lstsq(A, y, rcond=None)[0]; e = y - A @ b; dof = len(y) - np.linalg.matrix_rank(A)
    se = np.sqrt(np.diag(e @ e / dof * np.linalg.pinv(A.T @ A)))
    return b, se, dof


def analizar(d, y, transformar, rng_seed):
    v = d[y].values.astype(float); ok = np.isfinite(v); d = d[ok].reset_index(drop=True); v = v[ok]
    yy = transformar(v)
    bloq = d.bloque.values; carga = (d.carga == "con").astype(float).values
    A, nb = diseno(bloq, d.FF.values.astype(float), d.IMU.values.astype(float), carga)
    b, se, dof = ajuste(A, yy); t = b[nb:] / se[nb:]; q = stats.t.ppf(0.975, dof)
    rng = np.random.default_rng(rng_seed); grupos = [np.flatnonzero(bloq == k) for k in np.unique(bloq)]
    cnt = np.zeros(len(TERMS))
    for _ in range(NPERM):
        idx = np.arange(len(d))
        for g in grupos: idx[g] = rng.permutation(g)
        Ap, _ = diseno(bloq, d.FF.values[idx].astype(float), d.IMU.values[idx].astype(float), carga)
        bp, sep, _ = ajuste(Ap, yy)
        cnt += np.abs(bp[nb:] / sep[nb:]) >= np.abs(t) - 1e-12
    prand = (cnt + 1) / (NPERM + 1)
    out = {}
    for k, nm in enumerate(TERMS):
        n = nb + k
        out[nm] = dict(efecto=2 * b[n], ic=[2 * (b[n] - q * se[n]), 2 * (b[n] + q * se[n])],
                       p_t=float(2 * stats.t.sf(abs(t[k]), dof)), p_rand=float(prand[k]))
    return out, len(d), len(grupos), dof


def fmt(y, x, log):
    return "x%.2f" % np.exp(x) if log else "%+.2f" % x


res = {}
for tarea, mets in MET.items():
    d = df[df.tarea == tarea].reset_index(drop=True).copy()
    for c in ("ts1", "ts05"): d[c + "_raw"] = d[c]; d[c] = d[c].clip(lower=FR)
    print("\n================", tarea)
    print("-- (c) corridas en el piso de un cuadro (asentamiento <= 1/60 s), por estrategia y carga")
    for c in ("ts1", "ts05"):
        tab = d.assign(piso=d[c + "_raw"] <= FR + 1e-9).pivot_table(index="est", columns="carga", values="piso", aggfunc="sum")
        tot = d.pivot_table(index="est", columns="carga", values="piso" if False else c, aggfunc="count")
        print("  %s: " % c + "; ".join("%s %s" % (e, ", ".join("%s %d/%d" % (cg, tab.loc[e, cg], tot.loc[e, cg]) for cg in tab.columns)) for e in tab.index))
        res.setdefault(tarea, {})["piso_" + c] = {e: {cg: [int(tab.loc[e, cg]), int(tot.loc[e, cg])] for cg in tab.columns} for e in tab.index}
    print("-- (a)+(b) modelo con efecto fijo de bloque: efecto [IC95] p_t | p_aleatorizacion")
    pr = {}
    for j, y in enumerate(mets):
        log = y in LOG
        R, n, nbq, dof = analizar(d, y, np.log if log else (lambda v: v), SEMILLA + j)
        pr[y] = R; res[tarea][y] = dict(n=n, bloques=nbq, dof=dof, efectos=R)
        print("%-10s n=%d bloques=%d gl=%d | " % (y, n, nbq, dof) + " | ".join(
            "%s %s [%s, %s] p=%.2g|%.2g" % (nm, fmt(y, R[nm]["efecto"], log), fmt(y, R[nm]["ic"][0], log), fmt(y, R[nm]["ic"][1], log),
                                            R[nm]["p_t"], R[nm]["p_rand"]) for nm in TERMS))
        if log:   # misma prueba sobre rangos (sin suponer valores bajo el piso)
            Rr, *_ = analizar(d, y, lambda v: stats.rankdata(v), SEMILLA + 100 + j)
            res[tarea][y]["rangos"] = {nm: dict(p_rand=Rr[nm]["p_rand"]) for nm in TERMS}
            print("%-10s rangos: " % "" + " | ".join("%s p_rand=%.2g" % (nm, Rr[nm]["p_rand"]) for nm in TERMS))
    for fac in ("FF", "IMU"):
        ps = sorted([(y, pr[y][fac]["p_rand"]) for y in PRINC[tarea]], key=lambda z: z[1]); k = len(ps)
        sig = {}
        for i, (y, pv) in enumerate(ps):
            ok = pv < 0.05 / (k - i) and (i == 0 or all(sig.values()))
            sig[y] = bool(ok)
        res[tarea]["holm_" + fac] = sig
        print("-- Holm sobre p de aleatorizacion (%s): " % fac + ", ".join("%s p=%.2g -> %s" % (y, pv, "sig" if sig[y] else "ns") for y, pv in ps))
json.dump(res, open(os.path.join(RES, "bloques_censura.json"), "w"), indent=1, default=lambda o: o.item())
