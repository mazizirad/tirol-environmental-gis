-- Farmland inside red and yellow natural hazard zones, per Tirol municipality.
--
-- Runs on data/processed/tirol_hazard_farmland.gpkg with GDAL's SQLite dialect
-- (SpatiaLite functions). See src/analyse.py, or open the GeoPackage in
-- QGIS > DB Manager and run it there.
--
-- hazard_summary holds one red and one yellow (multi)polygon per municipality;
-- yellow excludes areas that are already red, so the two never double count.
-- Both layers carry gem_id, so the join only compares parcels with the zones
-- of their own municipality; MbrIntersects is a cheap bounding-box prefilter.

WITH exposed AS (
    SELECT
        f.gem_id,
        h.zone,
        SUM(ST_Area(ST_Intersection(f.geom, h.geom))) / 10000.0 AS ha
    FROM farmland AS f
    JOIN hazard_summary AS h
      ON h.gem_id = f.gem_id
     AND MbrIntersects(f.geom, h.geom)
     AND ST_Intersects(f.geom, h.geom)
    GROUP BY f.gem_id, h.zone
),
farm AS (
    SELECT gem_id, SUM(area_m2) / 10000.0 AS farmland_ha
    FROM farmland
    GROUP BY gem_id
)
SELECT
    m.gem_id,
    m.gem_name,
    m.district,
    ROUND(COALESCE(farm.farmland_ha, 0), 1)                         AS farmland_ha,
    ROUND(COALESCE(r.ha, 0), 1)                                      AS red_zone_ha,
    ROUND(COALESCE(y.ha, 0), 1)                                      AS yellow_zone_ha,
    ROUND(100.0 * (COALESCE(r.ha, 0) + COALESCE(y.ha, 0))
          / NULLIF(farm.farmland_ha, 0), 2)                          AS pct_farmland_in_hazard_zones,
    m.geom
FROM municipalities AS m
LEFT JOIN farm          ON farm.gem_id = m.gem_id
LEFT JOIN exposed AS r  ON r.gem_id = m.gem_id AND r.zone = 'red'
LEFT JOIN exposed AS y  ON y.gem_id = m.gem_id AND y.zone = 'yellow'
ORDER BY red_zone_ha + yellow_zone_ha DESC;
