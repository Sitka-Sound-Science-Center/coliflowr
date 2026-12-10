<p align="center">
  <img src="img/coliflowr-banner.png" alt="coliflowr" width="700">
</p>

# coliflowr: colluvium to debris-flow runout at the regional scale
coliflowr is a Python-based framework for modeling the spatial distribution of colluvium depth, shallow landslide initiation, and debris-flow inundation (i.e., runout) in soil-mantled landscapes.

Nicolas W. Mathews: nmathews@sitkascience.org | nicolaswmathews@gmail.com  
Joshua J. Roering: jroering@uoregon.edu

## Description
coliflowr first estimates colluvium depth throughout the landscape by simulating soil production and nonlinear flux as described by Roering (2008). Groundwater height is estimated using an empirical relationship between topographic wetness index and saturation ratio. The infinite slope model is then used to calculate slope stability. The volumes and locations of clusters of unstable cells are used as inputs to Grfin Tools (Reid et al., 2025) to calculate debris-flow inundation. Entrainment of material during debris-flow transport, and the resulting volumetric growth, is also considered. Entrainment is calibrated for each watershed in the landscape by adjusting the volumetric growth factor and the transition slope (the threshold slope angle at which entrainment occurs). These values are optimized by comparing modeled inundation to landslides from an inventory.

