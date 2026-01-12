"""
Hotspot analysis and spatial statistics module.
Implements Getis-Ord Gi* and Local Moran's I statistics based on research methodology.
"""
import ee
import numpy as np
import pandas as pd
import geopandas as gpd
from typing import Dict, List, Tuple, Optional
from shapely.geometry import Point
from libpysal.weights import KNN
from esda.getis_ord import G_Local
from esda.moran import Moran_Local
from scipy import stats
from app.core.config import settings


class HotspotAnalyzer:
    """Analyzer for UHI hotspot detection using advanced spatial statistics."""
    
    def __init__(self):
        """Initialize hotspot analyzer."""
        self.sample_points = settings.SAMPLE_POINTS_DEFAULT
        self.knn_neighbors = settings.KNN_NEIGHBORS
    
    def create_spatial_weights(self, df: pd.DataFrame, k: int = 8) -> Tuple[KNN, gpd.GeoDataFrame]:
        """Create spatial weights matrix using K-Nearest Neighbors."""
        geometry = [Point(xy) for xy in zip(df['longitude'], df['latitude'])]
        gdf = gpd.GeoDataFrame(df, geometry=geometry, crs='EPSG:4326')
        w = KNN.from_dataframe(gdf, k=k)
        return w, gdf

    def getis_ord_analysis(self, values: np.ndarray, weights: KNN) -> Dict:
        """Perform Getis-Ord Gi* local spatial autocorrelation analysis."""
        gi_star = G_Local(values, weights, star=True)
        return {
            'z_scores': gi_star.Zs,
            'p_values': gi_star.p_norm,
            'hotspots': (gi_star.Zs > 1.96) & (gi_star.p_norm < 0.05)
        }

    def moran_analysis(self, values: np.ndarray, weights: KNN) -> Dict:
        """Perform Local Moran's I spatial autocorrelation analysis."""
        moran_local = Moran_Local(values, weights)
        # Handle p-value attribute name variations in PySAL versions
        p_values = getattr(moran_local, 'p_sim', getattr(moran_local, 'p_z_sim', None))
        if p_values is None:
            p_values = 2 * (1 - stats.norm.cdf(np.abs(moran_local.z_sim)))
            
        significance = p_values < 0.05
        # Quadrant 1 = High-High (Hotspots)
        hotspots = (moran_local.q == 1) & significance
        
        return {
            'indices': moran_local.Is,
            'p_values': p_values,
            'hotspots': hotspots
        }

    def perform_consensus_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Perform the full consensus analysis using Gi* and Moran's I across multiple variables.
        Validates hotspots where both methods agree.
        """
        variables = ['LST', 'NDVI', 'NTL']
        w, gdf = self.create_spatial_weights(df, k=self.knn_neighbors)
        
        # Initialize consensus tracking
        gdf['hotspot_votes'] = 0
        
        for var in variables:
            if var not in df.columns:
                continue
                
            values = df[var].values
            if len(np.unique(values)) <= 1:
                continue
                
            # Run both analyses
            gi_results = self.getis_ord_analysis(values, w)
            moran_results = self.moran_analysis(values, w)
            
            # Identify consensus: both agree it's a hotspot
            consensus = gi_results['hotspots'] & moran_results['hotspots']
            gdf[f'{var}_consensus'] = consensus
            gdf['hotspot_votes'] += consensus.astype(int)
            
        # Final Hotspots: At least one variable shows consensus hotspot
        gdf['is_final_hotspot'] = gdf['hotspot_votes'] > 0
        return gdf

    def extract_sample_points(self, image: ee.Image, aoi: ee.Geometry, n_points: int = 1500) -> List[Dict]:
        """Extract multi-band sample points from GEE and convert to local data."""
        samples = image.sampleRegions(
            collection=ee.FeatureCollection.randomPoints(aoi, n_points, seed=42),
            scale=1000,
            geometries=True
        ).getInfo()
        
        results = []
        for feat in samples['features']:
            props = feat['properties']
            coords = feat['geometry']['coordinates']
            props.update({'longitude': coords[0], 'latitude': coords[1]})
            results.append(props)
        return results

    def get_vulnerability_layers(self, lst: ee.Image, ndvi: ee.Image, lulc: ee.Image, ntl: ee.Image, aoi: ee.Geometry) -> Dict[str, str]:
        """Generate visualization tile URLs or templates for the map."""
        # Standard UHI Visualizations
        lst_viz = {'min': 20, 'max': 45, 'palette': ['blue', 'yellow', 'red']}
        ndvi_viz = {'min': 0, 'max': 0.8, 'palette': ['brown', 'yellow', 'green']}
        ntl_viz = {'min': 0, 'max': 60, 'palette': ['black', 'purple', 'white']}
        
        # LULC is discrete - Urban class 13 in MODIS MCD12Q1
        lulc_urban = lulc.eq(13).mask(lulc.eq(13))
        
        return {
            'LST': lst.getMapId(lst_viz)['tile_fetcher'].url_format,
            'NDVI': ndvi.getMapId(ndvi_viz)['tile_fetcher'].url_format,
            'NTL': ntl.getMapId(ntl_viz)['tile_fetcher'].url_format,
            'LULC': lulc_urban.getMapId({'palette': ['#FF0000']})['tile_fetcher'].url_format
        }
