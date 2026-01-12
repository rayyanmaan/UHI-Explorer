"""
Nighttime Lights (NTL) analysis using VIIRS data.
Based on NASA/VIIRS/002/VNP46A2 daily data.
"""
import ee
from typing import Optional
from app.core.config import settings


class NTLAnalyzer:
    """Analyzer for Nighttime Lights data from VIIRS."""
    
    def __init__(self):
        """Initialize NTL analyzer with VIIRS collection."""
        self.collection_name = settings.NTL_COLLECTION
        self.scale = 500  # 500m resolution for VNP46A2
        
    def load_ntl_data(
        self,
        aoi: ee.Geometry,
        year: int
    ) -> Optional[ee.Image]:
        """
        Load and process VIIRS DNB BRDF-Corrected Nighttime Lights.
        
        Args:
            aoi: Area of interest geometry
            year: Target year
            
        Returns:
            Annual mean NTL image, or None if no data available
        """
        try:
            dataset = ee.ImageCollection(self.collection_name) \
                .filterDate(f"{year}-01-01", f"{year}-12-31") \
                .select("DNB_BRDF_Corrected_NTL")
            
            if dataset.size().getInfo() == 0:
                return None
            
            # Calculate annual mean nighttime radiance
            return dataset.mean().clip(aoi)
            
        except Exception as e:
            print(f"Error loading NTL data for {year}: {str(e)}")
            return None
