# Analysis fields and units

| Field | Meaning | Units |
|---|---|---|
| setting | Pennsylvania KSI, England KSI, England fatalities, or US fatalities | category |
| unit | Geographic unit identifier | name |
| period | Nominal two-year level-observation index | index |
| d | Walking mode share | proportion |
| z | Recovered casualty rate in the implementation | casualties/person |
| relative_weight | Area of the original plot marker after shape normalization; a display quantity | squared PDF coordinate units |
| population | Population corresponding to the safety-rate denominator | persons |
| population_15plus | ACS population aged 15 and above | persons |
| w_public | Reconstructed regression population weight | persons |
| workers | ACS B08301 total workers including working at home | persons |
| walkers | ACS B08301 workers whose main work-trip mode is walking | persons |
| fatalities | Pedestrian fatalities in the current Pennsylvania extract | persons |
| serious_injuries | Pedestrians with suspected serious injury in the current extract | persons |
| alpha | Model intercept | model outcome units; dimensionless for log models |
| beta | Principal predictor coefficient | outcome/predictor units; dimensionless for log models |
| se | Conventional WLS standard error of beta | coefficient units |
| t | Coefficient t statistic | dimensionless |
| p | Nominal two-sided coefficient p-value | proportion |
| n | Pooled model observations | count |
| df_resid | Pooled observations minus fitted coefficients | count |
| r2 | Weighted coefficient of determination | dimensionless |

The private data manifest records the files and checksums. No observation values are included in this code-only package.
