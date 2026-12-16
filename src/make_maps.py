"""Make the static map (maps/farmland_hazard_map.png) and the interactive
web map (docs/index.html, served with GitHub Pages).

Input : layers municipality_exposure and hazard_summary in
        data/processed/tirol_hazard_farmland.gpkg (from src/analyse.py)

Usage:
    python src/make_maps.py
"""

from __future__ import annotations

from pathlib import Path

import folium
import geopandas as gpd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
GPKG = ROOT / "data" / "processed" / "tirol_hazard_farmland.gpkg"
PNG = ROOT / "maps" / "farmland_hazard_map.png"
HTML = ROOT / "docs" / "index.html"

ATTRIBUTION = ("Data: AMA INVEKOS 2025 (CC BY 4.0); WLV/BMLUK hazard zone plans; "
               "Land Tirol – data.tirol.gv.at (CC BY 4.0)")
BINS = [0, 10, 50, 100, 200, 300]
COLOURS = ["#f7f4f0", "#fde0c5", "#f9b384", "#ec7c4f", "#c4432b", "#7f1d1d"]


def load() -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    gem = gpd.read_file(GPKG, layer="municipality_exposure")
    gem["hazard_ha"] = gem["red_zone_ha"] + gem["yellow_zone_ha"]
    zones = gpd.read_file(GPKG, layer="hazard_summary")
    return gem, zones


def colour_for(value: float) -> str:
    for upper, colour in zip(BINS[1:], COLOURS):
        if value <= upper:
            return colour
    return COLOURS[-1]


def static_map(gem: gpd.GeoDataFrame) -> None:
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    gem.plot(ax=ax, color=[colour_for(v) for v in gem.hazard_ha],
             edgecolor="#8a8a8a", linewidth=0.3)
    # Label the five most affected municipalities.
    for _, row in gem.nlargest(5, "hazard_ha").iterrows():
        p = row.geometry.representative_point()
        ax.annotate(f"{row.gem_name}\n{row.hazard_ha:.0f} ha", (p.x, p.y), ha="center",
                    fontsize=7, color="#1f1f1f",
                    bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "none", "alpha": 0.8})
    labels = [f"≤ {BINS[1]} ha"] + [f"{a}–{b} ha" for a, b in zip(BINS[1:-1], BINS[2:])] \
        + [f"> {BINS[-1]} ha"]
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c, ec="#8a8a8a", lw=0.3) for c in COLOURS]
    ax.legend(handles, labels, title="Farmland in red or\nyellow hazard zones",
              loc="lower left", fontsize=8, title_fontsize=8, frameon=False)
    ax.set_title("Farmland in natural hazard zones by municipality, Tirol",
                 loc="left", fontsize=13, fontweight="bold")
    ax.text(0, -0.04, ATTRIBUTION + ". CRS: EPSG:31287.", transform=ax.transAxes,
            fontsize=6.5, color="#555555")
    ax.set_axis_off()
    PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(PNG, bbox_inches="tight")
    plt.close(fig)


def web_map(gem: gpd.GeoDataFrame, zones: gpd.GeoDataFrame) -> None:
    gem = gem.copy()
    gem["geometry"] = gem.simplify(50)
    gem = gem.to_crs(4326)
    zones = zones.copy()
    zones["geometry"] = zones.simplify(25)
    zones = zones.to_crs(4326)

    m = folium.Map(location=[47.2, 11.4], zoom_start=8, tiles=None)
    # 5 decimals (~1 m) keep the HTML small enough for GitHub Pages.
    gem["geometry"] = gem.set_precision(0.00001, mode="pointwise")
    zones["geometry"] = zones.set_precision(0.00001, mode="pointwise")
    folium.TileLayer(
        "https://mapsneu.wien.gv.at/basemap/bmapgrau/normal/google3857/{z}/{y}/{x}.png",
        attr='<a href="https://basemap.at">basemap.at</a> (CC BY 4.0)', name="basemap.at",
        max_zoom=19,
    ).add_to(m)

    folium.GeoJson(
        gem[["gem_name", "district", "farmland_ha", "red_zone_ha", "yellow_zone_ha",
             "pct_farmland_in_hazard_zones", "hazard_ha", "geometry"]],
        name="Farmland in hazard zones (ha)",
        style_function=lambda f: {"fillColor": colour_for(f["properties"]["hazard_ha"]),
                                  "color": "#777777", "weight": 0.5, "fillOpacity": 0.8},
        highlight_function=lambda f: {"weight": 2, "color": "#000000"},
        tooltip=folium.GeoJsonTooltip(
            fields=["gem_name", "district", "farmland_ha", "red_zone_ha",
                    "yellow_zone_ha", "pct_farmland_in_hazard_zones"],
            aliases=["Municipality", "District", "Farmland (ha)", "In red zones (ha)",
                     "In yellow zones (ha)", "Share of farmland (%)"],
        ),
    ).add_to(m)

    folium.GeoJson(
        zones[["gem_id", "zone", "geometry"]],
        name="Hazard zones (red / yellow)",
        style_function=lambda f: {
            "fillColor": "#d62728" if f["properties"]["zone"] == "red" else "#f2c80f",
            "color": "none", "fillOpacity": 0.6},
        show=False,
    ).add_to(m)

    legend = "".join(
        f'<div><span style="background:{c};width:14px;height:10px;display:inline-block;'
        f'border:1px solid #999;margin-right:6px"></span>{l}</div>'
        for c, l in zip(COLOURS, [f"≤ {BINS[1]}"] + [f"{a}–{b}" for a, b in
                                                     zip(BINS[1:-1], BINS[2:])] + [f"> {BINS[-1]}"]))
    m.get_root().html.add_child(folium.Element(
        '<div style="position:fixed;bottom:30px;left:10px;z-index:9999;background:white;'
        'padding:8px 10px;font:12px sans-serif;box-shadow:0 1px 4px rgba(0,0,0,.3)">'
        "<b>Farmland in hazard zones (ha)</b>" + legend +
        f'<div style="margin-top:6px;color:#666;max-width:260px">{ATTRIBUTION}. '
        "Portfolio project, not a commissioned project.</div></div>"))
    folium.LayerControl(collapsed=False).add_to(m)
    HTML.parent.mkdir(parents=True, exist_ok=True)
    m.save(HTML)


def main() -> None:
    gem, zones = load()
    static_map(gem)
    web_map(gem, zones)
    print(f"wrote {PNG.relative_to(ROOT)} and {HTML.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
