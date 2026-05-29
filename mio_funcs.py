# functions


import geopandas as gpd
import pygplates
import xarray as xr
import xesmf as xe
from shapely.geometry.polygon import Point
from shapely.geometry import Polygon, LineString
import numpy as np
import pandas as pd
import rasterio
import pygmt


# def create_geodataframe_general(pygplates_recon_geom, reconstruction_time, shapefile_attributes_list=None, flip_geom=False):
#     """ This is a general function to convert reconstructed features (e.g. 
#     reconstructed coastlines) from pygplates into a GeoDataFrame. This helps
#     avoid plotting artefacts.
#     It *should* be able to deal with either polygons OR polylines.
    
#     TO DO: Make it cycle through shapefile attributes
    
#     For polylines only: To make life easier for trenches, there is an additional parameter 'flip_geom'. 
#     Use this to invert the order of either the left OR right trenches, so they can be plotted (e.g. using pygmt) with a single command.
#     Using this parameter with a polygon won't result in any changes.
    
#     Input: 
#         - pygplates.ReconstructedFeatureGeometry (i.e., output of pygplates.reconstruct)
#     OR 
#         - pygplates.Feature
#         - recontruction time - this is just for safekeeping in the geodataframe!
#     Output: 
#         - gpd.GeoDataFrame of the feature"""
    
#     # create new and empy geodataframe
#     gdf_output = gpd.GeoDataFrame()
#     gdf_output['NAME'] = None
#     gdf_output['PLATEID1'] = None
#     gdf_output['PLATEID2'] = None
#     gdf_output['FROMAGE'] = None
#     gdf_output['TOAGE'] = None
#     gdf_output['reconstruction_time'] = None
    
#     date_line_wrapper = pygplates.DateLineWrapper()

#     names = []
#     plateid1s = []
#     plateid2s = []
#     fromages = []
#     toages = []
#     geometrys = []
#     reconstruction_times = []
#     gpml_types = []
    
#     # empty lists for shapefile attributes
#     if shapefile_attributes_list is not None:
#         shapefile_attrs_list_output = [[] for i in range(len(shapefile_attributes_list))]
    
#     for i, seg in enumerate(pygplates_recon_geom):
        
#         # if pygplates is a reconstructed feature geometry:
#         if isinstance(seg, pygplates.ReconstructedFeatureGeometry):
#             wrapped_polygons = date_line_wrapper.wrap(seg.get_reconstructed_geometry())
#             for poly in wrapped_polygons:

#                 # check if it's a polygon or polyline
#                 if isinstance(poly, pygplates.DateLineWrapper.LatLonPolygon):

#                     ring = np.array([(p.get_longitude(), p.get_latitude()) for p in poly.get_exterior_points()])
#                     name = seg.get_feature().get_name()
#                     plateid = seg.get_feature().get_reconstruction_plate_id()
#                     conjid = seg.get_feature().get_conjugate_plate_id()
#                     from_age, to_age = seg.get_feature().get_valid_time()

#                     # append things
#                     names.append(name)
#                     plateid1s.append(plateid)
#                     plateid2s.append(conjid)
#                     fromages.append(from_age)
#                     toages.append(to_age)
#                     geometrys.append(shapely.geometry.Polygon(ring))
#                     reconstruction_times.append(reconstruction_time)
#                     gpml_types.append(str(seg.get_feature().get_feature_type()))
                    
#                     # If desired shapefile atttributes is known and listed, deal with here
#                     if shapefile_attributes_list is not None:
#                         # iterate to get through shapfile attributes
#                         shapefile_attrs = seg.get_feature().get_shapefile_attributes()
#                         if shapefile_attrs:
#                             for i in range(len(shapefile_attributes_list)):
#                                 shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
#                         else:
#                             for i in range(len(shapefile_attributes_list)):
#                                 shapefile_attrs_list_output[i].append('None')
                
