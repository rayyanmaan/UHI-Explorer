"""
Cities API routes for geocoding and city search.
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List
import requests

from app.schemas.analysis import CityLocation

router = APIRouter()


@router.get("/search", response_model=List[CityLocation])
async def search_cities(
    q: str = Query(..., min_length=2, description="City name search query"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of results")
):
    """
    Search for cities by name using Nominatim geocoding service.
    
    Returns a list of matching cities with their coordinates.
    """
    try:
        # Use Nominatim (OpenStreetMap) for geocoding
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            "q": q,
            "format": "json",
            "limit": limit,
            "featuretype": "city"
        }
        headers = {
            "User-Agent": "UHI-Explorer/1.0"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        results = response.json()
        
        cities = []
        for result in results:
            # Parse the display name to extract city and country
            display_parts = result.get("display_name", "").split(", ")
            city_name = display_parts[0] if display_parts else result.get("name", "Unknown")
            country = display_parts[-1] if len(display_parts) > 1 else "Unknown"
            
            cities.append(CityLocation(
                city_name=city_name,
                country=country,
                latitude=float(result["lat"]),
                longitude=float(result["lon"]),
                display_name=result.get("display_name", city_name)
            ))
        
        return cities
        
    except requests.RequestException as e:
        raise HTTPException(
            status_code=503,
            detail=f"Geocoding service unavailable: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching for cities: {str(e)}"
        )


@router.get("/geocode", response_model=CityLocation)
async def geocode_city(
    city_name: str = Query(..., min_length=2, description="City name to geocode")
):
    """
    Geocode a specific city name to get its coordinates.
    
    Returns the best matching city location.
    """
    cities = await search_cities(q=city_name, limit=1)
    
    if not cities:
        raise HTTPException(
            status_code=404,
            detail=f"City '{city_name}' not found"
        )
    
    return cities[0]


@router.get("/suggest")
async def suggest_cities(
    q: str = Query(..., min_length=1, description="Partial city name"),
    limit: int = Query(5, ge=1, le=20)
):
    """
    Get city suggestions for autocomplete.
    
    Returns a simplified list of city names for autocomplete functionality.
    """
    try:
        cities = await search_cities(q=q, limit=limit)
        
        suggestions = [
            {
                "label": city.display_name,
                "value": city.city_name,
                "latitude": city.latitude,
                "longitude": city.longitude
            }
            for city in cities
        ]
        
        return {"suggestions": suggestions}
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error getting suggestions: {str(e)}"
        )


# Popular cities for quick access
POPULAR_CITIES = [
    {
        "city_name": "Tokyo",
        "country": "Japan",
        "latitude": 35.6762,
        "longitude": 139.6503,
        "display_name": "Tokyo, Japan"
    },
    {
        "city_name": "New York",
        "country": "United States",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "display_name": "New York, United States"
    },
    {
        "city_name": "London",
        "country": "United Kingdom",
        "latitude": 51.5074,
        "longitude": -0.1278,
        "display_name": "London, United Kingdom"
    },
    {
        "city_name": "Paris",
        "country": "France",
        "latitude": 48.8566,
        "longitude": 2.3522,
        "display_name": "Paris, France"
    },
    {
        "city_name": "Mumbai",
        "country": "India",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "display_name": "Mumbai, India"
    },
    {
        "city_name": "Beijing",
        "country": "China",
        "latitude": 39.9042,
        "longitude": 116.4074,
        "display_name": "Beijing, China"
    },
    {
        "city_name": "São Paulo",
        "country": "Brazil",
        "latitude": -23.5505,
        "longitude": -46.6333,
        "display_name": "São Paulo, Brazil"
    },
    {
        "city_name": "Dubai",
        "country": "United Arab Emirates",
        "latitude": 25.2048,
        "longitude": 55.2708,
        "display_name": "Dubai, United Arab Emirates"
    }
]


@router.get("/popular", response_model=List[CityLocation])
async def get_popular_cities():
    """
    Get a list of popular cities for quick selection.
    
    Returns pre-defined list of major world cities.
    """
    return [CityLocation(**city) for city in POPULAR_CITIES]
