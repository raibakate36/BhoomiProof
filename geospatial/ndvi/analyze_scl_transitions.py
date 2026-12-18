from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "datasets" / "raw"
PROCESSED = ROOT / "datasets" / "processed"

DATES = {
    "october": "20201006",
    "november": "20201110"
}

def find_scl(date):
    safe = next(RAW.glob(f"*{date}*.SAFE"))
    files = list(safe.glob("GRANULE/*/IMG_DATA/R20m/*_SCL_20m.jp2"))

    if not files:
        raise FileNotFoundError(f"SCL file not found for {date}")

    return files[0]

def read_scl(path, reference):
    with rasterio.open(path) as src:
        scl = np.zeros(
            (reference.height, reference.width),
            dtype=np.uint8
        )

        reproject(
            source=rasterio.band(src, 1),
            destination=scl,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=reference.transform,
            dst_crs=reference.crs,
            resampling=Resampling.nearest
        )

    return scl

oct_path = PROCESSED / "Madanwadi_NDVI_2020-10-06_SCLmasked.tif"
nov_path = PROCESSED / "Madanwadi_NDVI_2020-11-10_SCLmasked.tif"

with rasterio.open(oct_path) as oct_src, rasterio.open(nov_path) as nov_src:
    if (
        oct_src.transform != nov_src.transform
        or oct_src.crs != nov_src.crs
        or oct_src.shape != nov_src.shape
    ):
        raise ValueError("NDVI rasters are not aligned")

    oct_ndvi = oct_src.read(1)
    nov_ndvi = nov_src.read(1)

    oct_scl = read_scl(find_scl(DATES["october"]), oct_src)
    nov_scl = read_scl(find_scl(DATES["november"]), nov_src)

valid = (
    np.isfinite(oct_ndvi)
    & np.isfinite(nov_ndvi)
    & np.isin(oct_scl, [4, 5])
    & np.isin(nov_scl, [4, 5])
)

transitions = {
    "Vegetation -> Vegetation": (4, 4),
    "Vegetation -> Bare Soil": (4, 5),
    "Bare Soil -> Vegetation": (5, 4),
    "Bare Soil -> Bare Soil": (5, 5)
}

print("\nSCL CLASS TRANSITION ANALYSIS")
print("-" * 40)
print("Valid paired pixels:", np.count_nonzero(valid))

for name, (before, after) in transitions.items():
    count = np.count_nonzero(
        valid & (oct_scl == before) & (nov_scl == after)
    )

    percentage = count / np.count_nonzero(valid) * 100

    print(f"{name}: {count} pixels ({percentage:.2f}%)")