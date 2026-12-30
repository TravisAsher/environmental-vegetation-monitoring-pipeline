# -*- coding: utf-8 -*-
"""
Created on Fri Aug 28 17:55:41 2026

Title: Environmental Vegetation Monitoring Pipeline

Scenario: An environmental consulting client wants to monitor late-summer vegetation
health over a municipal nature reserve using free satellite imagery, without relying on
manual desktop GIS workflows.

@author: Travis Asher
"""

from pathlib import Path
import re

import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import rasterio as rst
import rasterio.mask
from rasterio.plot import show


# =================================================================================================
# %% TASK 1: Inspect Vector Data
# =================================================================================================
# Task 1: Inspect the vector landmark dataset using `geopandas` and isolate named park boundaries.

shapefile_path = Path(".") / "tl_2025_18_arealm.shp"

gdf_arealm = gpd.read_file(shapefile_path)

# Print columns and data types
print("--- DataFrame Schema ---")
print(gdf_arealm.info())

# Preview the first few rows of text columns to identify name fields
print("\n--- Columns Preview ---")
print(gdf_arealm[["FULLNAME", "MTFCC"]].head())

# Subset dataset where MTFCC matches 'K2180' (Census code for Parks, Forests, and Reserves)
regex = r".*(K2180).*"
bool_mask = gdf_arealm["MTFCC"].str.contains(regex)
gdf_parks = gdf_arealm[bool_mask]

# Drop parks with no name
gdf_parks = gdf_parks.dropna(subset="FULLNAME")

# Sort by land area to inspect candidate reserves
gdf_largest_parks = gdf_parks.sort_values(by="ALAND", ascending=False)[["FULLNAME", "ALAND"]]
print("\n--- Largest 5 Parks ---")
print(gdf_largest_parks.head())

# Stress test: "Nancy Hanks Lincoln Mem St Park" (intentionally outside target tile bounds)
target_park = gdf_parks.query("FULLNAME == 'Nancy Hanks Lincoln Mem St Park'")


# =================================================================================================
# END TASK 1
# =================================================================================================
# %%===============================================================================================



# =================================================================================================
# %% TASK 2: Inspect Raster Data & Align CRS
# =================================================================================================
# Task 2: Open the Red (`SR_B4`) and Near-Infrared (`SR_B5`) GeoTIFF bands using `rasterio`,
# extract the raster CRS, verify spatial overlap, and reproject the target park polygon (`EPSG:32616`).
print("_" * 110)
print(f"Park CRS: '{target_park.crs}'")

def UTM_to_EPSG(crs_input):
    """Extract UTM zone and hemisphere from WKT string and return formatted EPSG code."""
    regex = r"UTM zone (\d+)([NS])"
    match = re.search(regex, crs_input)
    zone_number = int(match.group(1))
    match_dir = match.group(2)
    epsg = f"EPSG:326{zone_number:02d}" if match_dir == "N" else f"EPSG:327{zone_number:02d}"
    return epsg

raster_B4_path = Path(".") / "LC09_L2SP_021032_20260902_20260903_02_T1_SR_B4.TIF"
with rst.open(raster_B4_path) as src:
    # Check raster projection for Red band (Band 4)
    B4_crs = UTM_to_EPSG(str(src.crs))
    print(f"Raster (B4) CRS: '{B4_crs}'")

    # Investigate the 10 largest parks sitting within the raster bounding box
    parks_in_tile = gdf_parks.to_crs(B4_crs).cx[
        src.bounds.left:src.bounds.right,
        src.bounds.bottom:src.bounds.top
    ]
    print(parks_in_tile[["FULLNAME", "ALAND"]].sort_values(by="ALAND", ascending=False).head(10))

    # Select and reproject Forest Park (Noblesville, IN)
    forest_park = gdf_parks.query("FULLNAME == 'Forest Park'")
    repro_forest_park = forest_park.to_crs(B4_crs)

# Open active file streams for Red (Band 4) and NIR (Band 5)
raster_B5_path = Path(".") / "LC09_L2SP_021032_20260902_20260903_02_T1_SR_B5.TIF"
src_red = rst.open(raster_B4_path)
src_nir = rst.open(raster_B5_path)


# =================================================================================================
# END TASK 2
# =================================================================================================
# %%===============================================================================================



# =================================================================================================
# %% TASK 3: Read Bands into NumPy Arrays
# =================================================================================================
# Task 3: Read single-band raster datasets into memory as NumPy arrays and close file handles.
red_array = src_red.read(1)
nir_array = src_nir.read(1)

print("_" * 110)
print("--- Task 3 Complete: Pixels Extracted to Arrays ---")
print(f"Red Array Shape: {red_array.shape} | NIR Array Shape: {nir_array.shape}\n")

# Close disk file handles safely once pixel grids are in memory
src_red.close()
src_nir.close()


# =================================================================================================
# END TASK 3
# =================================================================================================
# %%===============================================================================================



# =================================================================================================
# %% TASK 4: Clip Bands with Vector Shapefile Mask
# =================================================================================================
# Task 4: Programmatically clip and crop both raster bands to the exact polygon boundary
# of the target nature reserve using `rasterio.mask`.
with rst.open(raster_B4_path) as src_red, rst.open(raster_B5_path) as src_nir:
    # Mask and crop full bands using the geometry of `repro_forest_park`
    red_clipped, red_transform = rst.mask.mask(src_red, repro_forest_park.geometry, crop=True)
    nir_clipped, nir_transform = rst.mask.mask(src_nir, repro_forest_park.geometry, crop=True)

