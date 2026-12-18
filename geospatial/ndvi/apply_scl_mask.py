import rasterio
import numpy as np
from rasterio.warp import reproject, Resampling
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_DIR = BASE_DIR / "datasets" / "raw"
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"

SCENES = {
    "2020-10-06": {
        "safe": "S2B_MSIL2A_20201006T052709_N0500_R105_T43QDA_20230306T031551.SAFE",
        "ndvi": "Madanwadi_NDVI_2020-10-06.tif"
    },
    "2020-11-10": {
        "safe": "S2A_MSIL2A_20201110T053041_N0500_R105_T43QDA_20230408T035508.SAFE",
        "ndvi": "Madanwadi_NDVI_2020-11-10.tif"
    }
}

# Classes considered unsuitable for NDVI analysis
excluded_classes = [0, 1, 2, 3, 6, 7, 8, 9, 10, 11]

for date, scene in SCENES.items():

    safe_dir = RAW_DIR / scene["safe"]

    scl_files = list(safe_dir.glob("GRANULE/*/IMG_DATA/R20m/*SCL*.jp2"))

    if len(scl_files) != 1:
        raise RuntimeError(f"Expected one SCL file for {date}, found {len(scl_files)}")

    with rasterio.open(PROCESSED_DIR / scene["ndvi"]) as ndvi_src:
        ndvi = ndvi_src.read(1)
        ndvi_profile = ndvi_src.profile.copy()

        with rasterio.open(scl_files[0]) as scl_src:

            scl_10m = np.zeros(ndvi.shape, dtype=np.uint8)

            reproject(
                source=rasterio.band(scl_src, 1),
                destination=scl_10m,
                src_transform=scl_src.transform,
                src_crs=scl_src.crs,
                dst_transform=ndvi_src.transform,
                dst_crs=ndvi_src.crs,
                resampling=Resampling.nearest
            )

    valid_mask = (
        np.isfinite(ndvi) &
        ~np.isin(scl_10m, excluded_classes)
    )

    masked_ndvi = np.where(valid_mask, ndvi, np.nan).astype("float32")

    output_profile = ndvi_profile.copy()
    output_profile.update(
        driver="GTiff",
        dtype="float32",
        nodata=np.nan,
        compress="lzw"
    )

    output_path = PROCESSED_DIR / f"Madanwadi_NDVI_{date}_SCLmasked.tif"

    with rasterio.open(output_path, "w", **output_profile) as dst:
        dst.write(masked_ndvi, 1)

    print(f"\nDate: {date}")
    print("Valid pixels:", np.count_nonzero(valid_mask))
    print("Total pixels:", ndvi.size)
    print("Valid coverage:", round(np.count_nonzero(valid_mask) / ndvi.size * 100, 2), "%")
    print("Saved:", output_path)