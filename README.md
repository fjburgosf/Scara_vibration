# Active vibration suppression in a parallel-SCARA robot with a single IMU

**Single-IMU State Estimation and Reference-Level Active Damping for a Pulse-Commanded Parallel-SCARA Robot**

Datos crudos, scripts de análisis, resultados, figuras y firmware del artículo sobre la supresión activa de
vibraciones en la etapa X-Y (mecanismo de cinco barras) de un robot SCARA paralelo con servomotores integrados
STEP/DIR, usando una sola IMU (BNO055) en el eslabón distal derecho, un EKF de 7 estados y una ley de inyección de
amortiguamiento que corrige la referencia de pulsos.

Autores del artículo: Luna Valentina Niebles Gil, Isaias Lazaro Charry, Roiman Armando Cardenas Rosado y Francisco
Javier Burgos Flórez (Universidad Nacional de Colombia, Sede La Paz).

*English summary: raw logs (sessions S5–S8), marker tracks, the run table (`data/runs.csv`), the exclusion log, the
ESP32-S3 firmware and the acquisition app used in the experiments, and all analysis scripts. `python scripts/run_all.py`
regenerates every number, table and figure of the article from the raw data (about 3 min). The repository is
self-contained: the robot model and the video reconstruction live in `scripts/lib/`.*

## Qué se probó

Un EKF de 7 estados (ángulos, velocidades, dos pares de perturbación y sesgo del giróscopo) con la BNO055 del distal
derecho, y una ley de inyección de amortiguamiento que corrige la referencia de pulsos de los servos iHSV57:
Δq = −K⁻¹·D·zona(ω̂ − q̇_ref), D = 2α√(K·M(q)), α = 0,3, zona muerta 1 °/s, recorte ±1°, lavado 1 s.
Los parámetros del modelo del servo (K, B, f_f, τ) se identificaron antes en el mismo robot y quedaron fijos en el
firmware 1.4.1.

Diseño: prealimentación (FF) × corrección con IMU × carga (0 / 101 g) × tarea (cuadrado 200/2000, transferencia X-Y
(0,180)↔(150,250) a 100/1000), n = 4, 64 corridas en 16 bloques aleatorizados (semilla 20261202). Estrategias:
A base, B FF, C IMU, D FF + IMU. Referencia independiente: video a 60 fps de un marcador de 20 mm.

| Resultado principal | Valor |
|---|---|
| EKF frente a video (S5, sombra) | 2,5–3,5 mm RMS (solo pulsos: 3,5–7,9 mm) |
| Velocidad articular del EKF frente a video | 2,5–7,7 °/s RMS, r ≥ 0,977 (pulsos con retardo τ: 11,3–29,7 °/s) |
| Latencia pulso → movimiento (LED, 240 fps) | motor 1 29,8 ms, motor 2 22,9 ms (τ del modelo 25,7 ms) |
| IMU sola, cuadrado | contorno −1,59 mm (−25 %), asentamiento ±1 mm ×0,36 |
| IMU sola, transferencia | asentamiento ±1 mm ×0,57; sobrepaso +0,35 mm |
| IMU sobre FF (D frente a B), cuadrado | contorno −0,51 mm (p = 0,004), asentamiento ×0,46 |
| IMU sobre FF, transferencia | asentamiento ±0,5 mm ×2,56 (peor) |
| Interacción IMU × carga | asentamiento ×0,88 (cuadrado), ×0,67 (transferencia, no interpretada: piso de un cuadro de video) |

## Estructura

```
├── README.md
├── requirements.txt           ← versiones de las librerías con que se probó
├── data/
│   ├── runs.csv               ← una fila por corrida analizada (80): sesión, bloque, tarea, estrategia, FF, IMU, carga, carpeta, video, sincronía
│   ├── exclusions.csv         ← exclusiones con motivo y acción
│   └── raw/
│       ├── S5/lecturas/       ← verificación: EKF en sombra, piloto de FF, golpes con rampa de α
│       ├── S6/lecturas/       ← diseño factorial, bloques 1–8
│       ├── S7/lecturas/       ← diseño factorial, bloques 9–16 (+ calibraciones de 18 puntos)
│       ├── S8/lecturas/       ← círculos A/C y latencia
│       ├── marcador/          ← posición del marcador cuadro a cuadro, un CSV por video
│       ├── orden_doe.csv · orden_s8.csv   ← orden aleatorizado de las corridas
│       └── bitacora_S5.xlsx … bitacora_S8.xlsx
├── adquisicion/
│   ├── firmware_1.4.1/        ← firmware de la ESP32-S3 con que se tomaron los datos
│   └── R5B_Lab_0.4.1/         ← aplicación de escritorio de adquisición (genera imu.csv, telemetria.csv, info.json)
├── scripts/                   ← análisis (tabla abajo)
│   ├── lib/                   ← modelo del robot (modelo5b.py) y reconstrucción de video (video_real.py)
│   ├── figuras/               ← figuras 1–7 (fig0.py = Fig. 1, flujo de la metodología) y resumen gráfico
│   └── video_tracking/        ← seguimiento del marcador en los .mp4 (paso previo, opcional)
├── results/                   ← salidas numéricas y registros (results/cache/ no se versiona)
└── figures/                   ← figuras 1–7 (PNG a 300 dpi y PDF), resumen gráfico y foto del montaje
```

