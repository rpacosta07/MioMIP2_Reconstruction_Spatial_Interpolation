import numpy as np
import scipy as sp
import xarray as xr
from scipy.interpolate import griddata
from pykrige.ok import OrdinaryKriging
from pykrige.uk import UniversalKriging



def wrap_lon_360_to_180(ds, lon_name='lon'):
    """
    Converts longitude coordinates from 0-360 to -180-180 and 
    re-sorts the dataset so the map doesn't look 'split'.
    """
    # 1. Shift the values using modulo arithmetic
    # (lon + 180) % 360 - 180 converts 0->0, 180->180, 190->-170, 359->-1
    new_lon = ((ds[lon_name] + 180) % 360) - 180
    
    # 2. Assign the new coordinates back to the dataset
    ds = ds.assign_coords({lon_name: new_lon})
    
    # 3. Sort by longitude to ensure data is continuous 
    # (otherwise you'll have a jump from 179 to -180)
    ds = ds.sortby(lon_name)

    return ds

#Revert lon back to 0-360 for plotting with Cartopy
def wrap_lon_180_to_360(ds, lon_name='lon'):
    """
    Converts longitude coordinates from -180-180 to 0-360 and 
    re-sorts the dataset so the map is continuous.
    """
    # 1. Shift the values using modulo arithmetic
    # -180 becomes 180, -1 becomes 359, 0 remains 0, 179 remains 179
    new_lon = ds[lon_name] % 360
    
    # 2. Assign the new coordinates back to the dataset
    ds = ds.assign_coords({lon_name: new_lon})
    
    # 3. Sort by longitude to ensure data is continuous 
    # (otherwise you'll have a jump from 359 back to 0)
    ds = ds.sortby(lon_name)
    
    # Replace the shifted lon with a perfectly spaced version
    # This removes the tiny floating-point jitter that upsets Cartopy
    start = ds[lon_name].values[0]
    stop = ds[lon_name].values[-1]
    num = len(ds[lon_name])
    
    ds = ds.assign_coords({lon_name: np.linspace(start, stop, num)})
    
    return ds


#--- IGNORE ---
# Typical spatial interpolation tool for linear, nearest, cubic neighbor methods. Default is nearest. 
# This is fast but can leave some undesired artifacts if there are large gaps in the data.


def fast_interpolate(
    da, method="nearest", lon_dim="lon", lat_dim="lat"
):
    """Fills NaNs in a 3D xarray DataArray [time, lat, lon] using a specified

    spatial interpolation method.

    Parameters:
    -----------
    da : xr.DataArray
        The input 3D DataArray with missing values.
    method : str, optional
        The interpolation method to use. Options include:
        'nearest', 'linear', 'cubic'. Default is 'nearest'.
    lon_dim : str, optional
        Name of the longitude dimension. Default is 'lon'.
    lat_dim : str, optional
        Name of the latitude dimension. Default is 'lat'.

    Returns:
    --------
    xr.DataArray
        The DataArray with spatial NaNs interpolated.
    """

    # 1. Define the internal 2D processing function
    def _fill_spatial_nans_2d(slice_2d, lon_grid, lat_grid, interp_method):
        invalid_mask = np.isnan(slice_2d)

        # If the entire slice is NaN (e.g., bad time step), return it as-is
        if np.all(invalid_mask):
            return slice_2d

        valid_mask = ~invalid_mask

        # Coordinates of valid and missing data
        coords_valid = np.array([lon_grid[valid_mask], lat_grid[valid_mask]]).T
        coords_missing = np.array(
            [lon_grid[invalid_mask], lat_grid[invalid_mask]]
        ).T

        values_valid = slice_2d[valid_mask]

        # Interpolate using the user-specified method
        filled_values = griddata(
            coords_valid,
            values_valid,
            coords_missing,
            method=interp_method,
        )

        # Patch the missing values back into the slice
        filled_slice = slice_2d.copy()
        filled_slice[invalid_mask] = filled_values
        return filled_slice

    # 2. Generate the 2D spatial coordinate meshes
    lon_mesh, lat_mesh = np.meshgrid(da[lon_dim].values, da[lat_dim].values)

    # 3. Broadcast the 2D function along the non-core dimensions (e.g., 'time')
    da_filled = xr.apply_ufunc(
        _fill_spatial_nans_2d,
        da,
        input_core_dims=[[lat_dim, lon_dim]],
        output_core_dims=[[lat_dim, lon_dim]],
        vectorize=True,
        dask="parallelized",
        kwargs={
            "lon_grid": lon_mesh,
            "lat_grid": lat_mesh,
            "interp_method": method,
        },
    )

    return da_filled


