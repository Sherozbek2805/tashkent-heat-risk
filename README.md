# Tashkent heat-risk index (Hazard–Exposure–Vulnerability)

Code and data for the paper:

> S. Uktamov. *Where does heat risk concentrate across Tashkent at the neighborhood scale, and how do
> constructional choices affect the heat risk index?* (2026, under review). Preprint: https://doi.org/10.31223/X5ZR7B. Archived code and data: https://doi.org/10.5281/zenodo.25073257

The study builds a heat-risk index for Tashkent's 585 mahallas (neighborhood administrative units)
from three components defined by the IPCC framework:

- **Hazard:** mahalla-mean land surface temperature (Landsat 8/9, summer 2025).
- **Exposure:** official 2023 population density, log-transformed.
- **Vulnerability:** district-level share of residents under 6 and aged 65 or over (2023).

It then tests how the ranking changes across six specifications and a one-at-a-time weighting sweep. It also
checks whether WorldPop gridded population and age–sex layers can replace administrative data at this scale.
Correlations between spatially autocorrelated variables use the Clifford–Dutilleul modified t-test.

## Contents

| Path | What it is |
|---|---|
| `hev_pipeline.ipynb` | The full analysis: every number, table and figure in the paper |
| `gee/tashkent_composites.js` | Google Earth Engine script that produces the LST, NDVI and NDBI rasters |
| `scripts/pipeline_figure.py` | Draws the analysis-pipeline figure (Figure 2) |
| `data/` | Input data; see [`DATA.md`](DATA.md) |
| `outputs/` | Mahalla-level results (`mahallas_results.csv`, `.gpkg`) and claim tests, written by the notebook |
| `figs/` | Figures written by the notebook |
| `requirements.txt` | Python packages, with the exact versions used |

## How to run

1. Install Python 3.13, then create an environment:

   ```
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt      (Windows)
   .venv/bin/python -m pip install -r requirements.txt          (macOS/Linux)
   ```

2. Make sure the four input files are in `data/`. The two large rasters are in the Zenodo archive only (see `DATA.md`).
3. Open `hev_pipeline.ipynb` from this folder and run all cells. On a laptop this takes about 5 minutes.

To regenerate the rasters themselves, paste `gee/tashkent_composites.js` into the Earth Engine Code Editor and run the
three exports. Then clip them to the mahalla polygons and compute the mahalla-mean LST with QGIS Zonal Statistics
(column `lstmean`).

## License

Code: MIT (see `LICENSE`). Derived data (`outputs/`): CC BY 4.0. Source data keep their own licenses (see `DATA.md`).

## Citation

See `CITATION.cff`. Please cite the paper if you use the code or the derived data.
