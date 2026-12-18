import numpy as np
import rasterio
import geopandas as gpd
import matplotlib.pyplot as plt

from pathlib import Path

BASE = Path(__file__).resolve().parents[2]

OCT_FILE = BASE / "datasets/processed/Madanwadi_NDVI_2020-10-06_SCLmasked.tif"
NOV_FILE = BASE / "datasets/processed/Madanwadi_NDVI_2020-11-10_SCLmasked.tif"
BOUNDARY_FILE = BASE / "datasets/processed/madanwadi_boundary.geojson"

OUTPUT_TIF = BASE / "datasets/processed/Madanwadi_NDVI_Change.tif"
OUTPUT_PNG = BASE / "datasets/processed/Madanwadi_NDVI_Change_Map.png"

with rasterio.open(OCT_FILE) as oct_src, rasterio.open(NOV_FILE) as nov_src:

    if oct_src.shape != nov_src.shape:
        raise ValueError("Raster dimensions do not match.")

    if oct_src.transform != nov_src.transform:
        raise ValueError("Raster transforms do not match.")

    if oct_src.crs != nov_src.crs:
        raise ValueError("Raster CRS does not match.")

    october = oct_src.read(1).astype("float32")
    november = nov_src.read(1).astype("float32")

    valid = np.isfinite(october) & np.isfinite(november)

    change = np.full(october.shape, np.nan, dtype="float32")
    change[valid] = november[valid] - october[valid]

    profile = oct_src.profile.copy()

    profile.update(
        driver="GTiff",
        dtype="float32",
        count=1,
        nodata=np.nan,
        compress="deflate"
    )

    with rasterio.open(OUTPUT_TIF, "w", **profile) as dst:
        dst.write(change, 1)

    bounds = oct_src.bounds
    crs = oct_src.crs

boundary = gpd.read_file(BOUNDARY_FILE).to_crs(crs)

fig, ax = plt.subplots(figsize=(12, 9))

image = ax.imshow(
    change,
    cmap="RdYlGn",
    vmin=-0.3,
    vmax=0.3,
    extent=[
        bounds.left,
        bounds.right,
        bounds.bottom,
        bounds.top
    ],
    origin="upper"
)

boundary.boundary.plot(ax=ax, color="black", linewidth=1.2)

plt.colorbar(image, ax=ax, label="NDVI Change (November - October)")

ax.set_title("Madanwadi Village NDVI Change\n6 October 2020 to 10 November 2020")
ax.set_xlabel("Easting (metres)")
ax.set_ylabel("Northing (metres)")

plt.tight_layout()
plt.savefig(OUTPUT_PNG, dpi=300)
plt.close()

values = change[valid]

print("NDVI CHANGE MAP GENERATED")
print("Valid paired pixels:", len(values))
print("Mean NDVI change:", round(float(np.mean(values)), 4))
print("Median NDVI change:", round(float(np.median(values)), 4))
print("Minimum change:", round(float(np.min(values)), 4))
print("Maximum change:", round(float(np.max(values)), 4))
print("Decreased pixels:", int(np.sum(values < 0)))
print("Increased pixels:", int(np.sum(values > 0)))
print("No change:", int(np.sum(values == 0)))

print("\nSaved:", OUTPUT_TIF)
print("Saved:", OUTPUT_PNG)