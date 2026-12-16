# Farmland in natural hazard zones, Tirol

> **Kurzfassung (DE):** Dieses Projekt ermittelt mit offenen Geodaten, wie viel landwirtschaftliche Fläche (INVEKOS-Feldstücke 2025) in Tirol in roten und gelben Gefahrenzonen liegt (Wildbach, Lawine, Hochwasser), ausgewertet je Gemeinde. Der Workflow umfasst Download, Datenprüfung und CRS-Harmonisierung in Python, räumliche SQL-Abfragen auf einer GeoPackage-Datenbank, Metadaten nach ISO 19115 / INSPIRE sowie eine Karte in QGIS und eine interaktive Webkarte. Ergebnis: rund 14.300 ha (3 %) der landwirtschaftlichen Fläche Tirols liegen in Gefahrenzonen, davon etwa 3.400 ha in roten Zonen.

**Portfolio project to demonstrate GIS workflows using open data from Land Tirol; not a commissioned project.**

![Farmland in natural hazard zones by municipality, Tirol](maps/farmland_hazard_map.png)

**Interactive web map:** https://mazizirad.github.io/tirol-environmental-gis/

## Question and result

*How many hectares of farmland lie in red or yellow natural hazard zones, per Tirol municipality?*

Of about 481,000 ha of farmland declared in INVEKOS 2025 in Tirol (alpine pastures included),
**about 3,400 ha lie in red zones and 10,900 ha in yellow zones** (3.0 % in total).
270 of 277 municipalities have at least some farmland in a hazard zone.
Large mountain municipalities have the most hectares affected; in Inn and Ziller valley
municipalities such as Strass im Zillertal, Stumm, Fügen and Radfeld, more than half of all
farmland lies in a zone.

| Municipality | District | Farmland (ha) | Red zone (ha) | Yellow zone (ha) | Share (%) |
|:--|:--|--:|--:|--:|--:|
| Matrei in Osttirol | Lienz | 11,243 | 82 | 239 | 2.9 |
| Kundl | Kufstein | 597 | 109 | 186 | 49.4 |
| Neustift im Stubaital | Innsbruck-Land | 10,187 | 132 | 139 | 2.7 |
| Schmirn | Innsbruck-Land | 2,629 | 202 | 68 | 10.3 |
| St. Johann in Tirol | Kitzbühel | 2,566 | 12 | 254 | 10.4 |

Full table: [`results/farmland_in_hazard_zones.csv`](results/farmland_in_hazard_zones.csv).

**Limits.** Hazard zone plans cover settled areas, not the whole of Tirol, so "not in a zone"
does not mean "safe". Where red and yellow zones overlap, the area counts as red only.
INVEKOS shows declared parcels, not all agricultural land.

## Workflow

```bash
pip install -r requirements.txt
python src/download.py    # ~1.6 GB of open data into data/raw/
python src/prepare.py     # check, repair, reproject to EPSG:31287, write GeoPackage
python src/analyse.py     # run the spatial SQL, write results/
python src/make_maps.py   # static map (maps/) and web map (docs/index.html)
```

| Step | Files | Skills shown |
|---|---|---|
| Download | `src/download.py` | Direct INSPIRE downloads; paging an ArcGIS REST FeatureServer |
| Check & harmonise | `src/prepare.py`, [`docs/data_checks.md`](docs/data_checks.md) | Geometry validation and repair, CRS harmonisation (EPSG:31254 → EPSG:31287), clipping, overlay, dissolve |
| Spatial database & SQL | [`sql/farmland_in_hazard_zones.sql`](sql/farmland_in_hazard_zones.sql) | SpatiaLite SQL (`ST_Intersection`, `ST_Area`, MBR prefilter) on a GeoPackage |
| Metadata | [`metadata/`](metadata/) | ISO 19115 / INSPIRE core elements, lineage and data quality per dataset |
| Desktop GIS | [`maps/build_qgis_project.py`](maps/build_qgis_project.py) | PyQGIS: builds a styled QGIS project |
| WebGIS | `src/make_maps.py`, `docs/index.html` | Leaflet web map (folium) on basemap.at, published with GitHub Pages |

The output GeoPackage `data/processed/tirol_hazard_farmland.gpkg` holds the layers
`municipalities`, `farmland`, `hazard_zones`, `hazard_summary` and `municipality_exposure`,
all in EPSG:31287 (MGI / Austria Lambert). The SQL can also be run in QGIS → DB Manager.

## Data sources

All datasets are open data and download directly, with no registration.
Accessed 2026-12-16 via [data.gv.at](https://www.data.gv.at).

| Dataset | Publisher | Licence | Attribution |
|---|---|---|---|
| INVEKOS Feldstücke Österreich 2025-2 | Agrarmarkt Austria (AMA) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Datenquelle: AMA – INVEKOS Feldstücke 2025 |
| WLV Gefahrenzonenplan | Wildbach- und Lawinenverbauung (BMLUK) | INSPIRE: no conditions apply | Datenquelle: WLV / BMLUK |
| Gefahrenzonen BWV Tirol | Land Tirol (tiris) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Datenquelle: Land Tirol – data.tirol.gv.at |
| Gemeindegrenzen Tirol | Land Tirol (tiris) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Datenquelle: Land Tirol – data.tirol.gv.at |
| Web map base layer | [basemap.at](https://basemap.at) | CC BY 4.0 | basemap.at |

## Author

Mina Azizi Rad, Dr. rer. nat. (soil biogeochemistry).
