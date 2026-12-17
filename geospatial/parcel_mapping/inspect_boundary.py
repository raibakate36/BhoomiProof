import geopandas as gpd

file_path = "datasets/raw/Indapur-villages.geojson"

gdf = gpd.read_file(file_path)

print("Total village features:", len(gdf))
print("\nAvailable columns:")
print(gdf.columns.tolist())

print("\nFirst five records:")
print(gdf.head())

print("\nCoordinate Reference System:")
print(gdf.crs)