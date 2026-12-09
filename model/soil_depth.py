# Soil Depth Model (Nonlinear Hillslope Evolution)
# Description: Generates colluvium depths using nonlinear hillslope sediment transport
# and exponential soil production (Roering, 2008; code originally from Josh Roering).
# Python translation of soil_depth.m.
#
# Author: Nicolas Mathews

import time as timer

import numpy as np


def matlab_gradient(z, dx):
    """First derivatives like MATLAB's gradient: returns (dz/dx, dz/dy).

    dz/dx is along columns, dz/dy is along rows (rows increase downward, as in MATLAB).
    Central differences in the interior, one-sided differences at the edges.
    """
    dz_drow, dz_dcol = np.gradient(z, dx)
    return dz_dcol, dz_drow


def matlab_laplacian(z, dx):
    """Laplacian equal to MATLAB's 4*del2(z,dx) in 2D.

    Second differences in the interior; edges use linear extrapolation of the
    second differences, as MATLAB's del2 does.
    """
    lap = np.zeros_like(z)

    for axis in (0, 1):
        zm = np.moveaxis(z, axis, 0)
        d2 = np.empty_like(zm)

        # Interior Second Differences
        d2[1:-1] = (zm[2:] - 2 * zm[1:-1] + zm[:-2]) / dx**2

        # Linear Extrapolation at Edges
        d2[0] = 2 * d2[1] - d2[2]
        d2[-1] = 2 * d2[-2] - d2[-3]

        lap += np.moveaxis(d2, 0, axis)

    return lap


def apply_max_depth(depth, max_depth):
    """Set any soil depth greater than max_depth (m) to max_depth. None = no limit."""
    if max_depth is None:
        return depth
    depth = depth.copy()
    depth[depth > max_depth] = max_depth   # NaNs are unchanged
    return depth


def soil_depth_model(z, x_cellsize, sd_cfg=None):
    """Run the nonlinear hillslope evolution model and return soil depth (m).

    z           DEM (m), NaN outside the domain
    x_cellsize  cell size (m), assumed square
    sd_cfg      dictionary of model parameters (the soil_depth section of the settings file);
                any parameter left out or left blank uses the default below
    """

    # Default Parameters (Same as soil_depth.m)
    p = {
        "end_time": 5000,                # simulation length (yr)
        "time_step": 1,                  # dt (yr)
        "initial_depth": 1.0,            # initial soil depth everywhere (m)
        "transport_coefficient": 0.005,  # K
        "critical_gradient": 1.25,       # Sc
        "production_rate": 0.0003,       # Po, maximum soil production rate (m/yr)
        "production_decay": 3,           # mu, soil production decay with depth (1/m)
        "density_ratio": 2.0,            # prps, rock-to-soil density ratio
        "gradient_tolerance": 0.025,     # grac, fraction below Sc treated as hillslope
        "slope_dependent_production": False,   # slopeprod
        "depth_dependent_transport": False,    # depthK (background parameters only)
        "depth_K_alpha": 0.007,          # backalpha
        "depth_K_beta": -2,              # backbeta
        "progress_interval": 100,        # print progress every this many steps
        "max_depth": None,               # upper limit on soil depth (m); None = no limit
    }
    if sd_cfg is not None:
        p.update({k: v for k, v in sd_cfg.items() if v is not None})

    # Predefined Parameters
    dx = x_cellsize
    dt = p["time_step"]
    Sc = p["critical_gradient"]
    Po = p["production_rate"]
    mu = p["production_decay"]
    prps = p["density_ratio"]
    grac = p["gradient_tolerance"]
    endtime = p["end_time"]
    interval = 1000   # same as MATLAB; sets the run length to end_time + 500 yr (see below)

    # Initial Surfaces
    z = z.astype(float).copy()
    zrock = z - p["initial_depth"]
    K = np.full_like(z, p["transport_coefficient"])

    # Number of Steps (Same Stopping Rule as MATLAB: time <= endtime + interval/2)
    n_steps = int(np.floor((endtime + interval / 2) / dt)) + 1

    print(f"Running soil depth model: {n_steps} steps...")
    start = timer.time()
    sim_time = 0

    for step in range(1, n_steps + 1):
        zstore = z.copy()

        # Depth-Dependent Transport Coefficient (Background Parameters)
        if p["depth_dependent_transport"]:
            a, b = p["depth_K_alpha"], p["depth_K_beta"]
            K = (a / b) * (np.exp(b * (z - zrock)) - 1)

        # Calculate Gradient
        dzdx, dzdy = matlab_gradient(z, dx)
        grad = np.sqrt(dzdx**2 + dzdy**2)

        # Identify Points Where Gradients are Near or Exceed Sc
        gradless = grad < (Sc - grac * Sc)   # NaN gradients are False
        gradmore = ~gradless

        # Lower Bedrock Surface (Soil Production)
        with np.errstate(invalid="ignore", over="ignore"):
            if p["slope_dependent_production"]:
                cosin = np.cos(np.arctan(grad))
                zrock = zrock - ((dt * Po) / cosin) * np.exp(-mu * (z - zrock) * cosin)
            else:
                zrock = zrock - (dt * Po) * np.exp(-mu * (z - zrock))

            # Erode Hillslope Nodes According to Nonlinear Transport
            den = 1 - (grad / Sc) ** 2
            d2zdx, d2zdxy = matlab_gradient(dzdx, dx)
            _, d2zdy = matlab_gradient(dzdy, dx)
            lap = matlab_laplacian(z, dx)
            num2 = 2 * ((dzdx**2) * d2zdx + (dzdy**2) * d2zdy + 2 * dzdy * dzdx * d2zdxy)
            z = z + (gradless * (dt / prps) * K) * ((lap / den) + (num2 / (Sc * Sc * den * den)))
        z = np.where(np.isnan(z), zstore, z)

        # If Erosion Exceeds Soil Thickness, Set Surface Elevation Equal to Bedrock
        # (Written with multiplication, as in MATLAB, so NaNs behave the same way)
        z = gradless * ((zrock * (z <= zrock)) + (z * (z > zrock))) + gradmore * zrock
        z = np.where(np.isnan(z), zstore, z)

        sim_time += dt

        # Progress
        if step % p["progress_interval"] == 0 or step == n_steps:
            elapsed = timer.time() - start
            remaining = elapsed / step * (n_steps - step)
            print(f"  {step}/{n_steps} steps ({sim_time:.0f} yr), "
                  f"about {remaining / 60:.1f} min remaining")

    # Output
    soil_depth = z - zrock

    # Set Upper Limit for Soil Depth
    soil_depth = apply_max_depth(soil_depth, p["max_depth"])
    print(f"Soil depth model complete in {(timer.time() - start) / 60:.1f} min.")

    return soil_depth
