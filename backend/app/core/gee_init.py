"""
Google Earth Engine initialization and authentication module.
"""
import ee
import os
from app.core.config import settings


def initialize_gee():
    """
    Initialize Google Earth Engine with service account authentication.
    
    This function authenticates with Google Earth Engine using the service
    account credentials specified in the environment variables.
    """
    try:
        # Check if we have a private key file
        if settings.GEE_PRIVATE_KEY_PATH and os.path.exists(settings.GEE_PRIVATE_KEY_PATH):
            # Use service account with private key file
            credentials = ee.ServiceAccountCredentials(
                settings.GEE_SERVICE_ACCOUNT,
                settings.GEE_PRIVATE_KEY_PATH
            )
            ee.Initialize(credentials, project=settings.GEE_PROJECT_ID)
            print(f"✓ Google Earth Engine initialized with service account: {settings.GEE_SERVICE_ACCOUNT}")
        else:
            # Try to authenticate interactively (for development)
            try:
                ee.Initialize(project=settings.GEE_PROJECT_ID)
                print(f"✓ Google Earth Engine initialized with project: {settings.GEE_PROJECT_ID}")
            except Exception:
                # If initialization fails, try authentication
                ee.Authenticate()
                ee.Initialize(project=settings.GEE_PROJECT_ID)
                print(f"✓ Google Earth Engine authenticated and initialized")
                
    except Exception as e:
        print(f"✗ Failed to initialize Google Earth Engine: {str(e)}")
        raise


# Initialize on module import
try:
    initialize_gee()
except Exception as e:
    print(f"Warning: GEE initialization failed: {e}")
