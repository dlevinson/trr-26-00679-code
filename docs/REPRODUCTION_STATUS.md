# Scope of the reconstruction

The authors checked the six-stage reconstruction against the archived observations in October 2026. The code in this release implements that reconstruction. The original estimation script was unavailable.

- All 20 bivariate slopes match the printed coefficients to table precision. The eight conditional prediction tests use the same two outcome periods in each area and the specified walking-history controls.
- The American Community Survey (ACS) worker shares for the selected Pennsylvania counties and National Travel Survey (NTS) trip shares for the English regions match the original plot coordinates to the precision of the graphics.
- A separate PennDOT extraction uses pedestrian deaths and suspected serious injuries. The casualty counts differ from the series underlying the plots. The reason remains unresolved. The Pennsylvania associations keep their directions at both lags.
- The US and English casualty series rely on the original plots. Independent reconstruction from the original FARS and STATS19 extracts remains open. The supplementary vehicle travel series and its population adjustment are undocumented. The archive covers the bivariate and conditional prediction models.
- The 16 Pennsylvania counties are listed in the recovery script. The original records identify the counties but leave the full inclusion rule undocumented. England includes all nine regions.

The figure runner uses twelve original vector plots, source labels and coefficient targets. It creates sixteen figures in a separate output directory. Exact recovery depends on the ordering, geometry and axes of the original plots. Journal renderings can change these features.
