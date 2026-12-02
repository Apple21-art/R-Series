# Data dictionary and condition codes

The explorer shows the original exported column names; some shape IDs are converted to readable labels for display. A filtered CSV is a derived subset, not an additional scientific run. The original CSV link retains raw codes. The chart is a scatter plot (not an interpolated simulation). Mixed conditions are shown as points if “All” is selected; filter to a fixed condition to compare trajectories. No universal score or cross-unit average is computed.

| Dataset | Axis and quantity | Condition keys |
|---|---|---|
| Ideal pressure | angle_deg (degrees), sphere_Cp and cylinder_Cp (dimensionless) | separate ideal specimens |
| Wind timelines | time_s (s), speed_m_s (m/s), heading_deg (degrees) | scenario, zero-based trial index; heading_defined=false means undefined |
| Wind summary | pooled mean, population SD, trial mean extrema and sampling differences (m/s) | scenario |
| Midpoint convergence | intervals (count), absolute error (dimensionless) | sphere mean |
| Quadrature | intervals and evaluations (counts), calculated mean/error (dimensionless) | specimen, method |
| Water cooling | x (min), y (°C) | case=3×ambient ID+rate ID; ambient 18/22/26°C; rate .025/.05/.075 min⁻¹ |
| Spring | x (mm), y (N) | case 0/1/2: 20/40/60 N/m |
| Rain gauge | x (h), y (mm) | cases 0 steady, 1 first-half, 2 middle-half, 3 hourly pulse |
| Shape cooling | minute (min), temp and ambient (°C), biot (dimensionless) | shape 0 sphere, 1 cube, 2 cylinder; case 3×schedule ID+coefficient ID |
| Shape cooling summary | area (m²), h (W/(m² K)), final (°C) | same shape and case codes |
| Hydrostatic immersion | depth_pct (%), volume_L and exact_volume_L (L), force_N (N), bottom_kPa (kPa), volume_error_L (L) | shape 0 sphere, 1 level cube, 2 tilted cube, 3 vertical cylinder, 4 horizontal cylinder; density (kg/m³), intervals |
| Lag correlation | lag_samples (count, 0.05 s per sample), correlation (dimensionless) | scenario, zero-based trial; blank means undefined |

Shape cooling schedule IDs: 0 constant 20°C, 1 25°C then 15°C, 2 alternating 18°C/25°C; coefficient IDs 0/1/2: 5/10/15 W/(m² K). See laboratory methods for exact interval conventions.

The native record total (15,694) counts actual lines from seven independently rebuilt modules, including summaries. The explorer row total differs because some raw results are pivoted, filtered, or summarized. Do not add these counts together. Native exports have finite fixed-point reporting precision; a rounded zero is not evidence of exact arithmetic.

## Cooling time integration

`cooling-qa/samples.csv`: scenario, cooling_constant_per_min (1/min), method, steps (grid count), step (0-based), time_min, temperature_C (native), analytic_C (closed-form reference), absolute_error_C. `summary.csv` in the same folder: scenario, cooling constant, method, steps, dt_min, final_temperature_C, final_error_C and max_error_C. Errors are derived from the exported native samples, not experimental uncertainty.