print("_" * 110)
print("--- Task 4 Complete: Bounding Box for NIR and Red Bands ---")
print(
    f"\nRed clipped: {red_clipped.shape[0]} band of\n"
    f"   {red_clipped.shape[1:]} pixels ==> "
    f"`{red_clipped.shape[1] * 30}m x {red_clipped.shape[2] * 30}m` bounding box"
)
print(
    f"\nNIR clipped: {nir_clipped.shape[0]} band of\n"
    f"   {nir_clipped.shape[1:]} pixels ==> "
    f"`{nir_clipped.shape[1] * 30}m x {nir_clipped.shape[2] * 30}m` bounding box"
)


# =================================================================================================
# END TASK 4
# =================================================================================================
# %%===============================================================================================



# =================================================================================================
# %% TASK 5: Calculate NDVI
# =================================================================================================
# Task 5: Calculate Normalized Difference Vegetation Index: (NIR - Red) / (NIR + Red)

# 1. Cast from `uint16` to `float32` to prevent unsigned integer underflow during subtraction
R_fl = red_clipped.astype('float32')
N_fl = nir_clipped.astype('float32')

# 2. Use `np.divide` with a pre-allocated `NaN` canvas to avoid division-by-zero warnings
#    and uninitialized memory artifacts on masked exterior pixels
    # `x1`: The first parameter is the numerator
    # `x2`: The second parameter is the denominator, `denom`
    # `out`: The third parameter defines the layout of the pre-allocated canvas NumPy writes to; 
    #   the first parameter tells what the shape and dtype of the new array will be defined to be;
    #   the second parameter tells what the default value of the new array will be (`np.nan`, here)
    # `where`: When the condition is `True`, replace the cell value with `x1/x2`; otherwise,
    #   leave the default value (`np.nan`, here)
denom = N_fl + R_fl
NDVI = np.divide(N_fl - R_fl, denom, out=np.full_like(denom, np.nan), where=denom != 0)

# Inspect a sample slice from the center of the NDVI array
cent_row, cent_col = int(NDVI.shape[1] / 2), int(NDVI.shape[2] / 2)
print("_" * 110)
print("--- Task 5 Complete: Sample for Central NDVI Pixels ---")
print(
    f"Central values for rows `{cent_row} to {cent_row + 5}` "
    f"and columns `{cent_col} to {cent_col + 5}`:\n"
    f"   {NDVI[0, cent_row:cent_row + 5, cent_col:cent_col + 5]}"
)


# =================================================================================================
# END TASK 5
# =================================================================================================
# %%===============================================================================================



# =================================================================================================
# %% TASK 6: Save Output as GeoTIFF & Visualize
# =================================================================================================
# Task 6: Export single-band NDVI raster with updated metadata and spatial referencing,
# then render and save a high-resolution verification map.

# When we save our new NumPy array as a GeoTIFF, `rasterio` needs a blueprint dictionary to explain how to package the pixels in the georeferenced file. Instead of building this from scratch, we can borrow it from our original Landsat files using `src.profile`. This includes all the data from `src.meta`, the core structural blueprint needed to make a raster file, including:
    # `driver`: file format (`GTiff`)
    # `dtype`: original data type (`uint16`)
    # `nodata`: original background value (`0.0`)
    # `width`: original full-scene width (`7601`)
    # `height`: original full-scene height (`7751`)
    # `count`: number of bands (`1`)
    # `crs`: projection (`CRS.from_epsg(32616)`)
    # `transform`: original full-scene top-left anchor (`Affine( ... )`)
# as well as some extra GeoTIFF storage/performance flags copied from the Landsat file.

# However, for smaller clipped raster files, `src.meta.copy()` is better to use. We will make a copy, update the necessary parameters, then unpack the dictionary entries as parameters in `rst.open()`
with rst.open(raster_B4_path) as src:
    out_meta = src.meta.copy()

out_meta.update({
    "dtype": "float32",
    "height": NDVI.shape[1],
    "width": NDVI.shape[2],
    "transform": red_transform,
    "nodata": np.nan
})

out_dir = Path(".") / "outputs"
out_dir.mkdir(exist_ok=True)
out_path = out_dir / "Forest_Park_NDVI_20260902.tif"

with rst.open(out_path, "w", **out_meta) as dst:
    dst.write(NDVI)

# Plot georeferenced NDVI raster with vector park boundary overlay
fig, axis = plt.subplots(figsize=(8, 8))

img = show(NDVI, transform=red_transform, ax=axis, cmap="RdYlGn", vmin=-0.2, vmax=0.8)
repro_forest_park.boundary.plot(ax=axis, color="black", linewidth=1.5)

cbar = plt.colorbar(img.get_images()[0], ax=axis, fraction=0.046, pad=0.04)
cbar.set_label("NDVI (Vegetation Health)")

axis.set_title("Forest Park (Noblesville, IN): NDVI (Sept 2, 2026)")

# Anchor relative meter ticks to the bottom-left corner of the clipped bounding box
x0, y0 = red_transform.c, red_transform.f - (NDVI.shape[1] * 30)
axis.xaxis.set_major_formatter(ticker.FuncFormatter(lambda val, pos: f"{int(val - x0)}"))
axis.yaxis.set_major_formatter(ticker.FuncFormatter(lambda val, pos: f"{int(val - y0)}"))

axis.xaxis.set_major_locator(plt.MaxNLocator(4))
plt.xticks(rotation=25)

axis.set_xlabel("Relative Easting (m)")
axis.set_ylabel("Relative Northing (m)")

plt.tight_layout()
plt.savefig(out_dir / "Forest_Park_NDVI_20260902.png", dpi=300, bbox_inches="tight")
plt.show()

print("_" * 110)
print("--- Task 6 Complete: NDVI Output Saved as GeoTIFF & Verification Map Exported ---")
print(f"GeoTIFF saved to: {out_path}")


# =================================================================================================
# END TASK 6
# =================================================================================================
# %%===============================================================================================
