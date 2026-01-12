"""
Land Use/Land Cover (LULC) analysis using MODIS data.
Based on MODIS/061/MCD12Q1 annual land cover data.
"""
import ee
from typing import Optional
from app.core.config import settings


class LULCAnalyzer:
    """Analyzer for Land Use/Land Cover data from MODIS."""
    
    def __init__(self):
        """Initialize LULC analyzer with MODIS collection."""
        self.collection_name = settings.LULC_COLLECTION
        self.scale = 500  # 500m resolution for MCD12Q1
        
    def load_lulc_data(
        self,
        aoi: ee.Geometry,
        year: int
    ) -> Optional[ee.Image]:
        """
        Load and process MODIS Land Cover Type 1 (IGBP classification).
        
        Args:
            aoi: Area of interest geometry
            year: Target year
            
        Returns:
            Classified LULC image, or None if no data available
        """
        try:
            dataset = ee.ImageCollection(self.collection_name) \
                .filterDate(f"{year}-01-01", f"{year}-12-31") \
                .select("LC_Type1")
            
            if dataset.size().getInfo() == 0:
                # Fallback to nearest year if current year unavailable
                dataset = ee.ImageCollection(self.collection_name) \
                    .filterDate("2001-01-01", "2022-12-31") \
                    .sort('system:time_start', False) \
                    .select("LC_Type1")
            
            # Get the annual classification
            image = dataset.first().clip(aoi)
            
            # Mask out unclassified pixels (class 17)
            mask = image.neq(17)
            return image.updateMask(mask)
            
        except Exception as e:
            print(f"Error loading LULC data for {year}: {str(e)}")
            return None
