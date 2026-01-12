"""
Normalized Difference Vegetation Index (NDVI) analysis using MODIS data.
Based on MODIS/061/MOD13Q1 16-day composite NDVI data.
"""
import ee
import numpy as np
from typing import Dict, List, Optional
from app.core.config import settings


class NDVIAnalyzer:
    """Analyzer for NDVI data from MODIS."""
    
    def __init__(self):
        """Initialize NDVI analyzer with MODIS collection."""
        self.collection_name = settings.NDVI_COLLECTION
        self.scale = 250  # 250m resolution for MOD13Q1
    
    def load_ndvi_data(
        self,
        aoi: ee.Geometry,
        year: int,
        start_month_day: str = "05-01",
        end_month_day: str = "08-31"
    ) -> Optional[ee.Image]:
        """
        Load and process MODIS Terra NDVI data.
        
        Args:
            aoi: Area of interest geometry
            year: Target year
            start_month_day: Start date in MM-DD format
            end_month_day: End date in MM-DD format
            
        Returns:
            Processed NDVI composite image, or None if no data
        """
        start_date = f"{year}-{start_month_day}"
        end_date = f"{year}-{end_month_day}"
        
        try:
            # Access MODIS Terra Vegetation Indices Collection 6.1
            dataset = ee.ImageCollection(self.collection_name) \
                .filterDate(start_date, end_date) \
                .filterBounds(aoi) \
                .select('NDVI')
            
            count = dataset.size().getInfo()
            if count == 0:
                return None
            
            # Apply scaling transformation
            def scale_ndvi(image):
                """Convert MODIS NDVI from integer to float (-0.2 to 1.0)."""
                ndvi_scaled = image.multiply(0.0001)
                return ndvi_scaled.copyProperties(image, ['system:time_start'])
            
            # Create temporal composite (median reduces cloud effects)
            processed = dataset.map(scale_ndvi)
            ndvi_composite = processed.median().clip(aoi)
            
            return ndvi_composite
            
        except Exception as e:
            print(f"Error loading NDVI data for {year}: {str(e)}")
            return None
    
    def extract_statistics(
        self,
        image: ee.Image,
        aoi: ee.Geometry,
        scale: Optional[int] = None
    ) -> Dict:
        """
        Extract comprehensive NDVI statistics.
        
        Args:
            image: Input NDVI image
            aoi: Area of interest
            scale: Pixel scale in meters
            
        Returns:
            Dictionary with NDVI statistics
        """
        if scale is None:
            scale = self.scale
            
        try:
            stats = image.reduceRegion(
                reducer=ee.Reducer.mean().combine(
                    ee.Reducer.min(), '', True).combine(
                    ee.Reducer.max(), '', True).combine(
                    ee.Reducer.stdDev(), '', True).combine(
                    ee.Reducer.percentile([10, 20, 25, 50, 75, 90]), '', True),
                geometry=aoi,
                scale=scale,
                maxPixels=1e8,
                bestEffort=True
            ).getInfo()
            
            return {
                'mean': stats.get('NDVI_mean'),
                'min': stats.get('NDVI_min'),
                'max': stats.get('NDVI_max'),
                'std': stats.get('NDVI_stdDev'),
                'p10': stats.get('NDVI_p10'),
                'p20': stats.get('NDVI_p20'),
                'p25': stats.get('NDVI_p25'),
                'p50': stats.get('NDVI_p50'),
                'p75': stats.get('NDVI_p75'),
                'p90': stats.get('NDVI_p90')
            }
            
        except Exception as e:
            print(f"Error extracting NDVI statistics: {str(e)}")
            return {}
    
    def calculate_threshold(
        self,
        image: ee.Image,
        aoi: ee.Geometry,
        percentile: int = 20
    ) -> float:
        """
        Calculate NDVI threshold (low vegetation indicator).
        
        Args:
            image: NDVI image
            aoi: Area of interest
            percentile: Percentile value (default 20th for low vegetation)
            
        Returns:
            Threshold value
        """
        try:
            threshold_dict = image.reduceRegion(
                reducer=ee.Reducer.percentile([percentile]),
                geometry=aoi,
                scale=self.scale,
                maxPixels=1e8,
                bestEffort=True
            ).getInfo()
            
            return threshold_dict.get(f'NDVI_p{percentile}', 0)
            
        except Exception as e:
            print(f"Error calculating NDVI threshold: {str(e)}")
            return 0
    
    def get_visualization_url(
        self,
        image: ee.Image,
        aoi: ee.Geometry,
        min_ndvi: float = 0,
        max_ndvi: float = 1,
        dimensions: int = 512
    ) -> str:
        """
        Generate visualization URL for NDVI.
        
        Args:
            image: NDVI image
            aoi: Area of interest
            min_ndvi: Minimum NDVI value
            max_ndvi: Maximum NDVI value
            dimensions: Image dimensions
            
        Returns:
            URL for map thumbnail
        """
        vis_params = {
            'min': min_ndvi,
            'max': max_ndvi,
            'palette': ['brown', 'yellow', 'green', 'darkgreen']
        }
        
        try:
            url = image.getThumbURL({
                'region': aoi,
                'dimensions': dimensions,
                'format': 'png',
                **vis_params
            })
            return url
        except Exception as e:
            print(f"Error generating NDVI visualization: {str(e)}")
            return ""
    
    def classify_vegetation(
        self,
        image: ee.Image
    ) -> ee.Image:
        """
        Classify NDVI into vegetation categories.
        
        Categories:
        - 0: Water/Bare (<0.1)
        - 1: Sparse vegetation (0.1-0.3)
        - 2: Moderate vegetation (0.3-0.6)
        - 3: Dense vegetation (>0.6)
        
        Args:
            image: NDVI image
            
        Returns:
            Classified image
        """
        water_bare = image.lt(0.1)
        sparse = image.gte(0.1).And(image.lt(0.3))
        moderate = image.gte(0.3).And(image.lt(0.6))
        dense = image.gte(0.6)
        
        classified = water_bare.multiply(0) \
            .add(sparse.multiply(1)) \
            .add(moderate.multiply(2)) \
            .add(dense.multiply(3))
        
        return classified.rename('vegetation_class')
    
    def analyze_multi_year(
        self,
        aoi: ee.Geometry,
        years: List[int],
        start_month_day: str = "05-01",
        end_month_day: str = "08-31"
    ) -> Dict[int, Dict]:
        """
        Perform multi-year NDVI analysis.
        
        Args:
            aoi: Area of interest
            years: List of years
            start_month_day: Start date
            end_month_day: End date
            
        Returns:
            Dictionary mapping years to statistics
        """
        results = {}
        
        for year in years:
            ndvi_image = self.load_ndvi_data(aoi, year, start_month_day, end_month_day)
            
            if ndvi_image is not None:
                stats = self.extract_statistics(ndvi_image, aoi)
                threshold = self.calculate_threshold(
                    ndvi_image,
                    aoi,
                    settings.NDVI_THRESHOLD_PERCENTILE
                )
                
                results[year] = {
                    'statistics': stats,
                    'threshold': threshold,
                    'image': ndvi_image
                }
        
        return results