#                 # otherwise maybe we have a polyline
#                 elif isinstance(poly, pygplates.DateLineWrapper.LatLonPolyline):
#                     # doesn't work with flipping, trying my other way
#                     tmp = shapely.geometry.LineString([j.to_lat_lon()[::-1] for j in poly.get_points()])
#                     name = seg.get_feature().get_name()
#                     plateid = seg.get_feature().get_reconstruction_plate_id()
#                     conjid = seg.get_feature().get_conjugate_plate_id()
#                     from_age, to_age = seg.get_feature().get_valid_time()
                    
#                     names.append(name)
#                     plateid1s.append(plateid)
#                     plateid2s.append(conjid)
#                     fromages.append(from_age)
#                     toages.append(to_age)
#                     geometrys.append(shapely.geometry.LineString(tmp))
#                     reconstruction_times.append(reconstruction_time)
#                     gpml_types.append(str(seg.get_feature().get_feature_type()))
                    
#                     if shapefile_attributes_list is not None:
#                         # iterate to get through shapfile attributes
#                         shapefile_attrs = seg.get_shapefile_attributes()
#                         if shapefile_attrs:
#                             for i in range(len(shapefile_attributes_list)):
#                                 shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
#                         else:
#                             for i in range(len(shapefile_attributes_list)):
#                                 shapefile_attrs_list_output[i].append('None')
                                
#         elif isinstance(seg, pygplates.Feature):
#             wrapped_polygons = date_line_wrapper.wrap(seg.get_geometry(lambda property: True))
#             for poly in wrapped_polygons:

#                 # check if it's a polygon or polyline
#                 if isinstance(poly, pygplates.DateLineWrapper.LatLonPolygon):

#                     ring = np.array([(p.get_longitude(), p.get_latitude()) for p in poly.get_exterior_points()])
#                     name = seg.get_name()
#                     plateid = seg.get_reconstruction_plate_id()
#                     conjid = seg.get_conjugate_plate_id()
#                     from_age, to_age = seg.get_valid_time()

#                     # append things
#                     names.append(name)
#                     plateid1s.append(plateid)
#                     plateid2s.append(conjid)
#                     fromages.append(from_age)
#                     toages.append(to_age)
#                     geometrys.append(shapely.geometry.Polygon(ring)) 
#                     reconstruction_times.append(reconstruction_time)
#                     gpml_types.append(str(seg.get_feature_type()))
                    
#                     if shapefile_attributes_list is not None:
#                         # iterate to get through shapfile attributes
#                         shapefile_attrs = seg.get_shapefile_attributes()
#                         if shapefile_attrs:
#                             for i in range(len(shapefile_attributes_list)):
#                                 shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
#                         else:
#                             for i in range(len(shapefile_attributes_list)):
#                                 shapefile_attrs_list_output[i].append('None')
                            
#                 elif isinstance(poly, pygplates.DateLineWrapper.LatLonPolyline):
#                     tmp = shapely.geometry.LineString([j.to_lat_lon()[::-1] for j in poly.get_points()])

#                     name = seg.get_name()
#                     plateid = seg.get_reconstruction_plate_id()
#                     conjid = seg.get_conjugate_plate_id()
#                     from_age, to_age = seg.get_valid_time()

#                     names.append(name)
#                     plateid1s.append(plateid)
#                     plateid2s.append(conjid)
#                     fromages.append(from_age)
#                     toages.append(to_age)
#                     geometrys.append(shapely.geometry.LineString(tmp))
#                     reconstruction_times.append(reconstruction_time)
#                     gpml_types.append(str(seg.get_feature_type()))
                    
                    
#                     if shapefile_attributes_list is not None:
#                         # iterate to get through shapfile attributes
#                         shapefile_attrs = seg.get_shapefile_attributes()
#                         if shapefile_attrs:
#                             for i in range(len(shapefile_attributes_list)):
#                                 shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
#                         else:
#                             for i in range(len(shapefile_attributes_list)):
#                                 shapefile_attrs_list_output[i].append('None')
                    
#     # write to geodataframe
#     gdf_output['NAME'] = names
#     gdf_output['PLATEID1'] = plateid1s
#     gdf_output['PLATEID2'] = plateid2s
#     gdf_output['FROMAGE'] = fromages
#     gdf_output['TOAGE'] = toages
#     gdf_output['reconstruction_time'] = reconstruction_times
#     gdf_output['gpml_type'] = gpml_types
#     gdf_output = gdf_output.set_geometry(geometrys)
#     gdf_output = gdf_output.set_crs(epsg=4326)
    
