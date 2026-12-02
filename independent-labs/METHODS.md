# Independent experimental laboratories — methods and evidence

All 868 observations are **model predictions**, not collected experimental readings. The three experiments have independent specimens, no shared design variables, and no flight or vehicle performance scoring. R314 computes the results; JavaScript only plots and selects records, and Python independently checks the outputs.

## A. Cooling of warm water
**Question:** How do ambient temperature and an assumed cooling constant affect temperature over time?

**Hypothesis:** Larger cooling constants result in more rapid approach to ambient temperature.

**Procedure:** Fix the initial temperature at 40 °C. Cross three ambient temperatures (18, 22, 26 °C) with three cooling constants (0.025, 0.050, 0.075 per minute). Evaluate Newton's cooling model at half-minute intervals from 0 to 30 minutes, inclusive. Compare 61 predictions per condition (549 total). Kru evaluates the exponential using range reduction, a Taylor polynomial, and repeated squaring. Python independently evaluates the same equation with `math.exp`.

**Analysis:** All curves approach their respective ambient temperatures. The rate constants are hypothetical inputs, not measured material properties. A real experiment would use a thermometer, warm water, identical cups, and a timer; record the actual ambient temperature and repeat each trial independently. Use a measured cooling coefficient rather than assuming the illustrative values apply. No radiation, phase change, spatial gradients or external heat sources are modeled.

## B. Desk spring
**Question:** How does assumed spring stiffness affect force in the linear elastic regime?

**Hypothesis:** Force increases in direct proportion to extension within the elastic regime.

**Procedure:** Evaluate Hooke's law for three hypothetical classroom springs (20, 40, 60 N/m) at one-millimeter intervals from 0 to 40 mm. This gives 123 predictions. Compare force-extension plots; the slope equals the assumed spring constant. To check experimentally, use a small rated classroom spring, a ruler and light known masses, staying within its rated extension. Record loading and unloading separately, repeat, and compare deviations from the linear model.

**Analysis:** At 40 mm the model gives 0.8, 1.6 and 2.4 N respectively. These are linear model values, not failure strengths. No yielding, damage, fatigue or fracture is predicted.

## C. Rain gauge
**Question:** Can equal total precipitation occur with very different rainfall schedules?

**Hypothesis:** Equal cumulative precipitation does not imply equal time histories.

**Procedure:** Prescribe four 12-hour storms: continuous 2 mm/h; 4 mm/h for the first six hours; 4 mm/h for the middle six hours; and 8 mm/h during one 15-minute interval each hour. Integrate each schedule in 15-minute increments and record 49 time points including the initial zero (196 predictions). Check each cumulative depth independently by summing all preceding intervals.

**Analysis:** All storms deliver 24 mm but their accumulation curves differ. Perfect collection is assumed, neglecting evaporation, wind undercatch and splash. No erosion or impact damage is modeled. A physical check can use a rain gauge and measured amounts of water under safe indoor conditions.

## Reproducibility and data dictionary
Run `python3 independent-labs/rebuild.py` from the parent directory on Linux x86-64 with Python 3.12 or later. The script extracts the original R314 compiler from the earlier project, compiles the new Kru module, executes it twice, checks exact repeatability, and compares every result to an independent analytical calculation. Each output is rounded to six decimal places. Numerical discrepancy does not establish physical validity. The CSV fields are `lab` (0 cooling, 1 spring, 2 rain), `case` (zero-based, see dashboard), `step` (zero-based sample index), `x` (time in minutes, displacement in millimeters, or time in hours), and `y` (temperature in °C, force in N, or depth in mm). Use the provided dashboard and CSV to inspect all conditions. There are no independent stochastic trials in this edition; the repeated executions test determinism.

## Bibliography
- Strang, G., & Herman, E. J. (2016). *Calculus volume 2: 4.3 Separable equations*. OpenStax. https://openstax.org/books/calculus-volume-2/pages/4-3-separable-equations
- OpenStax. (2022). *College physics 2e: 16.1 Hooke’s law: Stress and strain revisited*. https://openstax.org/books/college-physics-2e/pages/16-1-hookes-law-stress-and-strain-revisited
- U.S. Geological Survey. (2019). *Rain and precipitation*. https://www.usgs.gov/water-science-school/science/rain-and-precipitation
- National Weather Service. (n.d.). *8 inch rain gage*. https://www.weather.gov/iwx/coop_8inch
- National Institute of Standards and Technology. (n.d.). *Measurement uncertainty*. https://www.nist.gov/itl/sed/topic-areas/measurement-uncertainty

The earlier research suite retains its fluid-mechanics and numerical verification bibliography.