#--- IGNORE ---

# More advanced spatial interpolation using Kriging. 
# This is much slower but can produce smoother results and better handle large gaps in the data. 
# It also allows for variogram modeling which can capture spatial correlation structures in the data.

def slow_interpolate(da, method, variogram_model, spacing=100):
    """Spatially interpolates NaN values in an xarray.DataArray across a time loop.

    Parameters:
    - da: xarray.DataArray with dimensions [time, lat, lon]
    - method: str, 'ordinary' or 'universal' Kriging
    - variogram_model: str, e.g., 'linear', 'gaussian', 'spherical'
    - spacing: int, the number of closest points to consider for interpolation

    Returns:
    - da_filled: xarray.DataArray with interpolated NaN values
    """
    # 1. Safely copy the input data so we don't accidentally corrupt the original variable
    da_filled = da.copy(deep=True)

    # Get coordinate arrays
    lons = da_filled.lon.values
    lats = da_filled.lat.values
    times = da_filled.time.values

    # Create a 2D grid mesh for the coordinates
    lon_grid, lat_grid = np.meshgrid(lons, lats)

    print(f"Starting interpolation using {method} Kriging...")

    # Loop over the time dimension
    for t_idx in range(len(times)):
        print(f"Processing time step {t_idx + 1}/{len(times)}: {times[t_idx]}")

        # Extract the 2D spatial slice for the current time step
        data_slice = da_filled.isel(time=t_idx).values

        # Identify where data is valid and where it is NaN
        nan_mask = np.isnan(data_slice)

        # If there are no NaNs, skip to the next time step
        if not np.any(nan_mask):
            continue

        # If the entire slice is NaN, we cannot interpolate
        if np.all(nan_mask):
            print(f"Warning: Time step {times[t_idx]} is entirely NaN. Skipping.")
            continue

        # Gather known data points (training data)
        train_lon = lon_grid[~nan_mask]
        train_lat = lat_grid[~nan_mask]
        train_val = data_slice[~nan_mask]

        # Gather target coordinates where we need to predict
        target_lon = lon_grid[nan_mask]
        target_lat = lat_grid[nan_mask]

        predicted_vals = []
        skip_assignment = False

        # Loop through each NaN point individually using localized subsets
        for t_lon, t_lat in zip(target_lon, target_lat):
            # Calculate squared distance from this NaN point to all valid points
            dist_sq = (train_lon - t_lon) ** 2 + (train_lat - t_lat) ** 2

            # Take only the closest # points
            closest_indices = np.argsort(dist_sq)[:spacing]  # Adjust this number based on performance needs

            local_lon = train_lon[closest_indices]
            local_lat = train_lat[closest_indices]
            local_val = train_val[closest_indices]

            try:
                # Initialize the chosen Kriging option
                if method.lower() == "ordinary":
                    krige = OrdinaryKriging(
                        local_lon,
                        local_lat,
                        local_val,
                        variogram_model=variogram_model,
                        verbose=False,
                        enable_plotting=False,
                    )
                elif method.lower() == "universal":
                    krige = UniversalKriging(
                        local_lon,
                        local_lat,
                        local_val,
                        variogram_model=variogram_model,
                        drift_terms=["linear"],
                        verbose=False,
                        enable_plotting=False,
                    )
                else:
                    raise ValueError(
                        f"Unknown method '{method}'. Use 'ordinary' or 'universal'."
                    )

                # Predict just for this single point
                val, _ = krige.execute(
                    "points", np.array([t_lon]), np.array([t_lat])
                )
                predicted_vals.append(val[0])

            except Exception as e:
                print(
                    f"Kriging failed at point ({t_lon}, {t_lat}) for time step {times[t_idx]} due to: {e}"
                )
                skip_assignment = True
                break  # Break out of point loop if calculations fall apart

        # --- MOVED OUTSIDE THE NESTED LOOP ---
        # Map the predicted values back only after calculating all target points for this timestamp
        if not skip_assignment and len(predicted_vals) == len(target_lon):
            data_slice[nan_mask] = predicted_vals
            da_filled.isel(time=t_idx).values = data_slice

    return da_filled
