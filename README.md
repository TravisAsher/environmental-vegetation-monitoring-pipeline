# Environmental Vegetation Monitoring Pipeline

This repository contains an automated remote sensing and raster processing workflow in Python, analyzing late-summer Landsat 9 surface reflectance imagery over Forest Park in Noblesville, Indiana.

## Key Visualizations

### Forest Park Late-Summer Vegetation Health (NDVI)
![Forest Park (Noblesville, IN): NDVI (Sept 2, 2026)](./images/Forest_Park_NDVI_20260902.png)

---

### Repository Contents

* **`Project-Specification-Environmental-Vegetation-Monitoring-Pipeline.html`**: The rendered HTML project specification detailing the data inputs, scenario, and pipeline objectives.
  * [Open Project Specification (HTML)](https://travisasher.github.io/environmental-vegetation-monitoring-pipeline/)
* **`Project Specification Environmental Vegetation Monitoring Pipeline.pdf`**: A printable PDF version of the project specification document.
  * [Download Printable Version (PDF)](./Project_Specification_environmental_vegetation_monitoring_pipeline.pdf)
* **`Project Specification Environmental Vegetation Monitoring Pipeline.Rmd`**: The RMarkdown source file defining the project specification and data dictionaries.
  * [View Project Specification (`.Rmd`)](./Project_Specification_environmental-vegetation-monitoring-pipeline.Rmd)
* **`environmental_vegetation_monitoring_pipeline.py`**: The standalone Python script containing the full end-to-end vector filtering, CRS alignment, raster masking, NDVI map algebra, and GeoTIFF export pipeline.
  * [View Standalone Python Script (`.py`)](./environmental-vegetation-monitoring-pipeline.py)
* **`outputs/Forest_Park_NDVI_20260902.tif`**: The final georeferenced single-band `float32` NDVI GeoTIFF clipped to Forest Park (`EPSG:32616`, 30m resolution).
  * [Download Processed NDVI GeoTIFF (`.tif`)](./outputs/Forest_Park_NDVI_20260902.tif)
* **`outputs/Forest_Park_NDVI_20260902.png`**: High-resolution (300 DPI) verification map overlaying the reprojected Forest Park vector boundary on the clipped NDVI raster.
  * [View Verification Map (`.png`)](./outputs/Forest_Park_NDVI_20260902.png)

## Setup & Reproduction

1. **Install Dependencies:** Install the required Python geospatial and scientific stack (`geopandas`, `rasterio`, `numpy`, `matplotlib`):
   ```bash
   pip install geopandas rasterio numpy matplotlib
   ```
2. **Acquire Public Benchmark Data:** Because raw Landsat scenes exceed GitHub file size limits, download the two required public datasets into the repository root:
   * **USGS Landsat 9 Level-2 Surface Reflectance (Path 021, Row 032, Sept 2, 2026):** Place `LC09_L2SP_021032_20260902_20260903_02_T1_SR_B4.TIF` (Red) and `LC09_L2SP_021032_20260902_20260903_02_T1_SR_B5.TIF` (Near-Infrared) in the root directory.
   * **U.S. Census TIGER/Line Area Landmarks (Indiana):** Place `tl_2025_18_arealm.shp` (along with its companion `.dbf`, `.shx`, `.prj`, and `.cpg` files) in the root directory.
3. **Run the Pipeline:** Open the repository root as your working directory and execute:
   ```bash
   python environmental_vegetation_monitoring_pipeline.py
   ```
   The script will automatically create the `outputs/` folder and write both `Forest_Park_NDVI_20260902.tif` and `Forest_Park_NDVI_20260902.png`.
