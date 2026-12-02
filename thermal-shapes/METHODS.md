# Equal-volume classroom thermal specimens

## Research question
How does total exposed surface area affect transient temperature in equal-volume idealized solid specimens when the imposed heat-transfer coefficient is held constant?

## Hypothesis
For cooling into a colder surrounding environment under identical prescribed convection, the specimen with larger exposed area initially cools faster. This is a conditional hypothesis, not a claim about real-world convection coefficients or aerodynamics.

## Procedure
1. Define a sphere, cube and right circular cylinder (height equals diameter) with the same 0.001 m³ volume. Use all exposed faces, including cylinder ends. Compute their areas in Kru.
2. Prescribe identical total heat capacity of 2500 J/K, thermal conductivity of 20 W/(m K), and initial uniform temperature of 40 °C. These are illustrative inputs, not measured material properties.
3. For each specimen test three imposed heat transfer coefficients (5, 10, 15 W/(m² K)) and three ambient schedules (constant 20 °C; 25 °C through minute 30 then 15 °C; alternating 18 and 25 °C in ten-minute blocks).
4. For each one-minute interval solve the lumped energy balance exactly for that interval: T_next = T_ambient + (T_previous − T_ambient) exp(−h A Δt/C). The ambient value at the right endpoint is the value assigned to that entire interval. The plotted ambient points label those intervals, rather than interpolating between actual measurements.
5. Check the Biot number h V/(k A) against the usual 0.1 guideline. The prescribed values all satisfy it; this does not prove that an actual specimen obeys the model.
6. Record temperature at minute 0 through minute 60 and the final value. Repeat the native executable and compare byte-for-byte. Independently evaluate the reference using Python math, checking all output rows. Export to CSV and plot. Browser rendering is separate from scientific computation.

## Results and limits
27 deterministic conditions, 1,647 timeline rows and 27 summary rows. Each condition is a single deterministic model run, not 27 measured experiments or independent statistical replicates. The same h is imposed on all shapes and no radiation, contact resistance, fluid simulation, or spatial thermal gradients are included. No rocket models or vehicle performance predictions are used. This experiment demonstrates an isolated geometry-dependent heat-transfer effect. It is not evidence of optimal rocket shape, high-speed heating, aerodynamic drag or flight stability.

## Reproduction
Run `python3 rebuild.py` on Linux x86-64; Python uses only the standard library. The shared `../labs/original.zip` archive supplies the native compiler. Open `index.html` offline. `samples.csv` records temperatures; `summary.csv` records area, imposed coefficient and final temperature. Shape IDs 0/1/2 correspond to sphere/cube/cylinder. Case ID is 3 × ambient schedule ID + coefficient ID (both zero-based). Raw native records are integer-scaled by 10^6 for the final three columns. Step 61 encodes a summary instead of a timeline sample.

## References
- ASHRAE. (2021). *ASHRAE Handbook—Fundamentals, Chapter 4: Heat transfer*. https://handbook.ashrae.org/Handbooks/F21/SI/f21_ch04/f21_ch04_si.aspx
- University of Texas at San Antonio, Department of Mathematics. (n.d.). *Newton’s law of cooling models*. https://mathresearch.utsa.edu/wiki/index.php?title=Newton%E2%80%99s_law_of_Cooling_models
- National Institute of Standards and Technology. (n.d.). *NIST TN 1297: 3. Type A evaluation of standard uncertainty*. https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-3-type-evaluation-standard-uncertainty (for future physical measurement uncertainty; not used to claim uncertainty from deterministic repetitions).
