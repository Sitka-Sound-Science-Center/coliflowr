<p align="center">
  <img src="img/coliflowr-banner.png" alt="coliflowr" width="700">
</p>

# coliflowr: colluvium to debris-flow runout at the regional scale
coliflowr is a Python-based framework for modeling the spatial distribution of colluvium depth, shallow landslide initiation, and debris-flow inundation (i.e., runout) in soil-mantled landscapes. Full README and user guide in progress.

Nicolas W. Mathews: nmathews@sitkascience.org | nicolaswmathews@gmail.com  
Joshua J. Roering: jroering@uoregon.edu

## Description
coliflowr first estimates colluvium depth throughout the landscape by simulating soil production and nonlinear flux as described by Roering (2008). Groundwater height is estimated using an empirical relationship relating topographic wetness index to saturation ratio. The infinite slope model is then used to calculated slope stability. Volumes and locations of unstable clusters of cells are then used as inputs to Grfin Tools (cite) to calculate debris-flow inundation. Entrainment of material, resulting in volumetric growth, is considered during debris-flow transport. Entrainment is calibrated to each watershed within the landscape by adjusting the volumetric growth factor and transition slope, or the threshold slope angle at which entrainment occurs. These values are optimized by comparing modeled inundation outputs to landslides from an inventory.

This Python framework was modified and expanded from [this MATLAB code](https://github.com/Sitka-Sound-Science-Center/debris-flow-initiation-runout) with assistance from Claude (Anthropic). The code has been verified by N. Mathews, and results have been validated against outputs from the original MATLAB code.

## Installation
In progress.

## Model Inputs
In progress.

## Configuration File
In progress.

## Outputs
In progress.

## Repository Structure
In progress.

## Citation