#     # add the shapefile attributes
#     if shapefile_attributes_list is not None:
#         for i in range(len(shapefile_attributes_list)):
#             gdf_output['%s' % shapefile_attributes_list[i]] = shapefile_attrs_list_output[i]
    
#     return gdf_output


def create_geodataframe_general(pygplates_recon_geom, reconstruction_time, shapefile_attributes_list=None, flip_geom=False):
    """ This is a general function to convert reconstructed features (e.g. 
    reconstructed coastlines) from pygplates into a GeoDataFrame. This helps
    avoid plotting artefacts.
    It *should* be able to deal with either polygons, polylines, or points.

    For polylines only: To make life easier for trenches, there is an additional parameter 'flip_geom'. 
    Use this to invert the order of either the left OR right trenches, so they can be plotted (e.g. using pygmt) with a single command.
    Using this parameter with a polygon won't result in any changes.


    Input: 
        - pygplates.ReconstructedFeatureGeometry (i.e., output of pygplates.reconstruct)
    OR 
        - pygplates.Feature
        - recontruction time - this is just for safekeeping in the geodataframe!
    Output: 
        - gpd.GeoDataFrame of the feature


    Example usage:
    Suppose you had a geodataframe with the columns: Lat | lon | SiteNumber | AgeMin | AgeMax | Reference

    Once you have turned this into pygplates feature, assigned plate IDs, and reconstructed it to 15 Ma, 
    you would use this function to get things back into a more readable geopandas dataframe format.


    gdf_columns = ['SiteNumber', 'AgeMin', 'AgeMax', 'Reference']
    gdf_out = create_geodataframe_general(pygplates_reconstructed_feature, 15, shape_attributes_list=gdf_columns)

    """
    


    # create new and empy geodataframe
    gdf_output = gpd.GeoDataFrame()
    gdf_output['NAME'] = None
    gdf_output['PLATEID1'] = None
    gdf_output['PLATEID2'] = None
    gdf_output['FROMAGE'] = None
    gdf_output['TOAGE'] = None
    gdf_output['reconstruction_time'] = None

    date_line_wrapper = pygplates.DateLineWrapper()

    names = []
    plateid1s = []
    plateid2s = []
    fromages = []
    toages = []
    geometrys = []
    reconstruction_times = []
    gpml_types = []

    # empty lists for shapefile attributes
    if shapefile_attributes_list is not None:
        shapefile_attrs_list_output = [[] for i in range(len(shapefile_attributes_list))]

    for i, seg in enumerate(pygplates_recon_geom):
        # if pygplates is a reconstructed feature geometry:
        if isinstance(seg, pygplates.ReconstructedFeatureGeometry):
            try:
                wrapped_polygons = date_line_wrapper.wrap(seg.get_reconstructed_geometry())
                for poly in wrapped_polygons:
                    # check if it's a polygon or polyline
                    if isinstance(poly, pygplates.DateLineWrapper.LatLonPolygon):
        
                        ring = np.array([(p.get_longitude(), p.get_latitude()) for p in poly.get_exterior_points()])
                        name = seg.get_feature().get_name()
                        plateid = seg.get_feature().get_reconstruction_plate_id()
                        conjid = seg.get_feature().get_conjugate_plate_id()
                        from_age, to_age = seg.get_feature().get_valid_time()
        
                        # append things
                        names.append(name)
                        plateid1s.append(plateid)
                        plateid2s.append(conjid)
                        fromages.append(from_age)
                        toages.append(to_age)
                        geometrys.append(Polygon(ring))
                        reconstruction_times.append(reconstruction_time)
                        gpml_types.append(str(seg.get_feature().get_feature_type()))
                        
                        # If desired shapefile atttributes is known and listed, deal with here
                        if shapefile_attributes_list is not None:
                            # iterate to get through shapfile attributes
                            shapefile_attrs = seg.get_feature().get_shapefile_attributes()
                            if shapefile_attrs:
                                for i in range(len(shapefile_attributes_list)):
                                    shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
                            else:
                                for i in range(len(shapefile_attributes_list)):
                                    shapefile_attrs_list_output[i].append('None')
                    
                    # otherwise maybe we have a polyline
                    elif isinstance(poly, pygplates.DateLineWrapper.LatLonPolyline):
                        # doesn't work with flipping, trying my other way
                        tmp = LineString([j.to_lat_lon()[::-1] for j in poly.get_points()])
                        name = seg.get_feature().get_name()
                        plateid = seg.get_feature().get_reconstruction_plate_id()
                        conjid = seg.get_feature().get_conjugate_plate_id()
                        from_age, to_age = seg.get_feature().get_valid_time()
                        
                        names.append(name)
                        plateid1s.append(plateid)
                        plateid2s.append(conjid)
                        fromages.append(from_age)
                        toages.append(to_age)
                        geometrys.append(LineString(tmp))
                        reconstruction_times.append(reconstruction_time)
                        gpml_types.append(str(seg.get_feature().get_feature_type()))
                        
                        if shapefile_attributes_list is not None:
                            # iterate to get through shapfile attributes
                            shapefile_attrs = seg.get_shapefile_attributes()
                            if shapefile_attrs:
                                for i in range(len(shapefile_attributes_list)):
                                    shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
                            else:
                                for i in range(len(shapefile_attributes_list)):
                                    shapefile_attrs_list_output[i].append('None')

            # --- if the above errors, it is a point, not a polygon or polyline
            except TypeError:
                point = seg.get_feature()
                plat, plon = point.get_geometry().to_lat_lon()
                # reconstructed coordinates
                recon_point = seg.get_reconstructed_geometry()
                rlat, rlon = recon_point.to_lat_lon()

                # get feature attributes
                fromages.append(point.get_valid_time()[0])
                toages.append(point.get_valid_time()[1])
                plateid1s.append(point.get_reconstruction_plate_id())
                plateid2s.append(point.get_conjugate_plate_id())
                gpml_types.append(str(point.get_feature_type()))
                
                # convert point into shapely geometry
                geometry = Point(rlon, rlat)
                geometrys.append(geometry)

                reconstruction_times.append(reconstruction_time)

                
                # If desired shapefile atttributes is known and listed, deal with here
                if shapefile_attributes_list is not None:
                    # iterate to get through shapfile attributes
                    shapefile_attrs = seg.get_feature().get_shapefile_attributes()
                    if shapefile_attrs:
                        for i in range(len(shapefile_attributes_list)):
                            shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
                    else:
                        for i in range(len(shapefile_attributes_list)):
                            shapefile_attrs_list_output[i].append('None')

                
        elif isinstance(seg, pygplates.Feature):
            wrapped_polygons = date_line_wrapper.wrap(seg.get_geometry(lambda property: True))
            for poly in wrapped_polygons:

                # check if it's a polygon or polyline
                if isinstance(poly, pygplates.DateLineWrapper.LatLonPolygon):

                    ring = np.array([(p.get_longitude(), p.get_latitude()) for p in poly.get_exterior_points()])
                    name = seg.get_name()
                    plateid = seg.get_reconstruction_plate_id()
                    conjid = seg.get_conjugate_plate_id()
                    from_age, to_age = seg.get_valid_time()

                    # append things
                    names.append(name)
                    plateid1s.append(plateid)
                    plateid2s.append(conjid)
                    fromages.append(from_age)
                    toages.append(to_age)
                    geometrys.append(Polygon(ring)) 
                    reconstruction_times.append(reconstruction_time)
                    gpml_types.append(str(seg.get_feature_type()))
                    
                    if shapefile_attributes_list is not None:
                        # iterate to get through shapfile attributes
                        shapefile_attrs = seg.get_shapefile_attributes()
                        if shapefile_attrs:
                            for i in range(len(shapefile_attributes_list)):
                                shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
                        else:
                            for i in range(len(shapefile_attributes_list)):
                                shapefile_attrs_list_output[i].append('None')
                            
                elif isinstance(poly, pygplates.DateLineWrapper.LatLonPolyline):
                    tmp = LineString([j.to_lat_lon()[::-1] for j in poly.get_points()])

                    name = seg.get_name()
                    plateid = seg.get_reconstruction_plate_id()
                    conjid = seg.get_conjugate_plate_id()
                    from_age, to_age = seg.get_valid_time()

                    names.append(name)
                    plateid1s.append(plateid)
                    plateid2s.append(conjid)
                    fromages.append(from_age)
                    toages.append(to_age)
                    geometrys.append(LineString(tmp))
                    reconstruction_times.append(reconstruction_time)
                    gpml_types.append(str(seg.get_feature_type()))
                    
                    
                    if shapefile_attributes_list is not None:
                        # iterate to get through shapfile attributes
                        shapefile_attrs = seg.get_shapefile_attributes()
                        if shapefile_attrs:
                            for i in range(len(shapefile_attributes_list)):
                                shapefile_attrs_list_output[i].append(shapefile_attrs.get('%s' % shapefile_attributes_list[i]))
                        else:
                            for i in range(len(shapefile_attributes_list)):
                                shapefile_attrs_list_output[i].append('None')
                    
    # write to geodataframe
    gdf_output['NAME'] = names
    gdf_output['PLATEID1'] = plateid1s
    gdf_output['PLATEID2'] = plateid2s
    gdf_output['FROMAGE'] = fromages
    gdf_output['TOAGE'] = toages
    gdf_output['reconstruction_time'] = reconstruction_times
    gdf_output['gpml_type'] = gpml_types
    gdf_output = gdf_output.set_geometry(geometrys)
    gdf_output = gdf_output.set_crs(epsg=4326)

    # add the shapefile attributes
    if shapefile_attributes_list is not None:
        for i in range(len(shapefile_attributes_list)):
            gdf_output['%s' % shapefile_attributes_list[i]] = shapefile_attrs_list_output[i]

    return gdf_output





