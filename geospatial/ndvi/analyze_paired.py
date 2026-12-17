import rasterio
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "datasets" / "processed"

files = {
    "2020-10-06": DATA_DIR / "Madanwadi_NDVI_2020-10-06_SCLmasked.tif",
    "2020-11-10": DATA_DIR / "Madanwadi_NDVI_2020-11-10_SCLmasked.tif"
}

arrays = {}

for date, path in files.items():
    with rasterio.open(path) as src:
        arrays[date] = src.read(1).astype("float32")

october = arrays["2020-10-06"]
november = arrays["2020-11-10"]

if october.shape != november.shape:
    raise ValueError("Raster dimensions do not match.")

paired_valid = (
    np.isfinite(october) &
    np.isfinite(november)
)

oct_valid = october[paired_valid]
nov_valid = november[paired_valid]

print("PAIRED PIXEL ANALYSIS")
print("---------------------")
print("Total pixels:", october.size)
print("Common valid pixels:", len(oct_valid))
print("Common coverage:", round(len(oct_valid) / october.size * 100, 2), "%")

print("\nOCTOBER 2020")
print("Mean NDVI:", round(float(np.mean(oct_valid)), 4))
print("Minimum NDVI:", round(float(np.min(oct_valid)), 4))
print("Maximum NDVI:", round(float(np.max(oct_valid)), 4))

print("\nNOVEMBER 2020")
print("Mean NDVI:", round(float(np.mean(nov_valid)), 4))
print("Minimum NDVI:", round(float(np.min(nov_valid)), 4))
print("Maximum NDVI:", round(float(np.max(nov_valid)), 4))

difference = nov_valid - oct_valid

print("\nCHANGE: NOVEMBER - OCTOBER")
print("Mean NDVI change:", round(float(np.mean(difference)), 4))
print("Median NDVI change:", round(float(np.median(difference)), 4))
print("Pixels with NDVI decrease:", np.count_nonzero(difference < 0))
print("Pixels with NDVI increase:", np.count_nonzero(difference > 0))
print("Pixels with no change:", np.count_nonzero(difference == 0))