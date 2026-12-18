from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "datasets" / "raw"
PROCESSED = ROOT / "datasets" / "processed"

def find_scl(date):
    safe = next(RAW.glob(f"*{date}*.SAFE"))
    files = list(safe.glob("GRANULE/*/IMG_DATA/R20m/*_SCL_20m.jp2"))

    if not files:
        raise FileNotFoundError(f"SCL file missing for {date}")

    return files[0]

def read_scl(path, reference):
    with rasterio.open(path) as src:
        destination = np.zeros(
            (reference.height, reference.width),
            dtype=np.uint8
        )

        reproject(
            source=rasterio.band(src, 1),
            destination=destination,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=reference.transform,
            dst_crs=reference.crs,
            resampling=Resampling.nearest
        )

    return destination

oct_path = PROCESSED / "Madanwadi_NDVI_2020-10-06_SCLmasked.tif"
nov_path = PROCESSED / "Madanwadi_NDVI_2020-11-10_SCLmasked.tif"

with rasterio.open(oct_path) as oct_src, rasterio.open(nov_path) as nov_src:

    if oct_src.shape != nov_src.shape or oct_src.transform != nov_src.transform:
        raise ValueError("NDVI rasters are not aligned")

    october = oct_src.read(1)
    november = nov_src.read(1)

    oct_scl = read_scl(find_scl("20201006"), oct_src)
    nov_scl = read_scl(find_scl("20201110"), nov_src)

change = november - october

valid = (
    np.isfinite(october)
    & np.isfinite(november)
    & np.isin(oct_scl, [4, 5])
    & np.isin(nov_scl, [4, 5])
)

transitions = {
    "Vegetation -> Vegetation": (4, 4),
    "Vegetation -> Bare Soil": (4, 5),
    "Bare Soil -> Vegetation": (5, 4),
    "Bare Soil -> Bare Soil": (5, 5)
}

print("\nNDVI CHANGE BY SCL TRANSITION")
print("=" * 55)

for name, (before, after) in transitions.items():

    mask = valid & (oct_scl == before) & (nov_scl == after)
    values = change[mask]

    if values.size == 0:
        continue

    print(f"\n{name}")
    print("-" * 40)
    print("Pixels:", values.size)
    print("Mean NDVI change:", round(float(np.mean(values)), 4))
    print("Median NDVI change:", round(float(np.median(values)), 4))
    print("Decreased:", np.count_nonzero(values < 0))
    print("Increased:", np.count_nonzero(values > 0))
    print("Unchanged:", np.count_nonzero(values == 0))