def regrid_to_alternative_resolution(ds_in, output_resolution, lon_min, lon_max, lat_min, lat_max, output_file, output_filename=False, regridding_algorithm="conservative", periodic=False):
    # Function to regrid xarray dataset to a different resolution.
    
    # ---- Set the target resolution.

    # if going from lower to higher resolution, 
    # "conservative and nearest_s2d will preserve the original coarse grid structure (although the data is now defined on a finer grid.)""
    # see https://xesmf.readthedocs.io/en/stable/notebooks/Compare_algorithms.html
    ds_out = xr.Dataset({"lat": (["lat"],
                                 np.arange(lat_min, lat_max + output_resolution, output_resolution), 
                                 {"units": "degrees_north", "standard_name": "latitude"}),
                         "lon": (["lon"], np.arange(lon_min, lon_max + output_resolution, output_resolution), 
                                 {"units": "degrees_east", "standard_name": "longitude"})})

    # create the Regridder
    regridder = xe.Regridder(ds_in, ds_out, regridding_algorithm, periodic=periodic)
    
    # apply the regridder. Results in a xarray.dataset
    ds_out_newres = regridder(ds_in, keep_attrs=True)

    # update the title to reflect the new resolution
    try:
        previous_title = ds_in.attrs['title']
        ds_out_newres.attrs['title'] = '%s, regridded to %sx%s degrees' % (previous_title, output_resolution, output_resolution)
    except KeyError:
        ds_out_newres.attrs['title'] = 'regridded to %sx%s degrees' % (output_resolution, output_resolution)

    # Save file if desired
    if output_filename is True:
        # save file
        comp = dict(zlib=True, complevel=5)
        encoding = {var: comp for var in ds_out_newres.data_vars}
    
        ds_out_newres.to_netcdf(output_file, mode='w', compute=True, encoding=encoding, format="NETCDF4_CLASSIC")
    else:
        pass
    
    return ds_out_newres


