# Source provenance and retrieval

- US Census Bureau ACS one-year bulk sequence files: https://www2.census.gov/programs-surveys/acs/summary_file/ — `acquire_census.py` records each URL and SHA-256. B08301 supplies workers/walkers; B01001 supplies population and age bands.
- Department for Transport NTS0318 regional trip rates: https://assets.publishing.service.gov.uk/media/6a9eca63474b8101ece4642f/nts0318.ods — reorganized successor to NTS9903; the retained observation windows are described in METHODS.md.
- ONS regional population estimates, 1971–2019: https://www.ons.gov.uk/file?uri=%2Fpeoplepopulationandcommunity%2Fpopulationandmigration%2Fpopulationestimates%2Fdatasets%2Fpopulationestimatesforukenglandandwalesscotlandandnorthernireland%2Fmid2001tomid2019detailedtimeseries%2Fregionalpopestimatesforenglandandwales19712019.xlsx
- PennDOT public PCIT: https://crashinfo.penndot.pa.gov/PCIT/ — `acquire_pcit.py` preserves request parameters and aggregate responses for pedestrian deaths and suspected serious injuries. These use the public query endpoint, without credentials or private access.
- Original vector plot observations: supplied author manuscript graphics, retained only in the private archive; `recover_vector_data.py` reads their coordinates and marker geometry.
- The archive documents which of the original casualty and vehicle travel series remain unresolved in [Reproduction status](REPRODUCTION_STATUS.md).

## Preparing external inputs

Obtain the agency files directly under each provider's terms. Use a new directory outside the repository for retrieval. Retain an unmodified copy of each source file and record its vintage. The acquisition scripts write files to the directory identified by `WINGROVE_DATA_ROOT`. Keep this separate from any archived inputs.

- `python src/acquire_census.py` retrieves one-year sequences and geography files for Pennsylvania, California and Wyoming and writes `census_acquisition.json`. Check the ten annual entries for retrieval errors. ACS B08301 includes workers at home in its total. B01001 supplies age bands.
- Save the NTS workbook as `nts0318.ods` and the ONS workbook as `ons_regions_1971_2019.xlsx`. The preparation script reads `NTS0318a_trips` and `Table 4` respectively.
- The optional `src/acquire_pcit.py` script needs a county lookup in `pcit_counties.json` with fields `county` (upper-case county name) and `id` (PennDOT county identifier). It requests 2010–2019 person counts separately for pedestrian deaths and suspected serious injuries for the fixed 16 counties. It writes query parameters and responses. The reconstruction uses the two response files named in `inputs_required.json`.
- The full run uses an external `source_figures/` directory. The four files `basepenn.pdf`, `baseksi.pdf`, `baseengland.pdf` and `baseus.pdf` preserve the original observations. The figure runner also requires the corresponding eight files with prefixes `sin` and `nis2`. The public agency files cannot supply these plot objects.
- The external validation file `expected_coefficients.csv` contains the fields `setting,test,reported,rounding_tolerance`. The test names are `levels`, `log_levels`, `contemporaneous`, `lag1` and `lag2`. The figure runner also reads this file.
- The external input checksum manifest has one line per input with a SHA-256 digest, two spaces and a path relative to the input directory. It excludes the manifest itself. Keep data, validation targets and manifests separate from the code.

Access the [US fatality reporting system](https://www.nhtsa.gov/research-data/fatality-analysis-reporting-system-fars) and [UK road safety data](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data) through the agencies. The model scripts use the archived casualty rates. The public source descriptions document provenance and the separate checks.
