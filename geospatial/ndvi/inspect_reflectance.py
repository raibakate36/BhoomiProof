import rasterio
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
RAW = BASE / "datasets/raw"

points = [
    (471035.00, 2021885.00),
    (470065.00, 2021635.00),
    (474625.00, 2021085.00),
    (475645.00, 2020775.00)
]

products = {
    "October": "S2B_MSIL2A_20201006",
    "November": "S2A_MSIL2A_20201110"
}

for date, prefix in products.items():

    safe = next(RAW.glob(prefix + "*.SAFE"))

    red_file = next(safe.rglob("*_B04_10m.jp2"))
    nir_file = next(safe.rglob("*_B08_10m.jp2"))
    scl_file = next(safe.rglob("*_SCL_20m.jp2"))

    print(f"\n{'=' * 20} {date} {'=' * 20}")

    with rasterio.open(red_file) as red, \
         rasterio.open(nir_file) as nir, \
         rasterio.open(scl_file) as scl:

        for x, y in points:

            row, col = red.index(x, y)

            red_value = red.read(1)[row, col]
            nir_value = nir.read(1)[row, col]

            scl_row, scl_col = scl.index(x, y)
            scl_value = scl.read(1)[scl_row, scl_col]

            denominator = int(nir_value) + int(red_value)

            print(f"\nCoordinates: ({x}, {y})")
            print("Red B04:", red_value)
            print("NIR B08:", nir_value)
            print("Denominator:", denominator)
            print("SCL class:", scl_value)

            if denominator != 0:
                ndvi = (int(nir_value) - int(red_value)) / denominator
                print("Recalculated NDVI:", round(ndvi, 4))
            else:
                print("NDVI undefined: zero denominator")