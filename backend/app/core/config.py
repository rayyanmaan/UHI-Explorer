import os
from typing import List, Union
from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, validator


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "UHI Explorer API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Urban Heat Island Analysis Platform API"
    
    # CORS Configuration
    BACKEND_CORS_ORIGINS: Union[str, List[str]] = "http://localhost:3000,http://localhost:8000"
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, list):
            return v
        return ["http://localhost:3000", "http://localhost:8000"]
    
    # Database Configuration
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/uhi_explorer"
    )
    
    # Redis Configuration
    REDIS_URL: str = os.getenv(
        "REDIS_URL",
        "redis://localhost:6379"
    )
    
    # Security
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY",
        "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Google Earth Engine Configuration
    GEE_SERVICE_ACCOUNT: str = os.getenv(
        "GEE_SERVICE_ACCOUNT",
        "maan@uni.minerva.edu"
    )
    GEE_PROJECT_ID: str = os.getenv(
        "GEE_PROJECT_ID",
        "MOD11A2"
    )
    GEE_PRIVATE_KEY_PATH: str = os.getenv(
        "GEE_PRIVATE_KEY_PATH",
        ""
    )
    
    # Analysis Configuration
    DEFAULT_SPATIAL_RESOLUTION: int = 1000  # meters
    MAX_ANALYSIS_AREA_KM2: float = 50000.0  # Maximum area to analyze
    CACHE_EXPIRATION_HOURS: int = 24
    
    # Data Sources
    LST_COLLECTION: str = "MODIS/061/MOD11A2"
    NDVI_COLLECTION: str = "MODIS/061/MOD13Q1"
    LULC_COLLECTION: str = "MODIS/061/MCD12Q1"
    NTL_COLLECTION: str = "NASA/VIIRS/002/VNP46A2"
    
    # Analysis Parameters
    LST_THRESHOLD_PERCENTILE: int = 80
    NDVI_THRESHOLD_PERCENTILE: int = 20
    NTL_THRESHOLD_PERCENTILE: int = 80
    URBAN_LULC_CLASS: int = 13
    
    # Spatial Statistics
    SAMPLE_POINTS_DEFAULT: int = 1500
    CONFIDENCE_LEVELS: List[float] = [0.90, 0.95, 0.99]
    KNN_NEIGHBORS: int = 8
    
    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()
