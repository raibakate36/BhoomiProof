import numpy as np
import rasterio
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]

FILE = BASE / "datasets/processed/Madanwadi_NDVI_Change.tif"

with rasterio.open(FILE) as src:
    data = src.read(1)
    transform = src.transform
    crs = src.crs

valid = np.isfinite(data)
values = data[valid]

print("NDVI CHANGE DISTRIBUTION")
print("Valid pixels:", len(values))

for p in [0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100]:
    print(f"{p}th percentile:", round(float(np.percentile(values, p)), 4))

print("\nEXTREME PIXELS")

rows, cols = np.where(valid & (np.abs(data) > 0.5))

print("Pixels with absolute change > 0.5:", len(rows))

for row, col in zip(rows[:20], cols[:20]):
    x, y = rasterio.transform.xy(transform, row, col)

    print(
        f"Row: {row}, Col: {col}, "
        f"Change: {data[row, col]:.4f}, "
        f"X: {x:.2f}, Y: {y:.2f}"
    )