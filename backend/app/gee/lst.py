"""
Land Surface Temperature (LST) analysis using MODIS data.
Based on MODIS/061/MOD11A2 8-day composite LST data.
"""
import ee
import numpy as np
from typing import Dict, List, Optional, Tuple
from app.core.config import settings


class LSTAnalyzer:
    """Analyzer for Land Surface Temperature data from MODIS."""
    
    def __init__(self):
        """Initialize LST analyzer with MODIS collection."""
        self.collection_name = settings.LST_COLLECTION
        self.scale = 1000  # 1km resolution for MOD11A2
        
    def load_lst_data(
        self,
        aoi: ee.Geometry,
        year: int,
        start_month_day: str = "06-01",
        end_month_day: str = "08-31"
    ) -> Optional[ee.Image]:
        """
        Load and process MODIS Terra Land Surface Temperature data.
        
        Args:
            aoi: Area of interest geometry
            year: Target year for data collection
            start_month_day: Start date in MM-DD format
            end_month_day: End date in MM-DD format
            
        Returns:
            Processed LST image in Celsius, or None if no data available
        """
        start_date = f"{year}-{start_month_day}"
        end_date = f"{year}-{end_month_day}"
        
        try:
            # Access MODIS Terra LST Collection 6.1
            dataset = ee.ImageCollection(self.collection_name) \
                .filterDate(start_date, end_date) \
                .filterBounds(aoi) \
                .select("LST_Day_1km")
            
            # Check data availability
            count = dataset.size().getInfo()
            if count == 0:
                return None
            
            # Calculate temporal mean and apply scaling/offset conversion
            # Formula: (DN × 0.02) - 273.15 = Temperature_Celsius
            lst_mean = dataset.mean().clip(aoi).multiply(0.02).subtract(273.15)
            
            return lst_mean
            
        except Exception as e:
            print(f"Error loading LST data for {year}: {str(e)}")
            return None
    
    def extract_statistics(
        self,
        image: ee.Image,
        aoi: ee.Geometry,
        scale: Optional[int] = None,
        num_pixels: int = 10000
    ) -> Dict:
        """
        Extract comprehensive temperature statistics from LST image.
        
        Args:
            image: Input LST image
            aoi: Area of interest
            scale: Pixel scale in meters (default: self.scale)
            num_pixels: Number of pixels to sample
            
        Returns:
            Dictionary containing statistical measures
        """
        if scale is None:
            scale = self.scale
            
        try:
            # Compute regional statistics
            stats = image.reduceRegion(
                reducer=ee.Reducer.mean().combine(
                    ee.Reducer.min(), '', True).combine(
                    ee.Reducer.max(), '', True).combine(
                    ee.Reducer.stdDev(), '', True).combine(
                    ee.Reducer.percentile([25, 50, 75, 90, 95]), '', True),
                geometry=aoi,
                scale=scale,
                maxPixels=1e9
            ).getInfo()
            
            # Extract pixel samples for distribution analysis
            sample = image.sample(
                region=aoi,
                scale=scale,
                numPixels=num_pixels,
                geometries=False
            )
            
            # Convert to numpy array and filter valid values
            sample_values = sample.aggregate_array('LST_Day_1km').getInfo()
            sample_values = np.array([v for v in sample_values if v is not None])
            
            return {
                'mean': stats.get('LST_Day_1km_mean'),
                'min': stats.get('LST_Day_1km_min'),
                'max': stats.get('LST_Day_1km_max'),
                'std': stats.get('LST_Day_1km_stdDev'),
                'p25': stats.get('LST_Day_1km_p25'),
                'p50': stats.get('LST_Day_1km_p50'),
                'p75': stats.get('LST_Day_1km_p75'),
                'p90': stats.get('LST_Day_1km_p90'),
                'p95': stats.get('LST_Day_1km_p95'),
                'sample_values': sample_values.tolist() if len(sample_values) > 0 else []
            }
            
        except Exception as e:
            print(f"Error extracting LST statistics: {str(e)}")
            return {}
    
    def calculate_threshold(
        self,
        image: ee.Image,
        aoi: ee.Geometry,
        percentile: int = 80
    ) -> float:
        """
        Calculate dynamic threshold based on percentile.
        
        Args:
            image: Input LST image
            aoi: Area of interest
            percentile: Percentile value (0-100)
            
        Returns:
            Threshold value in Celsius
        """
        try:
            threshold_dict = image.reduceRegion(
                reducer=ee.Reducer.percentile([percentile]),
                geometry=aoi,
                scale=self.scale,
                maxPixels=1e9
            ).getInfo()
            
            return threshold_dict.get(f'LST_Day_1km_p{percentile}', 0)
            
        except Exception as e:
            print(f"Error calculating threshold: {str(e)}")
            return 0
    
    def get_visualization_url(
        self,
        image: ee.Image,
        aoi: ee.Geometry,
        min_temp: float = 15,
        max_temp: float = 40,
        dimensions: int = 512
    ) -> str:
        """
        Generate URL for LST visualization.
        
        Args:
            image: LST image
            aoi: Area of interest
            min_temp: Minimum temperature for color scale
            max_temp: Maximum temperature for color scale
            dimensions: Image dimensions in pixels
            
        Returns:
            URL string for map thumbnail
        """
        vis_params = {
            'min': min_temp,
            'max': max_temp,
            'palette': [
                '040274', '0502a3', '0502ce', '0602ff', '235cb1', '307ef3',
                '30c8e2', '32d3ef', '3be285', '86e26f', 'b5e22e', 'fff705',
                'ffd611', 'ff8b13', 'ff500d', 'ff0000', 'c21301', '911003'
            ]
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
            print(f"Error generating visualization URL: {str(e)}")
            return ""
    
    def analyze_multi_year(
        self,
        aoi: ee.Geometry,
        years: List[int],
        start_month_day: str = "06-01",
        end_month_day: str = "08-31"
    ) -> Dict[int, Dict]:
        """
        Perform multi-year LST analysis.
        
        Args:
            aoi: Area of interest
            years: List of years to analyze
            start_month_day: Start date in MM-DD format
            end_month_day: End date in MM-DD format
            
        Returns:
            Dictionary mapping years to their statistics
        """
        results = {}
        
        for year in years:
            lst_image = self.load_lst_data(aoi, year, start_month_day, end_month_day)
            
            if lst_image is not None:
                stats = self.extract_statistics(lst_image, aoi)
                threshold = self.calculate_threshold(
                    lst_image,
                    aoi,
                    settings.LST_THRESHOLD_PERCENTILE
                )
                
                results[year] = {
                    'statistics': stats,
                    'threshold': threshold,
                    'image': lst_image
                }
        
        return results
