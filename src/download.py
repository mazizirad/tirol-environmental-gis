"""Download the raw open datasets used in this project.

All sources are direct downloads with no registration (see README, "Data sources").
Files go to data/raw/. Existing files are skipped, so the script can be re-run.

Usage:
    python src/download.py
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

TIRIS_REST = "https://services3.arcgis.com/hG7UfxX49PQ8XkXh/arcgis/rest/services"

# Zipped GeoPackages offered as direct downloads (INSPIRE download services).
ZIP_SOURCES = {
    # Wildbach- und Lawinenverbauung (WLV / BMLUK): torrent and avalanche hazard zones
    "wlv_gefahrenzonen": "https://inspire.lfrz.gv.at/000901/ds/WLV_GZP_GPKG.zip",
    # AMA INVEKOS field parcels (Feldstücke), Austria, 2025 (second release). ~1.3 GB.
    "invekos_feldstuecke_2025": (
        "https://inspire.lfrz.gv.at/009501/ds/inspire_feldstuecke_2025-2_polygon.gpkg.zip"
    ),
}

# Land Tirol (tiris) feature services, downloaded as GeoJSON pages.
TIRIS_LAYERS = {
    "tiris_gemeindegrenzen": "Gemeindegrenzen",
    "tiris_gefahrenzonen_bwv": "Gefahrenzonen",
}


def download_file(url: str, target: Path, chunk: int = 1 << 20) -> None:
    if target.exists():
        print(f"skip  {target.name} (exists)")
        return
    print(f"get   {url}")
    tmp = target.with_suffix(target.suffix + ".part")
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for block in r.iter_content(chunk):
                f.write(block)
    tmp.rename(target)


def unzip(zip_path: Path, out_dir: Path) -> None:
    if out_dir.exists() and any(out_dir.iterdir()):
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(out_dir)


def download_tiris_layer(service: str, target: Path, page: int = 1000) -> None:
    """Page through an ArcGIS FeatureServer layer and save it as one GeoJSON file.

    Geometry is requested in the service's native CRS (EPSG:31254, MGI / Austria GK West)
    so that no reprojection happens on the server side.
    """
    if target.exists():
        print(f"skip  {target.name} (exists)")
        return
    url = f"{TIRIS_REST}/{service}/FeatureServer/0/query"
    features, offset = [], 0
    while True:
        params = {
            "where": "1=1",
            "outFields": "*",
            "outSR": 31254,
            "f": "geojson",
            "resultOffset": offset,
            "resultRecordCount": page,
            "orderByFields": "OBJECTID",
        }
        r = requests.get(url, params=params, timeout=120)
        r.raise_for_status()
        batch = r.json().get("features", [])
        features.extend(batch)
        if len(batch) < page:
            break
        offset += page
    fc = {
        "type": "FeatureCollection",
        # GeoJSON officially means WGS84; the crs member records that these
        # coordinates are EPSG:31254, and GDAL honours it when reading.
        "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::31254"}},
        "features": features,
    }
    target.write_text(json.dumps(fc), encoding="utf-8")
    print(f"saved {target.name}: {len(features)} features")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in ZIP_SOURCES.items():
        zip_path = RAW / f"{name}.zip"
        download_file(url, zip_path)
        unzip(zip_path, RAW / name)
    for name, service in TIRIS_LAYERS.items():
        download_tiris_layer(service, RAW / f"{name}.geojson")


if __name__ == "__main__":
    main()
