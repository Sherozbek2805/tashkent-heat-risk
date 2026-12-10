// ============================================================================
//  Tashkent heat-risk index — satellite composites (Google Earth Engine)
//
//  Produces the three rasters used in the paper (Section 2.3):
//    LST   Landsat 8/9 Collection 2 Level-2 surface temperature   -> 30 m
//    NDVI  Sentinel-2 Level-2A (harmonized), B8/B4                -> 10 m
//    NDBI  Sentinel-2 Level-2A (harmonized), B11/B8               -> 20 m
//  Period: 1 June – 14 September 2025 (the end date below is exclusive).
//  CRS: EPSG:32642 (WGS 84 / UTM 42N). Masked pixels are written as -9999.
//
//  After export, the rasters were clipped to the mahalla polygons. Mahalla-mean
//  LST was extracted with QGIS Zonal Statistics; pixels below 15 °C (water left
//  by the cloud mask) are removed in the Python notebook.
// ============================================================================

// ---------------- configuration ----------------
var aoi = ee.Geometry.Rectangle(
  [479697.80, 4528665.07, 570753.41, 4615778.56],   // [W, S, E, N], metres
  'EPSG:32642', false
);
var START = '2025-06-01';
var END = '2025-09-15';          // exclusive
var EXPORT_CRS = 'EPSG:32642';
var NODATA = -9999;
var FOLDER = 'GEE_Tashkent';

// ============================================================================
// 1. Land surface temperature — Landsat 8/9 C2 L2, band ST_B10
// ============================================================================
function maskLandsatL2(img) {
  var qa = img.select('QA_PIXEL');
  var clear = qa.bitwiseAnd(1 << 0).eq(0)          // fill
    .and(qa.bitwiseAnd(1 << 1).eq(0))              // dilated cloud
    .and(qa.bitwiseAnd(1 << 2).eq(0))              // cirrus
    .and(qa.bitwiseAnd(1 << 3).eq(0))              // cloud
    .and(qa.bitwiseAnd(1 << 4).eq(0));             // cloud shadow
  // USGS scale factors: DN * 0.00341802 + 149.0 = Kelvin
  var lst = img.select('ST_B10').multiply(0.00341802).add(149.0).subtract(273.15);
  return ee.Image(lst.updateMask(clear).rename('LST')
                     .copyProperties(img, ['system:time_start']));
}

var landsat = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
  .merge(ee.ImageCollection('LANDSAT/LC09/C02/T1_L2'))
  .filterBounds(aoi)
  .filterDate(START, END)
  .filter(ee.Filter.lt('CLOUD_COVER', 30))
  .map(maskLandsatL2);
print('Landsat scenes:', landsat.size());           // 58 in the paper

var lst = landsat.median().clip(aoi);               // per-pixel median, °C

// ============================================================================
// 2. NDVI and NDBI — one Sentinel-2 composite, bands first, then indices
// ============================================================================
function maskS2(img) {
  var scl = img.select('SCL');
  var clear = scl.neq(3)          // cloud shadow
    .and(scl.neq(8))              // cloud, medium probability
    .and(scl.neq(9))              // cloud, high probability
    .and(scl.neq(10))             // thin cirrus
    .and(scl.neq(11));            // snow / ice
  return img.updateMask(clear);
}

var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(aoi)
  .filterDate(START, END)
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 15))
  .filter(ee.Filter.lt('MEAN_INCIDENCE_ZENITH_ANGLE_B4', 10))   // near-nadir views
  .map(maskS2);
print('Sentinel-2 scenes:', s2.size());             // 131 in the paper

var composite = s2.median();
var ndvi = composite.normalizedDifference(['B8', 'B4']).rename('NDVI').clip(aoi);
var ndbi = composite.normalizedDifference(['B11', 'B8']).rename('NDBI').clip(aoi);

// ============================================================================
// 3. Checks and exports
// ============================================================================
var stats = function (img) {
  return img.reduceRegion({
    reducer: ee.Reducer.mean().combine(ee.Reducer.minMax(), '', true),
    geometry: aoi, scale: 100, maxPixels: 1e12, bestEffort: true});
};
print('LST (°C):', stats(lst));
print('NDVI:', stats(ndvi));
print('NDBI:', stats(ndbi));

function exportImage(img, name, scale) {
  Export.image.toDrive({
    image: img.unmask(NODATA).toFloat(), description: name, folder: FOLDER,
    scale: scale, region: aoi, crs: EXPORT_CRS, maxPixels: 1e13, fileFormat: 'GeoTIFF'
  });
}
exportImage(lst, 'Tashkent_LST_2025', 30);
exportImage(ndvi, 'Tashkent_NDVI_2025', 10);
exportImage(ndbi, 'Tashkent_NDBI_2025', 20);

Map.centerObject(aoi, 11);
Map.addLayer(lst, {min: 30, max: 60, palette: ['blue', 'yellow', 'red']}, 'LST (°C)');
Map.addLayer(ndvi, {min: 0, max: 0.8, palette: ['white', 'green']}, 'NDVI');
Map.addLayer(ndbi, {min: -0.4, max: 0.4, palette: ['green', 'white', 'brown']}, 'NDBI');
