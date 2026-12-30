# Environmental Vegetation Monitoring Pipeline

This repository contains an automated remote sensing and raster processing workflow in Python, analyzing late-summer Landsat 9 surface reflectance imagery over Forest Park in Noblesville, Indiana.

## Key Visualizations

### Forest Park Late-Summer Vegetation Health (NDVI)
<img src="./images/Forest_Park_NDVI_20260902.png" alt="Forest Park (Noblesville, IN): NDVI (Sept 2, 2026)" height="1200">

---

## Repository Contents

* **`Project_Specification_environmental-vegetation-monitoring-pipeline.html`**: The rendered HTML project specification detailing the data inputs, scenario, and pipeline objectives.
  * [Open Project Specification (HTML)](https://travisasher.github.io/environmental-vegetation-monitoring-pipeline/Project_Specification_environmental-vegetation-monitoring-pipeline.html)
* **`Project_Specification_environmental_vegetation_monitoring_pipeline.pdf`**: A printable PDF version of the project specification document.
  * [Download Printable Version (PDF)](./Project_Specification_environmental_vegetation_monitoring_pipeline.pdf)
* **`Project_Specification_environmental-vegetation-monitoring-pipeline.Rmd`**: The RMarkdown source file defining the project specification and data dictionaries.
  * [View Project Specification (`.Rmd`)](./Project_Specification_environmental-vegetation-monitoring-pipeline.Rmd)
* **`environmental-vegetation-monitoring-pipeline.py`**: The standalone Python script containing the full end-to-end vector filtering, CRS alignment, raster masking, NDVI map algebra, and GeoTIFF export pipeline.
  * [View Standalone Python Script (`.py`)](./environmental-vegetation-monitoring-pipeline.py)
* **`outputs/Forest_Park_NDVI_20260902.tif`**: The final georeferenced single-band `float32` NDVI GeoTIFF clipped to Forest Park (`EPSG:32616`, 30m resolution).
  * [Download Processed NDVI GeoTIFF (`.tif`)](./outputs/Forest_Park_NDVI_20260902.tif)
* **`outputs/Forest_Park_NDVI_20260902.png`**: High-resolution (300 DPI) verification map overlaying the reprojected Forest Park vector boundary on the clipped NDVI raster.
  * [View Verification Map (`.png`)](./outputs/Forest_Park_NDVI_20260902.png)

## Setup and Reproduction

1. **Environment and Dependencies:** Ensure the required Python geospatial libraries (`geopandas`, `rasterio`, `numpy`, and `matplotlib`) are installed in your active Conda / Spyder environment.
2. **Acquire Public Benchmark Data:** Because raw Landsat scenes exceed GitHub file size limits, download the two required public datasets into the repository root:
   * **USGS Landsat 9 Level-2 Surface Reflectance (Path 021, Row 032, Sept 2, 2026):** 
     * Red Band: `LC09_L2SP_021032_20260902_20260903_02_T1_SR_B4.TIF`
     * NIR Band: `LC09_L2SP_021032_20260902_20260903_02_T1_SR_B5.TIF`
   * **U.S. Census TIGER/Line Area Landmarks (Indiana):**
     * `tl_2025_18_arealm.shp` 
     * `tl_2025_18_arealm.dbf`
     * `tl_2025_18_arealm.shx`
     * `tl_2025_18_arealm.prj`
     * `tl_2025_18_arealm.cpg` 
3. **Run the Pipeline in Spyder:** Set the repository root as your Spyder working directory, open `environmental_vegetation_monitoring_pipeline.py`, and execute:
   ```python
   runfile('environmental-vegetation-monitoring-pipeline.py')
   ```
