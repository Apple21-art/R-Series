# RocketLab — controlled 3D geometry comparison

Open `RocketLab-3D.html` in a desktop browser. This offline edition retains the orbit, zoom, wireframe, shared-scale side-by-side viewer and the two independent educational physics laboratories from the earlier workbench. No installation or network is needed for the HTML.

## What changed

The three supplied meshes had different overall lengths. The updated static visual specimens all use the same lower assembly copied from the blunt model. A common circular join above the fins was selected; the three original nose profiles were sampled, radially normalized at that join and rescaled to the original blunt model's nose height. All three meshes use identical ring connectivity and identical lower-assembly triangles. This is a controlled comparison of visual shape, not an optimization or exact reproduction of the original noses. Original STLs, STEP files and GLBs remain in `models/original/`, and the complete unmodified Kru R314 archive is `original.zip`.

`data/geometry.csv` contains geometry results, `data/profiles.csv` contains normalized profile samples, `data/comparison.json` records the reconstruction convention, and `data/verification.json` records mesh checks. The dashboard includes an overlaid profile plot, original-length comparison and the updated geometry charts. Surface area and enclosed volume are geometric properties only, not aerodynamic drag or material mass.

## Blender

Import `models/blunt.glb`, `models/cone.glb`, and `models/sharp.glb` with File > Import > glTF 2.0. GLB units are metres; STL units are millimetres. For a native inspection scene, use `blender -b --python tools/blender_scene.py` on a system with Blender installed. Blender itself was not available for testing here. The models are closed visual surface meshes; no manufacturing or propulsion design is included.

## Rebuild

With Python, NumPy and trimesh installed, run `python tools/build_assets.py` followed by `python tools/build_html.py`. The source archive is required. The front end is JavaScript, not a new Kru solver.

## Physics scope

The fluid laboratory is an analytic ideal-sphere demonstration with changing wind conditions. The material laboratory is an independent generic stress-transformation demonstration. Neither produces results for the rocket-shaped specimens. No validated CFD, flight, structural or experimental simulation has been performed; no drag, speed, stability, durability or efficiency ranking is supported. Geometry alone cannot establish these outcomes. The GPU path and Blender scene script remain untested in this environment.

## Kru R314 native numeric layer

This edition uses the original bundled R314 compiler to build `kru/lab.kru` and the original numeric/mesh reader modules. The browser consumes native-generated fixed-point angle coefficients, scenario timelines, ideal-sphere streamfunction points, and native STL bounds/counts. `data/kru-native-samples.txt` is the raw executable output and `data/kru-verification.json` records independent reference checks. Rebuild on Linux x86-64 with `python3 tools/build_kru.py` (extracts the supplied compiler from original.zip), or pass your compiler path as its argument; then run `python3 tools/build_html.py`. If regenerating meshes, run build_assets.py before these steps. The optional prebuilt `kru/lab-linux-x86_64` is the native sample generator.

The offline browser performs interpolation, dimensional scaling (including dynamic pressure), rendering transforms, shader colouring, plotting and UI interactions in JavaScript/GLSL. The existing Python mesh construction, area/volume and topology computations are unchanged. No native code runs inside the browser itself. The two independent theoretical laboratories are not simulations of the rocket; no aerodynamic ranking or structural certification is implied. Streamline points are geometric samples, not time-integrated particles.

## Environmental statistics laboratory

Open `Statistics.html` directly or follow the fourth workspace link from the 3D viewer. This independent educational laboratory does not apply its synthetic wind inputs to any of the vehicle meshes. Eight scenarios, five deterministic phase variants per scenario, 241 timeline samples per trial, and 61/121/241/481-point summary grids are provided. Identical inputs produce identical results; the variants are not random weather realizations. Native Kru computes all speed and heading inputs, pooled and per-trial descriptive statistics, circular concentration and exceedance fractions. The browser handles only selection, playback, charts and CSV serialization for this page. A direction of zero in raw calm samples is a placeholder, not an observation; calm direction is undefined. Sampling sensitivity is not model validation or a confidence interval. The time span and sample grid are illustrative and do not represent a flight envelope.

Rebuild via `python3 tools/build_statistics.py` (or pass the R314 compiler path). It compiles `kru/01_num.kru` and `kru/statistics.kru`, runs the native program, audits each sample and statistical record independently, writes `data/statistics-native.txt`, `data/statistics.json`, `data/statistics-verification.json`, and generates the offline HTML. The native executable targets Linux x86-64. No vehicle optimization, drag coefficients, flight stability or durability predictions are provided.

## Statistical validation laboratory

Open `Validation.html` (also linked from `Statistics.html`). Native Kru computes nearest-rank P05/P25/P50/P75/P95/P99, median absolute deviation, trapezoidal time-weighted mean, sampled total variation, six two-second block means, and 40 overlapping-pair Pearson lag correlations per trial. Constant series have undefined correlation (JSON null). All 1,920 native records are independently checked; two consecutive native executions must produce identical output. Quantiles sort integer fixed-point samples rounded to 1e-6 m/s. These are descriptive metrics, not predictive confidence intervals; sampled variation depends on grid resolution. Rebuild via `python3 tools/build_validation.py` (optional R314 compiler path). The new dashboard only displays native results and exports CSV. No vehicle-specific performance or optimal tip is calculated.

## Science fair front page
Open `ScienceFair.html` first. See `SCIENCE-FAIR.md` for the question, hypothesis, methods, computed results and limitations. Rebuild the independent stationary specimen benchmark using `python3 tools/build_experiment.py`.
