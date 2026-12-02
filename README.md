# R-Series / RocketLab

Official compiler repository: [Apple21-art/Kru](https://github.com/Apple21-art/Kru). The [R314 public SDK](https://github.com/Apple21-art/Kru/releases/tag/Alpha-0.4.01) is available under the MIT license. The site remains usable offline; opening these external links requires internet access.

Open `index.html`. R-Series is the parent research project; RocketLab is its first workspace. The Kru section exposes the actual source, raw output and archived rebuild results. The calculation replay animates numerical sampling of independent benchmark specimens, not a validated rocket design search. Earlier manually authored demonstration rankings are not included because they were not Kru results.

The old-web layout remains, with direct section links, a beginner guide and navigation back to Kru. To rebuild the presentation after a trusted native rebuild: `python3 replay/build.py` then `python3 build_catalog.py`. Publish the complete folder to GitHub Pages; no server-side solver is needed.

# Reader-friendly edition

Open **Start here** in the sidebar for a short explanation of the physics, Kru, graphs, and glossary. Each of the ten lab pages and the replay now has an introductory reading note; the fourteen dataset selections have plain-language explanations. Scientific source, numerical output and assumptions are unchanged.

# RocketLab Workbench — Old Web Charm Edition

This edition restyles the main interface to feel more like a hand-built early-web project page while keeping the same scientific files, data, and Kru backend.

# RocketLab — Unified educational research workbench

Extract the complete archive, then open `index.html` in a browser. No server, internet, or Python is intended to be required to view the precomputed datasets. If your browser restricts local files, open a terminal in the extracted folder, run `python -m http.server 8000`, and visit `http://localhost:8000` in your browser. Internet is required to follow academic references. The dashboard provides a single laboratory selector, a filterable data explorer, methods, and verification evidence. The ten interactive laboratory pages are now embedded directly inside the main HTML file, eliminating the previous dependence on local-file iframe navigation. Keep the full extracted archive to access original source files, datasets, documentation and separate laboratory pages. The main HTML is larger (about 14 MB) because it embeds the interfaces.

## Research scope

The existing rocket models are preserved for geometry inspection. The computational experiments use stationary canonical fluid specimens, prescribed synthetic wind, numerical integration, classroom cooling/spring/rain-gauge models, equal-volume thermal solids, and hydrostatic immersion. They do not predict or rank rocket flight performance. No physical measurements were made; repeated native executions test software reproducibility, not independent experimental replication. Historical R313 results are retained as an audit and screenshot, not validated evidence. No new vehicle solver is included.

## Reproduce the results

On Linux x86-64 with Python 3.12 or later, run `python3 rebuild_all.py`. The standard-library-only driver extracts the supplied R314 compiler once into a temporary directory, passes its path to all eight experimental rebuild scripts, and checks byte-for-byte equality of the resulting native records against the starting dataset. Each module separately checks its numerical results against independent analytical Python calculations. `python3 rebuild_all.py /path/to/kru` selects a different local compiler; a changed output is reported as a mismatch even if numerical assertions pass. The driver returns nonzero if any module fails or differs. `python3 build_catalog.py` refreshes the offline data explorer from the CSV exports and verification report; it does not recompute the physics. The data explorer uses JavaScript only for filtering, plotting, paging and exporting records. When up to seven conditions overlap, the plot separates them by color and labels. It discloses plotted point counts, omitted undefined values, and visual downsampling; CSV exports retain all selected records.

The bundled compiler is shared via `labs/original.zip`. The common numerical source is `labs/kru/01_num.kru`; thermal-shapes and hydrostatics now use that same source rather than duplicate files. Individual module rebuild scripts still work from the package root or their own folders. Native executables are Linux x86-64; the HTML interface can be viewed on other operating systems.

## Experimental procedures and results

1. Read the matching methods file and identify its independent variables, controls and dependent variables. The experiments are independent; do not pool unlike physical quantities.
2. Open the corresponding laboratory; choose a controlled condition. Use the data explorer to inspect numerical values, filter by the appropriate condition, and export the selected rows. Compare like cases, not different units or configurations indiscriminately.
3. Use `rebuild-report.json` for native reproducibility and the individual module verification JSONs for analytical-reference discrepancies. The checks verify the implemented mathematical models, not physical model validity.
4. Record experimental assumptions and limitations in your conclusions. The prior Word research report documents the earlier pressure and wind experiment only; later methods files supplement it. See `BIBLIOGRAPHY.md` for the consolidated source list and `DATA-DICTIONARY.md` for codes and units.

| Workspace | Procedure and analysis |
|---|---|
| Geometry inspection | `labs/README.md` (existing mesh evidence) |
| Ideal pressure | `labs/SCIENCE-FAIR.md` |
| Wind and robust statistics | `labs/SCIENCE-FAIR.md`, `evidence/Evidence-Appendix.html` |
| Quadrature | `PREVIOUS-README.md` |
| Water cooling, spring, rain gauge | `independent-labs/METHODS.md` |
| Shape cooling | `thermal-shapes/METHODS.md` |
| Hydrostatics | `hydrostatics/METHODS.md` |

## Quality assurance

The seven experimental modules were recompiled from the supplied R314 toolchain in this edition. All 15,694 native output records match the preceding archived data exactly. The new launcher does not rebuild the separate historical CAD inspection module. The old 3D assets and Blender scene script are unchanged. `manifest.json` lists SHA-256 hashes for all package files except itself and Python bytecode caches. Run `python3 verify_manifest.py` before rebuilding to check for missing, changed, and unexpected files. `python3 verify_manifest.py --write` intentionally refreshes the inventory after a trusted local rebuild or edit. This is an integrity manifest, not a cryptographic signature. See `browser-qa.json` for actual interface checks. In the current interface release, all 37 Chromium regression checks passed, covering all ten embedded pages, all twelve data plots, filtering, pagination, CSV exports, representative laboratory controls, the measurement viewer and mobile homepage width. No page JavaScript exceptions were recorded. The environment blocks direct file navigation; external link navigation, GPU rendering and Blender remain unverified. These checks do not exhaust every control combination. The scientific files are unchanged from the previous archive, and the existing native rebuild report is retained (not rerun for this interface-only release).

## Measurement validation extension
The tenth workspace imports JSON from the new general-purpose native Kru measurement kernel. See `measurements/METHODS.md`, `measurements/verification.json`, and `measurements/blank.csv`. No physical measurements are supplied; the demo is explicitly synthetic. The seven prior scientific modules are preserved; an eighth job checks cooling time integration. Rebuild the new measurement kernel separately with `python3 measurements/rebuild.py`. The current `browser-qa.json` includes the measurement viewer. The blank CSV is intentionally a header-only template.

## Simulation QA extension

The classroom cooling model now has 90 time-integration configurations and 6,786 native samples. See `cooling-qa/METHODS.md` and `cooling-qa/verification.json`. The data explorer includes two new datasets. The new native tests verify scratch-buffer isolation and independent destination equality, and the parser rejects missing, malformed, duplicate and reordered records. The original flight solver was not modified or executed. Earlier QA claims above describe their original release; current regression results are in `browser-qa.json`.

## Static calculation replay

Open `replay/index.html` to play, pause, scrub and inspect the 63 recorded native quadrature results. This is a benchmark replay, not a nose optimization. To refresh after a native rebuild, run `python3 replay/build.py`, then `python3 build_catalog.py`. For GitHub Pages, publish the extracted directory as static files; `.nojekyll` is included. No compiler runs in the browser.

## R-Series interface verification

The 40 existing browser regression checks and six R-Series integration checks pass with no page exceptions in isolated Chromium pages. Direct HTTP and local-file navigation are blocked in the test sandbox; cross-page link targets were inspected, not live deployment-tested. All 44 compared Kru, CSV and CAD files match the reader edition byte for byte. No scientific results were recomputed. The 3D replay uses display geometry to illustrate the recorded numerical grid refinement, capped at 40 visual divisions. See `rseries-qa.json` for the new checks.

### Website maintenance update

All laboratories now share the R-Series cream, navy and gold interface, navigation links, and visible startup-error notices. The geometry viewport uses the existing CPU triangle renderer rather than relying on WebGL startup; model, camera and wireframe controls are preserved. The measurement example is loaded on entry and explicitly marked synthetic. Full laboratory links lead to the standalone pages, while preview buttons keep the embedded viewer available. Mobile layout fixes prevent text and provenance strings from forcing the whole page wider than the screen. The scientific datasets and Kru sources are unchanged. `site_ui.py` reapplies the shared presentation when `build_catalog.py` runs. `test_standalone.py` checks the standalone pages and 3D rendered pixels with Chromium, using markup injection because the verification environment blocks direct HTTP/file navigation.
