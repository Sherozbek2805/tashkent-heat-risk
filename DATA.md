# Data

All inputs are public. The table lists what each file is, where it comes from and how it was processed.

## Input files (`data/`)

| File | Content | Source | Year | Processing | License |
|---|---|---|---|---|---|
| `mahallas_2023.gpkg` | 585 mahalla polygons with official resident counts, area (ha), building and school counts; plus WorldPop zonal sums and mahalla-mean LST added by the author | Boundaries and counts: Tashkent City Administration geoportal (openmap.tashkent.uz, layer 1652), exported as GeoJSON (the portal's KML export keeps only the polygon id; the GeoJSON export carries name, district, area and num_people). Re-downloaded 2026-12-10: identical file, all 585 counts match (total 2,947,663) | 2023 | Reprojected from EPSG:4326 to EPSG:32642. Personal data in the source layer (names and phone numbers of officials) removed. | Source: public portal, terms not stated. Added columns: CC BY 4.0 |
| `lst_clipped_mahallas.tif` | Median summer land surface temperature, °C, 30 m | Landsat 8/9 Collection 2 Level-2 (USGS), via Google Earth Engine | 1 Jun – 14 Sep 2025 | `gee/tashkent_composites.js`, clipped to the mahallas | Landsat: public domain (USGS) |
| `ndvi_clipped_mahallas.tif` | NDVI (B8, B4), 10 m | Sentinel-2 Level-2A harmonized (Copernicus), via Google Earth Engine | same | same | Contains modified Copernicus Sentinel data 2025 |
| `Tashkent_NDBI_2025.tif` | NDBI (B11, B8), 20 m | same | same | same, not clipped | same |

District age structure (children 0–2 and 3–5, residents 65+) is typed into the notebook (§1.3) from the
National Statistics Committee open data portal (https://stat.uz/en/official-statistics/demography), permanent
population, 2023 column: indicators 2.01.02.0006 (0–2), 2.01.02.3410 (3–5) and 2.01.02.0019 (65+); total
2.01.02.0001. The tables were downloaded on 2026-12-10 (portal date 12 Nov 2026); copies are in `data/stat_uz/`.
The 2023 district figures add up exactly to the published city row. The portal revises past years, so later
downloads may differ from these copies.

WorldPop R2025A v1 (100 m, 2025; constrained total population, doi:10.5258/SOTON/WP00839, and age–sex layers, doi:10.5258/SOTON/WP00841; CC BY 4.0)
was summed per mahalla in QGIS. The results are the columns `densitysum`, `density_per_mahalla`, `younger_share`
and `older_share`. The paper tests these columns and rejects them; they are not used in the index.

**GitHub vs Zenodo:** GitHub stores the gpkg and the LST raster. The NDVI raster (33 MB) and the NDBI raster (93 MB)
are only in the Zenodo archive (https://doi.org/10.5281/zenodo.25073257), because of GitHub's file-size limits.

## Columns of `mahallas_2023.gpkg`

| Column | Meaning |
|---|---|
| `id` | Mahalla identifier from the geoportal |
| `district_oz`, `name_oz` | District and mahalla name (Uzbek, Latin script) |
| `area` | Polygon area, hectares |
| `num_people` | Official resident count, 2023 |
| `num_schools`, `num_kingart` | Schools and kindergartens |
| `mndom`, `apart` | Multi-storey buildings and private houses |
| `lstmean` | Mahalla-mean LST, °C (QGIS Zonal Statistics) |
| `densitysum` | WorldPop population sum |
| `density_per_mahalla` | WorldPop density, people per ha |
| `younger_share`, `older_share` | WorldPop child and 65+ shares (tested and rejected in the paper) |

## Main output: `outputs/mahallas_results.csv`

One row per mahalla. The most useful columns:

| Column | Meaning |
|---|---|
| `dens_off` | Official density, people per ha |
| `ndvi_mean`, `ndbi_mean` | Mahalla-mean NDVI and NDBI |
| `c_off`, `e_off` | District share under 6 and 65+ (official, 2023) |
| `H`, `E`, `V` | Normalized hazard, exposure and vulnerability (0–1, baseline specification) |
| `HEV` | Composite heat-risk index, (H + E + V) / 3 |
| `rank_med`, `rank_sd` | Median rank and rank SD across the six specifications (1 = highest risk) |
| `oat_rank_med`, `oat_rank_sd` | The same across the weighting sweep |
| `profile` | Median-split profile, e.g. `H+ E− V+` |
