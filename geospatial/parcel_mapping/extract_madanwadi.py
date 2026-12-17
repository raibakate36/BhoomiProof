import geopandas as gpd
from pathlib import Path

base_dir = Path(__file__).resolve().parents[2]

input_file = base_dir / "datasets/raw/Indapur-villages.geojson"
output_file = base_dir / "datasets/processed/madanwadi_boundary.geojson"

gdf = gpd.read_file(input_file)

madanwadi = gdf[gdf["village_lgd"].astype(str) == "556986"].copy()

if len(madanwadi) != 1:
    raise ValueError("Expected exactly one Madanwadi polygon")

madanwadi.to_file(output_file, driver="GeoJSON")

print("Village:", madanwadi.iloc[0]["village"])
print("Area (sq km):", madanwadi.iloc[0]["area_sqkm"])
print("CRS:", madanwadi.crs)
print("Saved:", output_file)