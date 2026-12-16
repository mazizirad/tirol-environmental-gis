"""Run the SQL analysis and save the result as a map layer and a table.

Input : data/processed/tirol_hazard_farmland.gpkg (from src/prepare.py)
Output: layer "municipality_exposure" in the same GeoPackage (for mapping in
        ArcGIS Pro / QGIS) and results/farmland_in_hazard_zones.csv

Usage:
    python src/analyse.py
"""

from __future__ import annotations

from pathlib import Path

import pyogrio

ROOT = Path(__file__).resolve().parents[1]
GPKG = ROOT / "data" / "processed" / "tirol_hazard_farmland.gpkg"
SQL = ROOT / "sql" / "farmland_in_hazard_zones.sql"
CSV = ROOT / "results" / "farmland_in_hazard_zones.csv"


def main() -> None:
    sql = SQL.read_text(encoding="utf-8")
    # GDAL's SQLite dialect gives SpatiaLite functions (ST_Intersection, ST_Area, ...)
    result = pyogrio.read_dataframe(GPKG, sql=sql, sql_dialect="SQLITE")
    result = result.set_crs("EPSG:31287", allow_override=True)

    result.to_file(GPKG, layer="municipality_exposure", driver="GPKG")
    CSV.parent.mkdir(parents=True, exist_ok=True)
    result.drop(columns="geometry").to_csv(CSV, index=False)

    total = result[["farmland_ha", "red_zone_ha", "yellow_zone_ha"]].sum()
    print(f"municipalities: {len(result)}")
    print(f"farmland in Tirol: {total.farmland_ha:,.0f} ha")
    print(f"in red zones:      {total.red_zone_ha:,.0f} ha")
    print(f"in yellow zones:   {total.yellow_zone_ha:,.0f} ha")


if __name__ == "__main__":
    main()