def read_rotation_file_pandas(rotation_file_path):
    rotation_file = pd.read_csv(rotation_file_path, names=['PLATEID1', 'age', 'lat', 'lon', 'angle', 'PLATEID2', 'comment'],
                                sep=r'\s+', comment='!')
    
    # get comments. This is hard to do with pandas only, so reading in the file again
    with open(rotation_file_path, 'r') as f:
        lines = f.readlines()
        output = []

        comment = '!'
        for line in lines:
            head, sep, tail = line.partition(comment)
            tail = tail.strip('\n')
            output.append(tail)
        
    rotation_file['comment'] = output
    
    return rotation_file


def convert_gdf_to_raster(gdf, z_column, fill_value=np.nan, grid_spacing=0.1, lon_min=-180, lon_max=180, lat_min=-90, lat_max=90):
    """
    Convert geodataframe into a netcdf using rasterio/rasterize
    Defaults to 0.1° and -180/180/-90/90.
    Then pass the raster to xarray, so we can save the netcdf out nicely.

    """
    # Specify. Otherwise default to 0.1° -180/180/-90/90
    
    # print('...... Defaulting to 0.1° global grid')
    lat_shape = int((180 / grid_spacing) + 1)
    lon_shape = int((360 / grid_spacing) + 1)

    output_shape = (lat_shape, lon_shape)

    output_transform = rasterio.Affine(
        grid_spacing, 0.0, lon_min - (grid_spacing/2), 0.0, grid_spacing, lat_min -(grid_spacing/2))
    # NOTE ref point is bottom left corner)
    lats = np.arange(lat_min, lat_max + grid_spacing, grid_spacing)
    lons = np.arange(lon_min, lon_max + grid_spacing, grid_spacing)

    # convert geometries to raster based on HEIGHT column
    raster = rasterio.features.rasterize([(x.geometry, x[z_column]) for i, x in gdf.iterrows()],
                                         out_shape=output_shape,
                                         transform=output_transform,
                                         fill=fill_value,
                                         all_touched=True)

    # convert to xarray, since that makes saving it out nicely easier
    da_raster = xr.DataArray(raster, coords=[lats, lons], dims=('lat', 'lon'), name='z')

    # convert to dataset and add some attributes
    ds_raster = da_raster.to_dataset()

    # round lats and lons, to ensure we can safely add them
    # because xarray is annoying sometimes
    ds_raster['lat'] = np.round(ds_raster.lat.values, 3)
    ds_raster['lon'] = np.round(ds_raster.lon.values, 3)

    ds_raster['z'].attrs = {
        'actual_range': np.array([np.nanmin(ds_raster.z), np.nanmax(ds_raster.z)], dtype=np.float32)}
    ds_raster['lat'].attrs = {
        'long_name': "latitude", 'standard_name': "latitude", 'units': "degrees_north",
        'actual_range': np.array([np.nanmin(ds_raster.lat), np.nanmax(ds_raster.lat)], dtype=np.float32)}
    ds_raster['lon'].attrs = {
        'long_name': "longitude", 'standard_name': "longitude", 'units': "degrees_east",
        'actual_range': np.array([np.nanmin(ds_raster.lon), np.nanmax(ds_raster.lon)], dtype=np.float32)}
        
    # global attributes
    # ds_raster.attrs['history'] = "created %s" % (
    #     datetime.now().strftime('%Y-%m-%d %H:%M'))
    # compress so it doesn't take a ridiculous amount of space!
    # comp = dict(zlib=True, complevel=5)
    # encoding = {var: comp for var in ds_raster.data_vars}

    # ds_lip_raster.to_netcdf('%s/reconstructed_%s_%sMa.nc' % (path_output_grids, feature_type, time), encoding=encoding)
    return ds_raster


