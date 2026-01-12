"""
Analysis API routes for UHI Explorer.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Any
import ee
import uuid
from datetime import datetime
import pandas as pd

from app.schemas.analysis import (
    AnalysisCreate,
    AnalysisResponse,
    AnalysisListResponse,
    AnalysisStatus,
    VariableResult,
    VariableType,
    HotspotAnalysisResult,
    HotspotLocation,
    PriorityZone
)
from app.gee.lst import LSTAnalyzer
from app.gee.ndvi import NDVIAnalyzer
from app.gee.lulc import LULCAnalyzer
from app.gee.ntl import NTLAnalyzer
from app.gee.hotspot import HotspotAnalyzer

router = APIRouter()

# In-memory storage (replace with database in production)
analyses_db = {}


def create_aoi_from_coords(lat: float, lon: float, buffer_km: float = 30) -> ee.Geometry:
    """Create area of interest from coordinates."""
    buffer_deg = buffer_km / 111.0
    return ee.Geometry.Rectangle([
        lon - buffer_deg, lat - buffer_deg,
        lon + buffer_deg, lat + buffer_deg
    ])


async def process_analysis(analysis_id: str, request: AnalysisCreate):
    """Background task to process UHI analysis with advanced spatial statistics."""
    try:
        analyses_db[analysis_id]["status"] = AnalysisStatus.PROCESSING
        analyses_db[analysis_id]["updated_at"] = datetime.utcnow()
        
        aoi = create_aoi_from_coords(request.latitude, request.longitude)
        
        # Initialize analyzers
        lst_analyzer = LSTAnalyzer()
        ndvi_analyzer = NDVIAnalyzer()
        lulc_analyzer = LULCAnalyzer()
        ntl_analyzer = NTLAnalyzer()
        hotspot_analyzer = HotspotAnalyzer()
        
        years = list(range(request.start_year, request.end_year + 1))
        
        results_by_year = {}
        temperature_results = {}
        vegetation_results = {}
        land_cover_results = {}
        ntl_results = {}
        hotspot_results = {}

        for year in years:
            print(f"📡 Processing analysis for {request.city_name} - Year {year}")
            # 1. Load all datasets
            lst_img = lst_analyzer.load_lst_data(aoi, year)
            ndvi_img = ndvi_analyzer.load_ndvi_data(aoi, year)
            lulc_img = lulc_analyzer.load_lulc_data(aoi, year)
            ntl_img = ntl_analyzer.load_ntl_data(aoi, year)
            
            if not all([lst_img, ndvi_img, lulc_img, ntl_img]):
                print(f"⚠️ Missing data for year {year}, skipping...")
                continue

            # 2. Extract statistics and visualization URLs
            print(f"📊 Extraction statistics for {year}")
            lst_stats = lst_analyzer.extract_statistics(lst_img, aoi)
            ndvi_stats = ndvi_analyzer.extract_statistics(ndvi_img, aoi)
            
            # Get real map tile formats from GEE
            viz_layers = hotspot_analyzer.get_vulnerability_layers(lst_img, ndvi_img, lulc_img, ntl_img, aoi)
            
            temperature_results[year] = VariableResult(
                variable_type=VariableType.LST,
                year=year,
                statistics=lst_stats,
                visualization_url=viz_layers['LST']
            )
            
            vegetation_results[year] = VariableResult(
                variable_type=VariableType.NDVI,
                year=year,
                statistics=ndvi_stats,
                visualization_url=viz_layers['NDVI']
            )

            ntl_results[year] = VariableResult(
                variable_type=VariableType.NTL,
                year=year,
                statistics={}, # Could be populated with NTL stats if needed
                visualization_url=viz_layers['NTL']
            )

            land_cover_results[year] = VariableResult(
                variable_type=VariableType.LULC,
                year=year,
                statistics={}, # Could be populated with LULC stats if needed
                visualization_url=viz_layers['LULC']
            )
            
            # 3. Perform advanced spatial statistical analysis (Getis-Ord Gi* & Moran's I)
            # Reduce sample size to 200 for stability and speed
            print(f"🛰️ Performing spatial consensus analysis...")
            stacked = ee.Image([
                lst_img.rename('LST'),
                ndvi_img.rename('NDVI'),
                ntl_img.rename('NTL'),
                lulc_img.rename('LULC')
            ])
            
            # Faster sampling
            sample_data = hotspot_analyzer.extract_sample_points(stacked, aoi, n_points=200)
            if sample_data:
                df = pd.DataFrame(sample_data)
                # Ensure LULC is available for consensus
                if 'LULC' in df.columns:
                    consensus_gdf = hotspot_analyzer.perform_consensus_analysis(df)
                    
                    # Extract hotspots for response
                    hotspot_list = []
                    hotspots_only = consensus_gdf[consensus_gdf['is_final_hotspot']]
                    
                    for _, row in hotspots_only.head(50).iterrows():
                        hotspot_list.append(HotspotLocation(
                            longitude=row['longitude'],
                            latitude=row['latitude'],
                            composite_score=float(row.get('hotspot_votes', 0)),
                            lst_value=float(row.get('LST', 0)),
                            ndvi_value=float(row.get('NDVI', 0)),
                            ntl_value=float(row.get('NTL', 0))
                        ))
                    
                    hotspot_results[year] = HotspotAnalysisResult(
                        year=year,
                        convergence_zones_count=len(hotspots_only),
                        hotspots=hotspot_list,
                        priority_zones=[] # Could be filled using get_priority_zones
                    )

        # Update database
        analyses_db[analysis_id].update({
            "status": AnalysisStatus.COMPLETED,
            "updated_at": datetime.utcnow(),
            "temperature_results": temperature_results,
            "vegetation_results": vegetation_results,
            "land_cover_results": land_cover_results,
            "nighttime_lights_results": ntl_results,
            "hotspot_results": hotspot_results,
            "summary": {
                "total_years_analyzed": len(hotspot_results.keys()),
                "analysis_engine": "Getis-Ord Gi* & Moran's I Consensus"
            }
        })
        
    except Exception as e:
        analyses_db[analysis_id].update({
            "status": AnalysisStatus.FAILED,
            "updated_at": datetime.utcnow(),
            "error_message": str(e)
        })


@router.post("/create", response_model=AnalysisResponse, status_code=201)
async def create_analysis(request: AnalysisCreate, background_tasks: BackgroundTasks):
    analysis_id = str(uuid.uuid4())
    analysis = {
        "analysis_id": analysis_id,
        "city_name": request.city_name,
        "coordinates": {"latitude": request.latitude, "longitude": request.longitude},
        "years": list(range(request.start_year, request.end_year + 1)),
        "status": AnalysisStatus.PENDING,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    analyses_db[analysis_id] = analysis
    background_tasks.add_task(process_analysis, analysis_id, request)
    return AnalysisResponse(**analysis)


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: str):
    if analysis_id not in analyses_db:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return AnalysisResponse(**analyses_db[analysis_id])


@router.get("/", response_model=AnalysisListResponse)
async def list_analyses(skip: int = 0, limit: int = 10, city_name: str = None):
    analyses = list(analyses_db.values())
    if city_name:
        analyses = [a for a in analyses if city_name.lower() in a["city_name"].lower()]
    analyses.sort(key=lambda x: x["created_at"], reverse=True)
    return AnalysisListResponse(total=len(analyses), analyses=[AnalysisResponse(**a) for a in analyses[skip:skip + limit]])


@router.get("/{analysis_id}/status")
async def get_analysis_status(analysis_id: str):
    if analysis_id not in analyses_db:
        raise HTTPException(status_code=404, detail="Analysis not found")
    analysis = analyses_db[analysis_id]
    return {"analysis_id": analysis_id, "status": analysis["status"], "updated_at": analysis["updated_at"], "city_name": analysis["city_name"]}
