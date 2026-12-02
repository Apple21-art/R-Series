# Physical measurement validation — general classroom instruments

## Purpose
This laboratory accepts independent, repeated observations under one fixed condition and compares their mean against a declared reference value. It is a general measurement-statistics tool, not a vehicle model. No new physical data have been acquired. The bundled thermometer example is synthetic and must not be submitted as measured evidence.

## Procedure
1. Choose one safe classroom quantity, such as room-temperature readings of a thermometer. Record the instrument, resolution, calibration source, location, date, unit and reference value independently. For a reference with non-negligible uncertainty, include its standard uncertainty in the combined Type B input only if independent of the other Type B components.
2. Stabilize conditions, then acquire independent replicate readings. Repeatedly copying a display value, or treating correlated points in a time series as independent observations, is not replication. Record all values, including unexpected readings, and document any predeclared exclusion rules.
3. Copy `blank.csv`, enter one reading per row, and retain the original data and metadata. Do not mix conditions or units in one file.
4. Determine the Type B **standard** uncertainty (not simply a manufacturer's tolerance). For example, rounding to a display step d with uniform rounding error gives d/sqrt(12) if the rectangular assumption is justified. Document the distribution and calibration assumptions. Do not set uncertainty to zero merely because it is unknown.
5. Run the native adapter from this directory on Linux x86-64:

```sh
python3 analyze.py readings.csv --reference 20 --type-b 0.1 --unit C --label "Temperature check" --output observations.json
```

The numeric reference and uncertainty in this command are illustrative; substitute defensible values. Open the measurement viewer and load `observations.json`. Retain this file, the CSV, instrument metadata and the verification record in the research notebook.

6. Report the sample mean, sample standard deviation, Type A standard uncertainty, supplied Type B uncertainty, combined standard uncertainty, and signed difference from the reference. Compare the difference and uncertainty without treating the latter as a formal pass/fail limit. A combined standard uncertainty is not a 95% confidence interval. Unknown correlation, calibration bias and model uncertainty are not automatically accounted for.

## Computation and validation
Kru R314 performs Welford's online mean and variance, sample standard deviation (n−1 denominator), standard uncertainty of the mean (s/sqrt(n)), independent root-sum-square combination with a supplied Type B uncertainty, and signed difference from the reference. Python validates and transports fixed-point inputs, labels outputs and independently verifies the kernel; the browser only displays results. Input and output resolution are 0.0001 units. The supported range is −1000 to +1000 per reading/reference, 0 to 1000 for Type B uncertainty, and 2–1000 readings. Rescale larger values and document the scale. The native test suite uses deterministic synthetic test cases; it does not establish calibration or physical validity.

## Sources
- National Institute of Standards and Technology. (n.d.). *NIST TN 1297: 3. Type A evaluation of standard uncertainty*. https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-3-type-evaluation-standard-uncertainty
- National Institute of Standards and Technology. (n.d.). *NIST TN 1297: 4. Type B evaluation of standard uncertainty*. https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-4-type-evaluation-standard-uncertainty
- National Institute of Standards and Technology. (n.d.). *NIST TN 1297: 5. Combined standard uncertainty*. https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-5-combined-standard-uncertainty
