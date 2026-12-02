# Hydrostatics: effect of geometry and orientation on displaced liquid

## Question and hypothesis
For equal-volume classroom solids held at prescribed immersion depths, how does shape and orientation affect the displaced volume and buoyant force? Hypothesis: the partial-immersion curves differ, but all equal-volume specimens displace the same amount when completely immersed.

## Procedure
1. Define five configurations: a sphere, a level cube, a cube rotated 45 degrees about a horizontal edge-parallel axis, a cylinder with vertical axis, and the same cylinder with horizontal axis. Each solid has volume 0.001 m³; cylinder length equals diameter. The rotation is prescribed, not a simulated motion.
2. Prescribe three liquid densities (950, 1000 and 1050 kg/m³) and g = 9.81 m/s². For each case evaluate 21 relative immersion depths from 0 to 100%, with depth measured from the specimen bottom divided by its vertical height. No air displacement or surface tension is included.
3. Kru evaluates the area of horizontal slices and integrates the dimensionless submerged volume fraction using composite midpoint quadrature with 64, 256 and 1024 intervals. This gives 5 × 3 × 21 × 3 = 945 records. Calculate upward buoyancy as density × gravity × submerged volume, and bottom gauge pressure as density × gravity × submerged depth in meters.
4. Independently calculate the exact submerged volume from elementary geometry and compare all numerical outputs to a separate Python midpoint calculation. Check zero immersion, near-unit full immersion, and monotonicity. Execute the native binary twice and compare its output bytes. These deterministic computations are not physical replicate trials.
5. Select density, shape, resolution and immersion in index.html. Export the selected data or inspect samples.csv. The tank diagram is schematic; chart data come from the compiled Kru program.

## Illustrative physical validation (not performed)
Use a small waterproof solid of known volume, a transparent water container and a measuring cup. Mark equal increments of immersion height, hold each solid in place without touching the vessel, collect overflow and measure its volume. Repeat each measurement three times and compare the measured displacement with the predicted displacement, recording measurement uncertainty. Use room-temperature water, no powered or propelled objects, and dry spills. Use suitably sized classroom models rather than attempting to reproduce the prescribed one-liter solids if impractical. Adjust comparisons for actual volume and measured geometry.

## Analysis
At 25% immersion in water of density 1000 kg/m³, the predicted volumes for the sphere, level cube, rotated cube, upright cylinder and horizontal cylinder are 0.15625, 0.25000, 0.12500, 0.25000 and 0.19550 L respectively. Thus orientation can change partial immersion displacement even at equal volume. Fully submerged buoyancy tends toward 9.81 N for all five. The different normalized depths need not correspond to equal absolute depths. The experiment does not establish aerodynamic drag, a flight stability margin or an optimal rocket nose. No real-world measurements have been performed.

## Reproduction
On Linux x86-64, run `python3 rebuild.py` in the extracted directory. The shared `../labs/original.zip` archive supplies R314; Python uses its standard library only. The native source is hydro.kru plus `../labs/kru/01_num.kru`. Open index.html offline. Native output fields: shape index, density, intervals, depth index, volume scaled by 10^8, force and pressure scaled by 10^6. CSV units are liters, newtons and kilopascals. results.json includes verification and reference errors.

## References
- OpenStax. (2016). *University Physics Volume 1*, §14.4, Archimedes’ Principle and Buoyancy. https://openstax.org/books/university-physics-volume-1/pages/14-4-archimedes-principle-and-buoyancy
- OpenStax. (2016). *University Physics Volume 1*, Chapter 14 summary (fluid statics and pressure). https://openstax.org/books/university-physics-volume-1/pages/14-summary
- NASA Glenn Research Center. (n.d.). *Verification Assessment*. https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html (general verification principles; this is not a CFD experiment).
