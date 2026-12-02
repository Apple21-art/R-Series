# RocketLab | Research suite

Open `index.html` locally in a browser. All new plots work offline; the linked academic references require internet. The prior stationary benchmark, 3D inspection, statistics, and validation pages are preserved in `labs/`. This edition treats the R313 submitted dashboard as historical model output, not validated measurements. R313 flight source and executables were not modified, run, or incorporated into the new solver.

## Research question
How do analytical pressure distributions differ on stationary canonical specimens, and how does integration method and sampling resolution affect the accuracy of numerical results? This is a computational verification investigation, not a rocket-flight optimization experiment.

## Procedure (new experiment)
1. Use the existing R314 numerical helper module and compile `new-tests/quadrature.kru` with the supplied R314 wide compiler.
2. Evaluate the established ideal pressure coefficients for a sphere and an infinite circular cylinder at angular sampling locations. Use a polynomial x^4 on [0,1] as an independent numerical control.
3. Use normalized composite midpoint, trapezoid and Simpson quadrature. For the sphere the area weight is sin(theta); for the cylinder and polynomial it is uniform. The integration is of the weighted mean, not a force or drag calculation.
4. Evaluate each combination at 4, 8, 16, 32, 64, 128 and 256 intervals. Record the sample count, value and absolute error to the analytical mean (-0.5, -1, 0.2 respectively).
5. Run the native executable twice and compare bytes. Independently reproduce each discrete quadrature in Python using math.sin and math.fsum. Require absolute agreement within 3e-8; export values at 1e-8 resolution.
6. Inspect log-scale errors and compare computational work using evaluation counts. Values rounded to zero mean below the export resolution, not a proof of exact arithmetic. Do not infer physical prediction accuracy from numerical agreement.

Independent variables: quadrature rule, resolution and benchmark. Dependent variables: computed mean, absolute error, and evaluations. Controls: identical functions, exact targets, angular domain, weights and compiler per case. The repeated runs test deterministic reproducibility, not statistical independence.

## Reproduction
Linux x86-64, Python 3.12+ and bundled R314: `python3 new-tests/rebuild.py`. For the prior modules, run `python3 labs/tools/build_experiment.py`, `python3 labs/tools/build_statistics.py`, and `python3 labs/tools/build_validation.py`. The prior rebuild evidence is archived in `evidence/rebuild-evidence.json`.

## Bibliography
- Liburdy, J. (2021). *Intermediate fluid mechanics: V. Potential flows*. Oregon State University. https://open.oregonstate.education/intermediate-fluid-mechanics/chapter/potential-flows/
- Feldman, J., Rechnitzer, A., & Yeager, E. (n.d.). *CLP-2 integral calculus: Numerical integration*. Mathematics LibreTexts. https://math.libretexts.org/Bookshelves/Calculus/CLP-2_Integral_Calculus_(Feldman_Rechnitzer_and_Yeager)/01%3A_Integration/1.11%3A_Numerical_Integration
- NASA Glenn Research Center. (n.d.). *Verification assessment*. https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html
- NASA Glenn Research Center. (n.d.). *Validation assessment*. https://www.grc.nasa.gov/www/wind/valid/tutorial/valassess
- RocketLab R313 (user-supplied archive). Primary source for original dashboard and historical model assumptions; not independent validation.

## Limitations
The existing geometries and visualizations are retained for inspection. No new vehicle-specific flight, rain, heating, damage, structural, stability, or optimal-tip results are claimed. The environmental timelines are synthetic and the stationary pressure distributions assume inviscid, incompressible, ideal flow. There are no measured wind-tunnel results. The new tests verify numerical integration only. The original R313 dashboard has unequal geometries and approximate unvalidated predictions. Existing historical work is not silently reclassified as experimental evidence.

## New independent experiments
Open `independent-labs/index.html` for cooling, classroom spring and rain-gauge plots and interactive diagrams. See `independent-labs/METHODS.md` for procedures, bibliography, data dictionary and limitations. Native Kru generated 868 predictions, independently checked and reproduced byte for byte. Rebuild with `python3 independent-labs/rebuild.py`. No vehicle performance or optimal-tip results are claimed.