def gplately_raster_to_xarray(raster, raster_name, raster_units):
    
    # check the order of lats
    if raster.lats.min () < raster.lats.max():
        ds_raster = xr.Dataset(data_vars=dict(z=(["lat", "lon"], 
                                                 raster.data, {"long_name": raster_name,
                                                               "units": raster_units,
                                                               "actual_range": np.array([np.nanmin(raster.data), np.nanmax(raster.data)], dtype=np.float32)})),
                               coords=dict(lon=(["lon"], raster.lons.astype('float32'),
                                                {"long_name": "longitude", "units": "degrees_east", "standard_name": "longitude", 
                                                 "actual_range": np.array([raster.lons.min(), raster.lons.max()], dtype=np.float32)}),
                                           lat=(["lat"], (raster.lats).astype('float32'),
                                                {"long_name": "latitude", "units": "degrees_north", "standard_name": "latitude", 
                                                 "actual_range": np.array([raster.lats.min(), raster.lats.max()], dtype=np.float32)})))
    else:
        # otherwise the lats are in DESCENDING order, which means we need to flip the data and lats (otherwise the grid will be upside down later)
        ds_raster = xr.Dataset(data_vars=dict(z=(["lat", "lon"],
                                                 np.flipud(raster.data), {"long_name": raster_name,
                                                                          "units": raster_units,
                                                                          "actual_range": np.array([np.nanmin(raster.data), np.nanmax(raster.data)], dtype=np.float32)})),
                               coords=dict(lon=(["lon"], raster.lons.astype('float32'),
                                                {"long_name": "longitude", "units": "degrees_east", "standard_name": "longitude", 
                                                 "actual_range": np.array([raster.lons.min(), raster.lons.max()], dtype=np.float32)}),
                                           lat=(["lat"], np.flipud(raster.lats).astype('float32'),
                                                {"long_name": "latitude", "units": "degrees_north", "standard_name": "latitude", 
                                                 "actual_range": np.array([raster.lats.min(), raster.lats.max()], dtype=np.float32)})))
        
    return ds_raster



