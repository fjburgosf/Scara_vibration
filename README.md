# Single-IMU State Estimation and Reference-Level Active Damping for a Pulse-Commanded Parallel-SCARA Robot

Raw data, analysis scripts, results, figures and firmware of the article on active vibration suppression in the X-Y
stage (five-bar mechanism) of a parallel-SCARA robot with integrated STEP/DIR servomotors, using a single IMU (BNO055)
in the right distal link, a 7-state EKF and a damping-injection law that corrects the pulse reference.

Authors of the article: Luna Valentina Niebles Gil, Isaias Lazaro Charry, Roiman Armando Cardenas Rosado and Francisco
Javier Burgos Flórez (Universidad Nacional de Colombia, Sede La Paz).

The repository contains the raw logs (sessions S5–S8), the marker tracks, the run table (`data/runs.csv`), the
exclusion log, the ESP32-S3 firmware and the acquisition app used in the experiments, and all analysis scripts.
`python scripts/run_all.py` regenerates every number, table and figure of the article from the raw data (about 3 min).
The repository is self-contained: the robot model and the video reconstruction are in `scripts/lib/`. The code, the
acquisition app and the raw file names are in Spanish, as they were used during the experiments.

## Authors

| Author | ORCID | Contribution |
|---|---|---|
| Luna Valentina Niebles Gil | [0009-0004-1444-9391](https://orcid.org/0009-0004-1444-9391) | Investigation, data curation, software, validation, visualization, writing – review and editing |
| Isaias Lazaro Charry | [0009-0001-7500-0123](https://orcid.org/0009-0001-7500-0123) | Investigation, data curation, software, validation, visualization, writing – review and editing |
| Roiman Armando Cardenas Rosado | [0009-0009-8191-646X](https://orcid.org/0009-0009-8191-646X) | Resources (mechanical design, manufacturing and assembly of the robot), investigation, validation, writing – review and editing |
| Francisco Javier Burgos Flórez (corresponding author, fjburgosf@unal.edu.co) | [0000-0002-5381-1398](https://orcid.org/0000-0002-5381-1398) | Conceptualization, methodology, formal analysis, resources, supervision, project administration, writing – original draft, writing – review and editing |

Escuela de Pregrado, Dirección Académica, Vicerrectoría de Sede, Universidad Nacional de Colombia, Sede La Paz, La Paz,
Cesar, Colombia.

## What was tested

A 7-state EKF (angles, rates, two disturbance torques and gyroscope bias) with the BNO055 in the right distal link,
and a damping-injection law that corrects the pulse reference of the iHSV57 servos:
Δq = −K⁻¹·D·deadzone(ω̂ − q̇_ref), D = 2α√(K·M(q)), α = 0.3, dead zone 1 °/s, clip ±1°, washout 1 s.
The servo model parameters (K, B, f_f, τ) were identified beforehand on the same robot and fixed in firmware 1.4.1.

Design: feedforward (FF) × IMU correction × payload (0 / 101 g) × task (square 200/2000, X-Y transfer
(0,180)↔(150,250) at 100/1000), n = 4, 64 runs in 16 randomized blocks (seed 20261202). Strategies:
A baseline, B FF, C IMU, D FF + IMU. Independent reference: 60 fps video of a 20 mm marker.

| Main result | Value |
|---|---|
| EKF vs video (S5, shadow mode) | 2.5–3.5 mm RMS (pulses only: 3.5–7.9 mm) |
| EKF joint rate vs video | 2.5–7.7 °/s RMS, r ≥ 0.977 (pulses delayed by τ: 11.3–29.7 °/s) |
| Pulse-to-motion latency (LED, 240 fps) | motor 1 29.8 ms, motor 2 22.9 ms (model τ 25.7 ms) |
| IMU alone, square | contour −1.59 mm (−25 %), settling to ±1 mm ×0.36 |
| IMU alone, transfer | settling to ±1 mm ×0.57; overshoot +0.35 mm |
| IMU on top of FF (D vs B), square | contour −0.51 mm (p = 0.004), settling ×0.46 |
| IMU on top of FF, transfer | settling to ±0.5 mm ×2.56 (worse) |
| IMU × payload interaction | settling ×0.88 (square), ×0.67 (transfer, not interpreted: one-video-frame floor) |

## The robot

<table>
  <tr>
    <td align="center"><img src="figures/foto_robot.jpg" width="400" alt="Parallel-SCARA robot, oblique view"><br><sub>Oblique view: X-Y five-bar mechanism, Z axis and gripper</sub></td>
    <td align="center"><img src="figures/foto_cenital.jpg" width="400" alt="Top view of the robot"><br><sub>Top view of the five-bar mechanism</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="figures/foto_frontal.jpg" width="400" alt="Front view of the robot"><br><sub>Front view</sub></td>
    <td align="center"><img src="figures/foto_lateral.jpg" width="400" alt="Side view of the robot"><br><sub>Side view</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><img src="figures/foto_imu.jpg" width="400" alt="BNO055 IMU on the underside of the right distal link"><br><sub>BNO055 IMU bonded in a pocket on the underside of the right distal link (seen from below)</sub></td>
  </tr>
</table>

## Videos

Front view of the robot in motion:

https://github.com/user-attachments/assets/07fc9bab-7651-4773-9f83-b77e46ab2c00

Top view of the robot in motion, with the 20 mm marker on the end-effector:

https://github.com/user-attachments/assets/30dfa3cc-8510-4114-a78d-14513ccde621

## Structure

```
├── README.md
├── requirements.txt           ← library versions used for testing
├── data/
│   ├── runs.csv               ← one row per analysed run (80): session, block, task, strategy, FF, IMU, payload, folder, video, synchronization
│   ├── exclusions.csv         ← exclusions with reason and action
│   └── raw/
│       ├── S5/lecturas/       ← verification: EKF in shadow mode, FF pilot, taps with an α ramp
│       ├── S6/lecturas/       ← factorial design, blocks 1–8
│       ├── S7/lecturas/       ← factorial design, blocks 9–16 (+ 18-point calibrations)
│       ├── S8/lecturas/       ← A/C circles and latency
│       ├── marcador/          ← frame-by-frame marker position, one CSV per video
│       ├── orden_doe.csv · orden_s8.csv   ← randomized run order
│       └── bitacora_S5.xlsx … bitacora_S8.xlsx   ← session logbooks
├── adquisicion/
│   ├── firmware_1.4.1/        ← ESP32-S3 firmware used to record the data
│   └── R5B_Lab_0.4.1/         ← desktop acquisition app (writes imu.csv, telemetria.csv, info.json)
├── scripts/                   ← analysis (table below)
│   ├── lib/                   ← robot model (modelo5b.py) and video reconstruction (video_real.py)
│   ├── figuras/               ← figures 1–7 (fig0.py = Fig. 1, methodology flowchart) and graphical abstract
│   └── video_tracking/        ← marker tracking in the .mp4 files (preliminary step, optional)
├── results/                   ← numerical outputs and logs (results/cache/ is not versioned)
├── figures/                   ← figures 1–7 (PNG at 300 dpi and PDF), graphical abstract and photos of the setup
└── videos/                    ← two short videos of the robot in motion (shown above)
```

Each run folder has `imu.csv` (IMU, EKF and Δq at 100 Hz), `telemetria.csv` (telemetry) and `info.json`
(configuration: FF, correction, α, payload). The videos (.mp4, about 18 GB) are not in the repository because of their
size and can be requested from the corresponding author; `data/raw/marcador/` holds everything the analysis uses from
them.

## How to run it

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python scripts/run_all.py       # about 3 min. After a full run, it can be resumed with --desde N
```

All paths are relative to the repository root (`scripts/rutas.py`). With the versions in `requirements.txt`, the
full run reproduces the tables of the article. With other library versions, the per-run metrics differ by less than
1e-7 mm and the statistical outputs are identical.

| Step | Script | What it does | Output in `results/` |
|---|---|---|---|
| 1 | `s5_ekf_video.py` | S5: position and joint-rate error of the EKF (shadow mode) and of the pulses against the video | `s5_ekf_video.json`, `s5_velocidad_video.json`, `.log` |
| 2 | `etapa1_sincronia_pose.py` | Rectifies each video, synchronizes each run (distal rotation in the video ↔ gz) and fits the camera pose | `sincronia.json`, `sincronia_y_pose.log` |
| 3 | `etapa2_metricas.py` | Per-run metrics: contour, overshoot, settling to ±1 / ±0.5 mm, static error, RP, 2–4 Hz vibration, saturation | `metricas_corrida.csv`, `metricas.json` |
| 4 | `etapa3_estadistica.py` | Factorial model per task with a session effect (previous analysis, kept for reference), block-paired contrasts (C − A, D − B), Holm, circles | `resultados_estadistica.txt` |
| 5 | `etapa4_robustez.py` | FF × payload term, within-block randomization tests (20 000) and exact sign-flip tests, runs below one video frame | `robustez.txt` |
| 6 | `etapa5_bloques_censura.py` | Main analysis of the article (Table 2): model with block fixed effects (8 per task) and FF × IMU × payload, within-block randomization tests with Holm, runs at the one-frame floor and rank tests | `bloques_censura.txt`, `.json` |
| 7–13 | `figuras/fig0.py` … `fig6.py` | Figures of the article (fig0 = Fig. 1, fig1 … fig6 = Fig. 2 … 7) | `figures/` |

Source of the statistics reported in the article:

- Table 2 and the factorial effects in Results (eight blocks as fixed effects, FF × IMU × payload including the
  exploratory three-way term, within-block randomization p-values, Holm on the primary metrics, rank tests for the
  censored settling times) come from step 6, `etapa5_bloques_censura.py` → `results/bloques_censura.txt`.
- The block-paired contrasts between strategies (e.g. C − A, D − B with 95 % CI) come from step 4,
  `etapa3_estadistica.py` → `results/resultados_estadistica.txt`, and their exact sign-flip p-values from step 5,
  `etapa4_robustez.py` → `results/robustez.txt`.
- The factorial models with a session effect in steps 4 and 5 are the earlier analysis. They are kept for
  reference and are not the model reported in Table 2.

`figuras/resumen_grafico.py` generates the graphical abstract (`figures/resumen_grafico.png`, 2656 × 1062 px) from
`results/metricas_corrida.csv` and the photo `figures/foto_montaje.jpg`, with the IMU position in
`figures/foto_montaje.json`. Fig. 2 uses three photos of the setup: `figures/foto_robot.jpg` (full robot, Fig. 2a),
`figures/foto_cenital.jpg` (top view, Fig. 2b, with the IMU position in `figures/foto_cenital.json`) and
`figures/foto_imu.jpg` (close-up of the IMU, which is bonded in a pocket on the underside of the right distal link,
used in the inset of Fig. 2b).

`orden_doe.py` and `orden_s8.py` generate the randomized run order (already included in `data/raw`).

### Marker tracking from the videos (optional)

`scripts/video_tracking/` converts each video (60 fps) into a CSV with the frame-by-frame position of the 20 mm
marker (centre and four corners with subpixel refinement). It requires `numpy` and `opencv-python`:

```bash
pip install numpy opencv-python
python scripts/video_tracking/seguir_todos.py <folder_with_S5…S8/Videos> --procesos 3
```

On Windows, `ejecutar.bat` creates the environment, installs the dependencies and runs everything (drag the video
folder onto the file).

## Dictionary of `data/runs.csv`

| Column | Meaning |
|---|---|
| `sesion` | Session: S6, S7 (factorial design) or S8 (circles) |
| `corrida`, `bloque` | Run number and block according to the randomized order |
| `tarea` | Task: Cuadrado (square), Transferencia (transfer) or Circulo (circle); `circulo` = circle speed/acceleration |
| `estrategia` | Strategy: A baseline · B FF · C IMU · D FF + IMU; `FF`, `IMU` = 0/1 |
| `carga` | Payload: `sin` (0 g) or `con` (101 g; actual mass 100.75 g) |
| `run_folder` | Folder in `data/raw/<sesion>/lecturas/` |
| `video`, `r_sincronia_gz` | Video and synchronization correlation (criterion r ≥ 0.95, set before the experiment) |
| `pose_rms_mm` | Residual of the camera pose fit |
| `eventos_ctl_off` | Recorded safety events (0 in all runs) |

## Stated limitations

No accelerometer ablation on the robot; the LQR variant of the firmware (`lqr_tabla.h`) was not tested on the robot;
101 g payload (below 150–250 g); the correction reaches the ±1° clip 18–30 % of the time in C and D; the S6 camera
pose was fitted at rest positions (absolute static error only with S7); IMU logging at ≈ 85 Hz in C and D due to
gaps in the log; a single delay τ for both joints; no sensitivity analysis of τ, α and the clip.

## Use of AI

Claude Code (Claude Opus 5.5, Anthropic) was used to support English spelling, grammar and style review, and to
review code for data analysis and plotting. The authors designed and ran all experiments and checked all code and
results against the raw data. The authors take full responsibility for all content published in the manuscript.
