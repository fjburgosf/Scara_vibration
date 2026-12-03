"""Rutas del repositorio (todo relativo a su carpeta raiz)."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "data", "raw")      # S5..S8/lecturas, marcador/, bitácoras y orden de corridas
RES = os.path.join(RAIZ, "results")            # salidas numéricas
CACHE = os.path.join(RES, "cache")             # intermedios pesados (no se versionan)
FIGS = os.path.join(RAIZ, "figures")
LIB = os.path.join(RAIZ, "scripts", "lib")      # modelo5b (modelo del robot), video_real (reconstruccion de video)
FIGLIB = os.path.join(RAIZ, "scripts", "figuras")
for p in (LIB, FIGLIB):
    if p not in sys.path: sys.path.insert(0, p)
for d in (RES, CACHE, FIGS): os.makedirs(d, exist_ok=True)
