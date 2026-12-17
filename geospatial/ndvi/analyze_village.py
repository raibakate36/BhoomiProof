import rasterio
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "datasets" / "processed"

rasters = {
    "2020-10-06": DATA_DIR / "Madanwadi_NDVI_2020-10-06.tif",
    "2020-11-10": DATA_DIR / "Madanwadi_NDVI_2020-11-10.tif"
}

results = {}

for date, path in rasters.items():

    with rasterio.open(path) as src:
        data = src.read(1, masked=True).astype("float32")

    valid = data.compressed()
    valid = valid[np.isfinite(valid)]

    results[date] = {
        "mean": np.mean(valid),
        "min": np.min(valid),
        "max": np.max(valid),
        "valid_pixels": len(valid),
        "total_pixels": data.size,
        "valid_percentage": len(valid) / data.size * 100
    }

    print(f"\nDate: {date}")
    for key, value in results[date].items():
        print(f"{key}: {value:.4f}" if isinstance(value, (float, np.floating)) else f"{key}: {value}")

print("\nNDVI CHANGE")
print("November - October:",
      round(results["2020-11-10"]["mean"] -
            results["2020-10-06"]["mean"], 4))
