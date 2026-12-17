import rasterio
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "datasets" / "raw"
OUTPUT_DIR = BASE_DIR / "datasets" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

products = {
    "2020-10-06": "S2B_MSIL2A_20201006T052709_N0500_R105_T43QDA_20230306T031551.SAFE",
    "2020-11-10": "S2A_MSIL2A_20201110T053041_N0500_R105_T43QDA_20230408T035508.SAFE"
}

def find_band(product, band):
    pattern = f"GRANULE/*/IMG_DATA/R10m/*_{band}_10m.jp2"
    matches = list((RAW_DIR / product).glob(pattern))

    if not matches:
        raise FileNotFoundError(f"{band} not found in {product}")

    return matches[0]

def calculate_ndvi(red_path, nir_path, output_name):
    with rasterio.open(red_path) as red_src:
        red = red_src.read(1).astype("float32")
        profile = red_src.profile.copy()

    with rasterio.open(nir_path) as nir_src:
        nir = nir_src.read(1).astype("float32")

    denominator = nir + red

    ndvi = np.divide(
        nir - red,
        denominator,
        out=np.full_like(red, np.nan),
        where=denominator != 0
    )

    ndvi[(red == 0) | (nir == 0)] = np.nan

    profile.update(
    driver="GTiff",
    dtype="float32",
    count=1,
    nodata=np.nan,
    compress="lzw"
    )

    output_path = OUTPUT_DIR / output_name

    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(ndvi, 1)

    print(f"Saved: {output_path}")

    return ndvi

results = {}

for date, product in products.items():
    red_path = find_band(product, "B04")
    nir_path = find_band(product, "B08")

    ndvi = calculate_ndvi(
        red_path,
        nir_path,
        f"NDVI_{date}.tif"
    )

    results[date] = ndvi

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

for ax, (date, ndvi) in zip(axes, results.items()):
    image = ax.imshow(ndvi, cmap="RdYlGn", vmin=-1, vmax=1)
    ax.set_title(f"NDVI - {date}")
    ax.axis("off")

fig.colorbar(image, ax=axes, label="NDVI", shrink=0.75)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "ndvi_comparison.png", dpi=200)
plt.show()

for date, ndvi in results.items():
    print(
        date,
        "Mean NDVI:",
        round(float(np.nanmean(ndvi)), 4)
    )
