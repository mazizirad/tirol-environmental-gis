# tirol-environmental-gis

> **Portfolio project to demonstrate GIS workflows using open data from Land Tirol; not a commissioned project.**

**Question:** How many hectares of farmland lie in red or yellow natural hazard zones, per Tirol municipality?

*(Full README with German summary, map and web map link follows.)*

## Workflow

```bash
pip install -r requirements.txt
python src/download.py   # ~1.6 GB of open data into data/raw/
python src/prepare.py    # check, repair, reproject to EPSG:31287, write GeoPackage
python src/analyse.py    # run sql/farmland_in_hazard_zones.sql, write results/
```

| Step | File | What it shows |
|---|---|---|
| Download | `src/download.py` | Direct downloads and paging an ArcGIS REST service |
| Check & harmonise | `src/prepare.py`, `docs/data_checks.md` | CRS harmonisation (EPSG:31254 → 31287), geometry repair, overlay |
| Spatial SQL | `sql/farmland_in_hazard_zones.sql` | SpatiaLite SQL on a GeoPackage |
| Metadata | `metadata/` | ISO 19115 / INSPIRE core elements per dataset |

## Data sources

| Dataset | Publisher | Licence |
|---|---|---|
| INVEKOS Feldstücke Österreich 2025-2 | Agrarmarkt Austria (AMA) | CC BY 4.0 |
| WLV Gefahrenzonenplan | Wildbach- und Lawinenverbauung (BMLUK) | no conditions apply |
| Gefahrenzonen BWV Tirol | Land Tirol (tiris) | CC BY 4.0 |
| Gemeindegrenzen Tirol | Land Tirol (tiris) | CC BY 4.0 |
