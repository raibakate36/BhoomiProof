import rasterio
import geopandas as gpd
import numpy as np
from rasterio.mask import mask
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

BOUNDARY = BASE_DIR / "datasets/processed/madanwadi_boundary.geojson"
INPUT_DIR = BASE_DIR / "datasets/processed"
OUTPUT_DIR = INPUT_DIR

boundary = gpd.read_file(BOUNDARY)

rasters = [
    "NDVI_2020-10-06.tif",
    "NDVI_2020-11-10.tif"
]

for raster_name in rasters:
    raster_path = INPUT_DIR / raster_name

    with rasterio.open(raster_path) as src:
        boundary_projected = boundary.to_crs(src.crs)

        cropped, transform = mask(
            src,
            boundary_projected.geometry,
            crop=True,
            filled=False
        )

        cropped_data = cropped.filled(np.nan).astype("float32")

        profile = src.profile.copy()
        profile.update(
            driver="GTiff",
            dtype="float32",
            count=1,
            height=cropped.shape[1],
            width=cropped.shape[2],
            transform=transform,
            nodata=np.nan,
            compress="lzw"
        )

        output_path = OUTPUT_DIR / f"Madanwadi_{raster_name}"

        with rasterio.open(output_path, "w", **profile) as dst:
            dst.write(cropped_data)

        valid_pixels = np.count_nonzero(np.isfinite(cropped_data))

        print("\nSaved:", output_path)
        print("Dimensions:", cropped.shape[2], "x", cropped.shape[1])
        print("Valid pixels:", valid_pixels)
        print("Total pixels:", cropped_data.size)