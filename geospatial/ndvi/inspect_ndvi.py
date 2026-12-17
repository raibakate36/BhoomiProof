import rasterio
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "datasets" / "processed"

files = {
    "October": DATA_DIR / "Madanwadi_NDVI_2020-10-06_SCLmasked.tif",
    "November": DATA_DIR / "Madanwadi_NDVI_2020-11-10_SCLmasked.tif"
}

for date, path in files.items():

    with rasterio.open(path) as src:
        data = src.read(1)

    valid = data[np.isfinite(data)]

    print(f"\n{date} NDVI Distribution")
    print("-------------------------")

    for percentile in [0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100]:
        print(f"{percentile}th percentile: {np.percentile(valid, percentile):.4f}")

    print("\nPixels below -0.2:", np.sum(valid < -0.2))
    print("Pixels between -0.2 and 0:", np.sum((valid >= -0.2) & (valid < 0)))
    print("Pixels between 0 and 0.2:", np.sum((valid >= 0) & (valid < 0.2)))
    print("Pixels above 0.2:", np.sum(valid > 0.2))