def create_2deg_version(filepath_in, var_name='topo'):

    # Create 2 degree version of MioMIP2 paleogeography. 
    # This version also fixes the 'seam' at the antimeridian

    # read into xarray for regridding to 2deg
    ds_in = xr.open_dataset(filepath_in)

    # regrid to 2deg
    ds_2deg = regrid_to_alternative_resolution(ds_in, 2, lon_min=-180, lon_max=180, 
        lat_min=-90, lat_max=90, output_file=None, output_filename=False, regridding_algorithm="conservative")


    # ----- Need to also make a version at 0-360° (and copy the values from 180° to the other ds) because otherwise we get artefacts at 180°
    # convert to 0-360 format with GMT. It gives a nicer result than xarray right now
    # as GMT just modifies the netcdf header, and it doesn't actually interpolate anything

    with pygmt.clib.Session() as session:
        with (session.virtualfile_out(kind="grid") as voutgrid):
            session.call_module(module='grdedit', args=("%s -R0/360/-90/90 -S -G%s" % (filepath_in, voutgrid)))

            # pygmt returns a xr.DataArray, not a dataset
            da_15m_0_360: xr.DataArray = session.virtualfile_to_raster(vfname=voutgrid, kind="grid")

    da_2deg_0_360 = regrid_to_alternative_resolution(da_15m_0_360, 2, lon_min=0, lon_max=360, lat_min=-90, lat_max=90, 
        output_file=None, output_filename=False)

    # Copy working values for -180/180 longitude into main MioMIP2 grid
    ds_2deg[var_name].loc[dict(lon=-180)] = da_2deg_0_360.sel(lon=180)
    ds_2deg[var_name].loc[dict(lon=180)] = da_2deg_0_360.sel(lon=180)

    # ---- get land sea mask
    with pygmt.clib.Session() as session:
        with (session.virtualfile_in(check_kind="raster", data=ds_2deg[var_name]) as in_grid,
        session.virtualfile_out(kind="grid") as tmpgrid,
        session.virtualfile_out(kind="grid") as voutgrid):
            session.call_module(module='grdedit', args=("%s -G%s -fg" % (in_grid, tmpgrid)))
            session.call_module(module='grdclip', args=("%s -Sb0/0 -Sa0/1+e -G%s " % (tmpgrid, voutgrid)))
            da_lsmask: xr.DataArray = session.virtualfile_to_raster(vfname=voutgrid, kind="grid")
            
    ds_2deg['landmask'] = da_lsmask
    ds_2deg['landmask'].attrs = {'long_name': 'landseamask'}

    ds_out = ds_2deg.copy()

    return ds_out
