import rasterio
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]

OCT = BASE / "datasets/processed/Madanwadi_NDVI_2020-10-06_SCLmasked.tif"
NOV = BASE / "datasets/processed/Madanwadi_NDVI_2020-11-10_SCLmasked.tif"
CHANGE = BASE / "datasets/processed/Madanwadi_NDVI_Change.tif"

pixels = [
    (231, 169),
    (256, 72),
    (311, 528),
    (342, 630)
]

with rasterio.open(OCT) as oct_src, \
     rasterio.open(NOV) as nov_src, \
     rasterio.open(CHANGE) as change_src:

    for row, col in pixels:

        oct_value = oct_src.read(1)[row, col]
        nov_value = nov_src.read(1)[row, col]
        change_value = change_src.read(1)[row, col]

        x, y = rasterio.transform.xy(
            change_src.transform, row, col
        )

        print(f"\nPixel: ({row}, {col})")
        print(f"October NDVI: {oct_value:.4f}")
        print(f"November NDVI: {nov_value:.4f}")
        print(f"NDVI Change: {change_value:.4f}")
        print(f"Coordinates: ({x:.2f}, {y:.2f})")