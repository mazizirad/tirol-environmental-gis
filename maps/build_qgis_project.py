"""Build the QGIS project maps/tirol_hazard_farmland.qgz with styled layers.

Run inside QGIS: Plugins > Python Console > Show Editor > open this file > Run.
(Requires data/processed/tirol_hazard_farmland.gpkg from src/analyse.py.)

Set REPO below to the folder where you cloned the repository.
"""

from pathlib import Path

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsFillSymbol,
    QgsGraduatedSymbolRenderer,
    QgsPalLayerSettings,
    QgsProject,
    QgsRendererCategory,
    QgsCategorizedSymbolRenderer,
    QgsRendererRange,
    QgsSingleSymbolRenderer,
    QgsTextFormat,
    QgsVectorLayer,
    QgsVectorLayerSimpleLabeling,
)
from qgis.PyQt.QtGui import QColor

REPO = Path.home() / "tirol-environmental-gis"  # <- change if needed
GPKG = REPO / "data" / "processed" / "tirol_hazard_farmland.gpkg"

BINS = [0, 10, 50, 100, 200, 300, 100000]
COLOURS = ["#f7f4f0", "#fde0c5", "#f9b384", "#ec7c4f", "#c4432b", "#7f1d1d"]

project = QgsProject.instance()
project.clear()
project.setCrs(QgsCoordinateReferenceSystem("EPSG:31287"))


def layer(name: str, title: str) -> QgsVectorLayer:
    lyr = QgsVectorLayer(f"{GPKG}|layername={name}", title, "ogr")
    if not lyr.isValid():
        raise RuntimeError(f"Could not load {name} from {GPKG}")
    return lyr


# 1. Municipalities, graduated by hectares of farmland in hazard zones
gem = layer("municipality_exposure", "Farmland in hazard zones (ha)")
expr = '"red_zone_ha" + "yellow_zone_ha"'
ranges = []
for lower, upper, colour in zip(BINS[:-1], BINS[1:], COLOURS):
    sym = QgsFillSymbol.createSimple(
        {"color": colour, "outline_color": "#8a8a8a", "outline_width": "0.1"})
    label = f"> {lower} ha" if upper == BINS[-1] else f"{lower}–{upper} ha"
    ranges.append(QgsRendererRange(lower, upper, sym, label))
gem.setRenderer(QgsGraduatedSymbolRenderer(expr, ranges))

# Label the municipalities with the most affected farmland
labels = QgsPalLayerSettings()
labels.fieldName = "gem_name"
labels.isExpression = False
fmt = QgsTextFormat()
fmt.setSize(7)
labels.setFormat(fmt)
gem.setLabeling(QgsVectorLayerSimpleLabeling(labels))
gem.setLabelsEnabled(True)

# 2. Hazard zones (red / yellow), hidden by default
zones = layer("hazard_summary", "Hazard zones")
cats = []
for value, colour, label in [("red", "#d62728", "Red zone"), ("yellow", "#f2c80f", "Yellow zone")]:
    sym = QgsFillSymbol.createSimple({"color": colour, "outline_style": "no"})
    sym.setOpacity(0.7)
    cats.append(QgsRendererCategory(value, sym, label))
zones.setRenderer(QgsCategorizedSymbolRenderer("zone", cats))

# 3. Farmland parcels, hidden by default (110,000 features)
farm = layer("farmland", "Farmland parcels (INVEKOS 2025)")
farm.setRenderer(QgsSingleSymbolRenderer(
    QgsFillSymbol.createSimple({"color": "#9bbf6a", "outline_style": "no"})))

for lyr in (farm, zones, gem):
    project.addMapLayer(lyr)
root = project.layerTreeRoot()
root.findLayer(farm.id()).setItemVisibilityChecked(False)
root.findLayer(zones.id()).setItemVisibilityChecked(False)

out = REPO / "maps" / "tirol_hazard_farmland.qgz"
project.write(str(out))
print(f"Saved {out}")
