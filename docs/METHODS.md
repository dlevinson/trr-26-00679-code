# Model inputs and sequence

## Panel layout

The external CSV has one row per setting, area and period. Use the following header.

    setting,unit,period,d,z,w_public

- `setting` uses `penn` for Pennsylvania counties, `ksi` for English regions with deaths and serious injuries, `england` for English regions with deaths alone, and `us` for the states and District of Columbia.
- `unit` identifies the area consistently across periods. Each area has periods 1 through 5 in date order starting in 2010/11 and ending in 2018/19. Every area has one observation at each period.
- `d` is the share of workers walking to work in the US and Pennsylvania, or the share of trips made on foot in England. `z` in the CSV is the casualty rate per resident. The paper uses the symbols c or f for this rate and z for the period index.
- `w_public` gives the population corresponding to the casualty rate. The state series uses residents aged 15 or older. The county and regional rates cover all ages. The estimation scripts apply the timing rules below.

## Six stages of the archived run

1. `recover_vector_data.py` reads the four original vector plots of levels. It locates the axes, reads successive groups of markers in period and area order, corrects marker geometry for each symbol and maps the centre to values on the original axes. The code specifies axis limits, area lists and the shape corrections.
2. `prepare_reconstruction.py` matches the plotted values to population and travel sources. It calculates annual ratios before averaging in pairs. England uses rolling NTS trip ratios. The first observation averages 2009/10 and 2010/11. Consecutive nominal observations share a survey year. The code obtains county and regional populations from ACS and ONS tables. For US weights it reverses the marker area scaling of 50 to 500 using the extrema of the Wyoming and California two-year populations aged 15 and over.
3. `refit_existing.py` estimates linear and logarithmic regressions of casualty rate on walking share (Test 1), a regression of casualty-rate change on the same period's walking-share change (Test 2) and regressions of walking-share change on casualty-rate change one or two periods earlier (Test 3A).
4. `fit_prediction_checks.py` fits the selected casualty-rate lag alongside prior walking-share changes (Test 3B). The two-year model includes the first walking lag. The four-year model includes the first two walking lags. Both use changes 3 and 4 as outcomes. The coefficient test concerns the selected casualty-rate lag conditional on the walking history.
5. `check_reported_coefficients.py` compares all bivariate slopes against the reported values and rounding tolerances supplied in an external validation file. These targets enter after estimation.
6. `verify_pennsylvania_public.py` separately combines pedestrian deaths and suspected serious injuries for each selected county and year. It divides by population before averaging years in pairs and keeps these results separate from the archived fits.

## Weights and inference

Test 1 uses each two-year population. Test 2 uses the population at the end of the change interval in Pennsylvania and the US and the mean of the two endpoint populations in England. Test 3A uses the mean population across the later walking-change interval. Test 3B uses that interval's ending population. All fits include a constant. Conventional weighted least squares standard errors assume independent observations. The p-values are exploratory. Areas recur, adjacent changes share observations and the models examine several outcomes and lags.