Cada carpeta de corrida tiene `imu.csv` (IMU, EKF y Δq a 100 Hz), `telemetria.csv` y `info.json` (configuración:
FF, corrección, α, carga). Los videos (.mp4, unos 18 GB) no están en el repositorio por su tamaño y se pueden pedir
al autor de correspondencia; `data/raw/marcador/` tiene todo lo que el análisis usa de ellos.

## Cómo correrlo

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python scripts/run_all.py       # unos 3 min. Después de una corrida completa se puede retomar con --desde N
```

Todas las rutas son relativas a la raíz del repositorio (`scripts/rutas.py`). Con las versiones de
`requirements.txt`, la corrida completa reproduce las tablas del artículo; con otras versiones de las librerías las
métricas por corrida difieren en menos de 1e-7 mm y las salidas estadísticas salen iguales.

| Paso | Script | Qué hace | Salida en `results/` |
|---|---|---|---|
| 1 | `s5_ekf_video.py` | S5: error de posición y de velocidad articular del EKF (sombra) y de los pulsos frente al video | `s5_ekf_video.json`, `s5_velocidad_video.json`, `.log` |
| 2 | `etapa1_sincronia_pose.py` | Rectifica cada video, sincroniza cada corrida (giro del distal en video ↔ gz) y ajusta la pose de la cámara | `sincronia.json`, `sincronia_y_pose.log` |
| 3 | `etapa2_metricas.py` | Métricas por corrida: contorno, sobrepaso, asentamiento ±1 / ±0,5 mm, error estático, RP, vibración 2–4 Hz, saturación | `metricas_corrida.csv`, `metricas.json` |
| 4 | `etapa3_estadistica.py` | Modelo factorial por tarea con efecto de sesión (análisis previo, se conserva como referencia), contrastes emparejados por bloque (C − A, D − B), Holm, círculos | `resultados_estadistica.txt` |
| 5 | `etapa4_robustez.py` | Término FF × carga, pruebas de aleatorización dentro de bloque (20 000) y de cambio de signo exactas, corridas bajo un cuadro de video | `robustez.txt` |
| 6 | `etapa5_bloques_censura.py` | Análisis principal del artículo (Tabla 2): modelo con efecto fijo por bloque (8 por tarea) y FF × IMU × carga, pruebas de aleatorización dentro de bloque con Holm, corridas en el piso de un cuadro y pruebas sobre rangos | `bloques_censura.txt`, `.json` |
| 7–13 | `figuras/fig0.py` … `fig6.py` | Figuras del artículo (fig0 = Fig. 1, fig1 … fig6 = Fig. 2 … 7) | `figures/` |

`figuras/resumen_grafico.py` genera el resumen gráfico (`figures/resumen_grafico.png`, 2656 × 1062 px) a partir de
`results/metricas_corrida.csv` y de la foto `figures/foto_montaje.jpg`; la posición de la IMU, que va dentro del
eslabón distal derecho, se marca con las coordenadas de `figures/foto_montaje.json`.

`orden_doe.py` y `orden_s8.py` generan el orden aleatorizado de las corridas (ya incluido en `data/raw`).

### Seguimiento del marcador desde los videos (opcional)

`scripts/video_tracking/` convierte cada video (60 fps) en un CSV con la posición del marcador de 20 mm cuadro a
cuadro (centro y cuatro esquinas con refinamiento subpíxel). Requiere `numpy` y `opencv-python`:

```bash
pip install numpy opencv-python
python scripts/video_tracking/seguir_todos.py <carpeta_con_S5…S8/Videos> --procesos 3
```

En Windows, `ejecutar.bat` crea el entorno, instala las dependencias y corre todo (arrastrar la carpeta de videos
sobre el archivo).

## Diccionario de `data/runs.csv`

| Columna | Significado |
|---|---|
| `sesion` | S6, S7 (diseño factorial) o S8 (círculos) |
| `corrida`, `bloque` | Número de corrida y bloque según el orden aleatorizado |
| `tarea` | Cuadrado, Transferencia o Circulo; `circulo` = velocidad/aceleración del círculo |
| `estrategia` | A base · B FF · C IMU · D FF + IMU; `FF`, `IMU` = 0/1 |
| `carga` | `sin` (0 g) o `con` (101 g; masa real 100,75 g) |
| `run_folder` | Carpeta en `data/raw/<sesion>/lecturas/` |
| `video`, `r_sincronia_gz` | Video y correlación de la sincronía (criterio r ≥ 0,95, fijado antes del experimento) |
| `pose_rms_mm` | Residuo del ajuste de la pose de la cámara |
| `eventos_ctl_off` | Eventos de seguridad registrados (0 en todas) |

## Limitaciones declaradas

Sin ablación del acelerómetro en el robot; la variante LQR del firmware (`lqr_tabla.h`) no se probó en el robot;
carga de 101 g (menor que 150–250 g); la corrección llega al recorte de ±1° el 18–30 % del tiempo en C y D; pose de
la cámara de S6 ajustada en reposos (error estático absoluto solo con S7); registro de la IMU a ≈ 85 Hz en C y D por
huecos del registro; un solo retardo τ para ambas articulaciones; sin análisis de sensibilidad de τ, α y el recorte.

## Uso de IA

Claude Code (Claude Opus 5.5, Anthropic) was used to support English spelling, grammar and style review, and to
review code for data analysis and plotting. The authors designed and ran all experiments and checked all code and
results against the raw data. The authors take full responsibility for all content published in the manuscript.
