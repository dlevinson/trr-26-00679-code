# Safety in Numbers and Numbers in Safety

## Reproduction code

David J. Wingrove and David M. Levinson. *Safety in Numbers and Numbers in Safety: Measuring the Bidirectional Relationship Between Pedestrian Safety and Demand in the United States and England*. Transportation Research Record, manuscript 26-00679, under review.

Do changes in pedestrian casualty rates help predict later changes in walking share? These scripts implement the population-weighted models for 2010–2019. They compare levels, changes over the same interval and changes two or four years apart. The conditional prediction models account for past changes in walking share.

[Methods](docs/METHODS.md) · [Inputs and sources](docs/SOURCES.md) · [Field definitions](docs/CODEBOOK.md) · [Reproduction status](docs/REPRODUCTION_STATUS.md)

### Figure A2(a) in the second revision

The manuscript cites [v1.0.0](https://github.com/dlevinson/trr-26-00679-code/releases/tag/v1.0.0). To regenerate the figures as submitted in R2, run the figure script on `main` with the original inputs. It restores the lowest vertical tick in Figure A2(a) to −3 × 10⁻⁵ and removes hidden copies of the old labels from the scatterplot legends. The observations, fitted lines and model scripts are unchanged.

### What you can run

The public release contains the scripts, software versions, source guide and field definitions. Obtain data directly from the relevant providers under their terms. The authors have no permission to redistribute the assembled inputs. The original vector graphics, agency snapshots, analysis records, validation targets and numerical output files are excluded.

- Anyone can check the installation and verify the code files without data.
- With a correctly formatted panel of your own, run the existing bivariate and conditional models using the instructions below.
- Reproducing the archived tables and figures requires the original external inputs. The source guide describes which parts can be reconstructed from agency data and which depend on the archived plots.

### Install and verify

Use Python 3.12 in a new environment. Run these commands at the repository root on macOS or Linux.

    python3.12 -m venv ../sin-nis-env
    . ../sin-nis-env/bin/activate
    python -m pip install -r requirements.txt
    python tools/check_installation.py
    python tools/check_release_boundary.py

The installation check verifies file checksums, dependency versions, imports and command-line help. It reads no study data and fits no models.

### Run the models on an external panel

Create a new directory outside the repository. Place your own `reconstructed_levels.csv` there, following the [panel layout](docs/METHODS.md). Each area must have all five periods. Rates and shares use proportions. The log models require positive values. The scripts write results to this directory, so use a fresh working copy.

    export WINGROVE_WORK_ROOT=/absolute/path/to/new-work-directory
    python src/refit_existing.py
    python src/fit_prediction_checks.py

### Run the archived reconstruction

For users with authorised access to the original inputs, supply a directory with the files listed in [the input guide](docs/SOURCES.md) and its `SHA256SUMS.txt`. Each command requires its own new output directory outside the input directory and repository. The numerical runner creates symbolic links to the original inputs and verifies the checksums before fitting.

    python run_reproduction.py --data-root /path/to/inputs --work-root /path/to/new-model-run
    python run_figures.py --data-root /path/to/inputs --work-root /path/to/new-figure-run

The first command runs the six stages in [the methods guide](docs/METHODS.md). The second prepares sixteen figures using the original graphics and coefficient targets. Store both output directories privately.

### Citation and reuse

Cite the authors, manuscript and software version using [CITATION.cff](CITATION.cff). The authors provide the code under the [MIT licence](LICENSE) and the documentation under [CC BY 4.0](LICENSES.md). The licences cover the authors’ work in this repository. Agency data and third-party software retain their own terms.
