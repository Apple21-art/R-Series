# RocketLab R313 — research evidence audit

## Scope and procedure
Read the supplied standalone Kru program and the compressed archive without executing its flight solver. Enumerate and hash every regular archive member. Compare the separately supplied Kru program and dashboard to the corresponding archive members. Review the archive README's declared assumptions and validation limitations against the displayed dashboard. No performance sweep, damage simulation, or physical validation was performed.

## Findings
- Both separately supplied files match their archived counterparts exactly. See `RocketLab-R313-Provenance.json` for SHA-256 records.
- The archive contains seven modular Kru source files, six test entry points, a combined source file, three STL meshes, an executable and generated report/graphics. The existence of tests is not evidence that they passed in this audit.
- The dashboard depicts unequal model lengths. Therefore, the displayed comparison is not a controlled test of profile alone.
- The dashboard's pressure-map condition is distinct from the displayed trajectory conditions. It must not be interpreted as a measured trajectory pressure map.
- The README identifies zero angle of attack, heuristic transonic treatment, simplified subsonic modeling, omitted interactions and slight wetted-area overcounting. It explicitly reports no wind-tunnel or flight-data validation.
- The README describes agreement with numerical replicas; these are author-reported checks, not independent reruns in this audit. Agreement with another implementation does not establish agreement with physical reality.

## Coverage and evidence status
| Category | Status |
|---|---|
| Archive readability | Checked |
| File identity / provenance | Checked |
| Existing calculation and plotting routines | Present in source |
| Numerical test entry points | Present, not executed |
| Controlled geometry comparison | Not established for this archive |
| Physical validation | Not established |
| Wind, rainfall, heating, damage and coupled structural/stability claims | Not established by the submitted evidence |
| Universal optimality | Not established |

## Science fair evidence standard
Report the difference between analytical calculations, simulated data, physical measurements and untested hypotheses. Document assumptions and units, preserve raw data and version identifiers, and report uncertainty and applicability limits. Use separate stationary, non-flight specimens for safe educational fluid and materials experiments. Do not describe the submitted dashboard as experimental flight evidence or claim an optimal flight design from it.

## References
- NASA Glenn Research Center. (n.d.). *Overview of CFD verification & validation*. https://www.grc.nasa.gov/www/wind/valid/tutorial/overview.html
- NASA Glenn Research Center. (n.d.). *Verification assessment*. https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html
- NASA Glenn Research Center. (n.d.). *Validation assessment*. https://www.grc.nasa.gov/www/wind/valid/tutorial/valassess.html
- National Institute of Standards and Technology. (2003). *NIST/SEMATECH engineering statistics handbook, chapter 2: Measurement process characterization*. https://www.nist.gov/publications/nistsematech-engineering-statistics-handbook-chapter-2-measurement-process
- RocketLab R313. (n.d.). *README.md, rocketlab.kru and dashboard.png* [User-supplied project archive].
