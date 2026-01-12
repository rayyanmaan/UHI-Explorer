"""
Pydantic schemas for API requests and responses.
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class AnalysisStatus(str, Enum):
    """Analysis status enumeration."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class VariableType(str, Enum):
    """Analysis variable types."""
    LST = "lst"
    NDVI = "ndvi"
    LULC = "lulc"
    NTL = "ntl"
    COMPOSITE = "composite"


# City Schemas
class CitySearch(BaseModel):
    """City search request."""
    query: str = Field(..., min_length=2, max_length=100)
    limit: int = Field(default=10, ge=1, le=50)


class CityLocation(BaseModel):
    """City location information."""
    city_name: str
    country: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    display_name: str


class BoundingBox(BaseModel):
    """Geographic bounding box."""
    min_lon: float = Field(..., ge=-180, le=180)
    min_lat: float = Field(..., ge=-90, le=90)
    max_lon: float = Field(..., ge=-180, le=180)
    max_lat: float = Field(..., ge=-90, le=90)
    
    @validator('max_lon')
    def validate_lon_range(cls, v, values):
        if 'min_lon' in values and v <= values['min_lon']:
            raise ValueError('max_lon must be greater than min_lon')
        return v
    
    @validator('max_lat')
    def validate_lat_range(cls, v, values):
        if 'min_lat' in values and v <= values['min_lat']:
            raise ValueError('max_lat must be greater than min_lat')
        return v


# Analysis Request Schemas
class AnalysisCreate(BaseModel):
    """Create new UHI analysis request."""
    city_name: str = Field(..., min_length=2, max_length=100)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    start_year: int = Field(..., ge=2000, le=2024)
    end_year: int = Field(..., ge=2000, le=2024)
    bounding_box: Optional[BoundingBox] = None
    
    # Analysis options
    include_lst: bool = True
    include_ndvi: bool = True
    include_lulc: bool = True
    include_ntl: bool = True
    include_hotspots: bool = True
    
    @validator('end_year')
    def validate_year_range(cls, v, values):
        if 'start_year' in values and v < values['start_year']:
            raise ValueError('end_year must be >= start_year')
        if 'start_year' in values and (v - values['start_year']) > 20:
            raise ValueError('Analysis period cannot exceed 20 years')
        return v


class AnalysisUpdate(BaseModel):
    """Update analysis status."""
    status: AnalysisStatus
    progress: Optional[int] = Field(None, ge=0, le=100)
    error_message: Optional[str] = None


# Statistics Schemas
class TemperatureStats(BaseModel):
    """LST statistics."""
    mean: float
    min: float
    max: float
    std: float
    p25: Optional[float] = None
    p50: Optional[float] = None
    p75: Optional[float] = None
    p90: Optional[float] = None
    p95: Optional[float] = None


class VegetationStats(BaseModel):
    """NDVI statistics."""
    mean: float
    min: float
    max: float
    std: float
    p10: Optional[float] = None
    p20: Optional[float] = None
    p25: Optional[float] = None
    p50: Optional[float] = None
    p75: Optional[float] = None
    p90: Optional[float] = None


class VariableResult(BaseModel):
    """Result for a single variable."""
    variable_type: VariableType
    year: int
    statistics: Dict[str, Any]
    threshold: Optional[float] = None
    visualization_url: Optional[str] = None


# Hotspot Schemas
class HotspotLocation(BaseModel):
    """Individual hotspot location."""
    longitude: float
    latitude: float
    composite_score: float
    lst_value: Optional[float] = None
    ndvi_value: Optional[float] = None
    ntl_value: Optional[float] = None
    confidence_level: Optional[float] = None


class PriorityZone(BaseModel):
    """Priority intervention zone."""
    rank: int
    location: HotspotLocation
    priority_score: float
    persistence_score: float
    years_present: List[int]
    recommended_actions: List[str]


class HotspotAnalysisResult(BaseModel):
    """Hotspot analysis results."""
    year: int
    convergence_zones_count: int
    hotspots: List[HotspotLocation]
    priority_zones: List[PriorityZone]
    temporal_persistence: Optional[Dict[str, Any]] = None


# Analysis Response Schemas
class AnalysisResponse(BaseModel):
    """Complete analysis response."""
    analysis_id: str
    city_name: str
    coordinates: Dict[str, float]
    years: List[int]
    status: AnalysisStatus
    created_at: datetime
    updated_at: datetime
    
    # Results
    temperature_results: Optional[Dict[int, VariableResult]] = None
    vegetation_results: Optional[Dict[int, VariableResult]] = None
    land_cover_results: Optional[Dict[int, VariableResult]] = None
    nighttime_lights_results: Optional[Dict[int, VariableResult]] = None
    hotspot_results: Optional[Dict[int, HotspotAnalysisResult]] = None
    
    # Summary statistics
    summary: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True


class AnalysisListResponse(BaseModel):
    """List of analyses response."""
    total: int
    analyses: List[AnalysisResponse]


# Recommendation Schemas
class MitigationStrategy(str, Enum):
    """Mitigation strategy types."""
    GREEN_ROOF = "green_roof"
    URBAN_FOREST = "urban_forest"
    COOL_PAVEMENT = "cool_pavement"
    WATER_FEATURE = "water_feature"
    VEGETATION_CORRIDOR = "vegetation_corridor"


class MitigationRecommendation(BaseModel):
    """Mitigation recommendation."""
    strategy: MitigationStrategy
    priority: int = Field(..., ge=1, le=3)
    location: HotspotLocation
    estimated_impact: str
    implementation_cost: str
    description: str


class RecommendationResponse(BaseModel):
    """Recommendations response."""
    analysis_id: str
    city_name: str
    recommendations: List[MitigationRecommendation]
    generated_at: datetime


# Error Response Schema
class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