This Python framework was modified and expanded from [this MATLAB code](https://github.com/Sitka-Sound-Science-Center/debris-flow-initiation-runout) with assistance from Claude (Anthropic). The code has been verified by N. Mathews, and results have been validated against outputs from the original MATLAB code.

## Accompanying Publication

The following publication applies this framework to a large study area on Prince of Wales Island, Southeast Alaska, USA. If you use coliflowr, please cite:

Mathews, N. W., Roering, J. J., Johnson, A. C., Silva, L., McKay, S., and Bell, L. E.: Coupling modeled colluvium depth, landslide initiation, and debris-flow runout to map regional-scale inundation susceptibility, EGUsphere [preprint], https://doi.org/10.5194/egusphere-2026-6672, 2026.

## Installation
coliflowr requires Python 3.12 and Grfin Tools (Reid et al., 2025), which uses TauDEM.

1. Install Grfin Tools and TauDEM following the [Grfin Tools user guide](https://code.usgs.gov/grfintools/grfintools). Check that `grfintools` runs from a terminal.
2. Clone this repository:
   ```
   git clone https://github.com/Sitka-Sound-Science-Center/coliflowr.git
   cd coliflowr
   ```
3. Create and activate the conda environment:
   ```
   conda env create -f environment.yaml
   conda activate debris-flow
   ```

TauDEM installs its own copy of GDAL, which can conflict with the GDAL used by rasterio. coliflowr hides the TauDEM GDAL from Python and passes the original environment to Grfin Tools, so no changes to your system paths are needed.

## Running the Model
Run the full workflow from the repository folder with a configuration file:
```
python run.py settings/template.yaml
```
Each step reuses existing outputs when they are found, unless its `recompute` option is set to `true`.

## Model Inputs
All rasters must share the same grid (cell size, extent, and coordinate system) as the DEM, and all vector files must use the same coordinate system. Distances and areas are in meters.

| Input | Type | Description |
|---|---|---|
| `dem` | Raster | Digital elevation model (m). Elevations below zero are treated as NoData. |
| `soil_depth` | Raster | Colluvium depth (m). Created by the soil depth model if the file does not exist. |
| `twi` | Raster | Topographic wetness index (ln(m)). |
| `twi_saturation_relationship` | CSV | Relationship between topographic wetness index and median saturation ratio, fit with a logistic function (e.g., Rinderer et al., 2014). |
| `soil_id` | Raster | Integer soil series ID for each cell, matching the rows of the soil lookup table. Not needed with uniform soil parameters. |
| `soil_lookup_table` | CSV | Strength parameters for each soil series: friction angle (column 4), cohesion (column 5), and unit weight (column 10). |
| `inventory_points` | Shapefile (points) | Landslide initiation points from an inventory, used for validation. |
| `inventory_areas` | Shapefile (polygons) | Mapped landslide and debris-flow areas, used for runout calibration. |
| `inventory_volumes_grfin` | CSV | Inventory initiation points with volumes (x, y, volume; no header), used as Grfin Tools inputs. |
| `watershed` | Shapefile (polygons) | Watersheds for calibration (e.g., HUC14). |

Example input data for Prince of Wales Island, Alaska, are available [here](https://zenodo.org/records/23681876). Input data should be copied into the `data/` folder. CSV files are included in `data/`.

## Configuration File
Each model run is controlled by a YAML configuration file in `settings/`. Copy `settings/template.yaml` to start a new run. Any soil depth parameter left blank uses its default value.

| Section | Description |
|---|---|
| `options` | Turns runout calibration to the inventory on or off. |
| `paths` | Input files and the output directory. |
| `soil_depth` | Parameters of the soil depth model (Roering, 2008), including simulation length, transport coefficient, critical gradient, soil production rate and decay, and the maximum colluvium depth. |
| `initiation` | Root cohesion, unit weight of water, and optional uniform soil parameters that replace the soil lookup table. |
| `scenarios` | Transition slope angles and growth factors to test, Grfin Tools mobility parameters (`alpha`, `beta`), an optional maximum flow volume, and the number of processors. |
| `streams` | Parameters of the Grfin Tools drainage network. |
| `growth_zones` | Initiation volume as a fraction of the full debris-flow volume, and the exaggerated runout used to define growth zones. |
| `calibration` | Default transition slope and growth factor for watersheds without inventory landslides, and the watershed ID field. |
| `validation` | ROC/AUC validation of landslide initiation, including the depth and saturation options compared, buffer distances, and the number of background points. |
| `export` | Optional outputs of the initiation step. |

## Outputs
All outputs are written to the output directory given in the configuration file.

| Output | Description |
|---|---|
| `fs.tif` | Factor of safety. |
| `source_areas.tif` | Unstable cells (1 = unstable, 0 = stable). |
| `initiation_points.csv` | Modeled initiation points and volumes (x, y, volume; no header). The initiation point of each unstable cluster is its highest cell. |
| `slope_deg.tif` | Slope (degrees). |
| `grfin_drainage/` | Settings and log of the Grfin Tools drainage network run. The stream network is written next to the DEM. |
| `exaggerated_modeled/`, `exaggerated_inventory/` | Exaggerated runout and growth zones for each transition slope. |
| `scenarios_modeled/`, `scenarios_inventory/` | Grfin Tools inundation for each combination of transition slope and growth factor, and for runout with no growth. |
| `calibration/` | Best transition slope and growth factor for each watershed, similarity of all scenarios, the calibrated watershed shapefile, and calibrated inundation maps for modeled and inventory initiation points. |
| `validation/` | ROC curves, AUC values, and background points for the initiation validation. |

## Repository Structure
```
coliflowr/
├── run.py                  # runs the full workflow
├── environment.yaml        # conda environment
├── model/                  # model code
│   ├── soil_depth.py       # colluvium depth (Roering, 2008)
│   ├── initiation.py       # slope stability and initiation points
│   ├── infinite_slope.py   # infinite slope factor of safety
│   ├── validation.py       # ROC/AUC validation of initiation
│   ├── grfin.py            # Grfin Tools runner
│   ├── grfin_drainage.py   # Grfin Tools drainage network
│   ├── growth_zones.py     # exaggerated runout and growth zones
│   ├── scenarios.py        # runout scenarios
│   └── calibration.py      # watershed calibration and calibrated maps
├── settings/               # configuration files
├── data/                   # input data
├── notebooks/              # figures
├── outputs/                # model outputs
└── img/                    # README images
```

## References
Reid, M. E., et al., 2025, Grfin Tools user guide: U.S. Geological Survey Techniques and Methods, book 14, chap. A3, [DOI].

Rinderer, M., van Meerveld, H. J., and Seibert, J., 2014, Topographic controls on shallow groundwater levels in a steep, prealpine catchment: When are the TWI assumptions valid?: Water Resources Research, 50, 6067–6080.

Roering, J. J., 2008, How well can hillslope evolution models "explain" topography? Simulating soil transport and production with high-resolution topographic data: Geological Society of America Bulletin, 120, 1248–1262.