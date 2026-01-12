# UHI Explorer - Urban Heat Island Analysis Platform

## Project Overview
A comprehensive web application for analyzing Urban Heat Islands using satellite data and Google Earth Engine. This platform allows users to explore heat patterns, vegetation coverage, and urban development trends for any city worldwide.

## Technology Stack

### Frontend
- **Framework**: Next.js 14 (App Router)
- **UI Library**: React 18
- **Styling**: Tailwind CSS + Custom CSS with glassmorphism and modern design
- **Maps**: Leaflet / MapBox GL JS for interactive maps
- **Charts**: Recharts / Chart.js for data visualization
- **State Management**: React Context API + SWR for data fetching
- **Authentication**: NextAuth.js

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL with PostGIS extension
- **Cache**: Redis
- **ORM**: SQLAlchemy
- **Authentication**: JWT tokens
- **Google Earth Engine**: Python API for satellite data processing

## Application Structure

```
uhi/
├── frontend/                 # Next.js application
│   ├── app/                 # App router pages
│   │   ├── (auth)/         # Authentication pages
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── (dashboard)/    # Protected dashboard pages
│   │   │   ├── dashboard/
│   │   │   ├── analysis/
│   │   │   ├── explore/
│   │   │   └── reports/
│   │   ├── api/            # API routes (Next.js API)
│   │   └── layout.tsx
│   ├── components/         # Reusable components
│   │   ├── charts/
│   │   ├── maps/
│   │   ├── forms/
│   │   └── ui/
│   ├── lib/               # Utilities and helpers
│   ├── styles/            # Global styles
│   └── public/            # Static assets
│
├── backend/              # FastAPI application
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   │   ├── auth/
│   │   │   ├── analysis/
│   │   │   └── cities/
│   │   ├── core/        # Core configuration
│   │   ├── db/          # Database models
│   │   ├── gee/         # Google Earth Engine integration
│   │   │   ├── lst.py   # Land Surface Temperature
│   │   │   ├── ndvi.py  # Vegetation Index
│   │   │   ├── lulc.py  # Land Use/Land Cover
│   │   │   └── ntl.py   # Nighttime Lights
│   │   ├── schemas/     # Pydantic models
│   │   ├── services/    # Business logic
│   │   └── utils/       # Helper functions
│   ├── tests/
│   └── main.py
│
└── data/                # Data storage (gitignored)
    ├── cache/
    └── outputs/
```

## Key Features

### 1. User Authentication
- Email/password registration and login
- OAuth integration (Google)
- JWT-based session management
- User profile management

### 2. City Selection & Analysis
- **Search**: Search for any city worldwide
- **Geocoding**: Automatic coordinate lookup
- **Year Range**: Select analysis years (2005-2024)
- **Multi-variable Analysis**:
  - Land Surface Temperature (LST)
  - Normalized Difference Vegetation Index (NDVI)
  - Land Use/Land Cover (LULC)
  - Nighttime Lights (NTL)

### 3. Interactive Dashboard
- **Overview Cards**: Key metrics at a glance
- **Temperature Maps**: Interactive heat maps with time slider
- **Vegetation Analysis**: NDVI trends and spatial distribution
- **Urban Growth**: Land cover change visualization
- **Hotspot Detection**: Statistical clustering analysis

### 4. Analysis Results
- **Spatial Clustering**: Getis-Ord Gi* statistics
- **Temporal Trends**: Multi-year comparison
- **Convergence Zones**: Multi-variable hotspot identification
- **Priority Zones**: Ranked intervention locations

### 5. Recommendations Engine
- **Mitigation Strategies**: Data-driven recommendations
- **Green Infrastructure**: Optimal placement suggestions
- **Impact Assessment**: Predicted cooling effects

### 6. Export & Reporting
- **PDF Reports**: Comprehensive analysis reports
- **Data Export**: CSV/JSON downloads
- **Map Export**: High-resolution map images
- **Share Analysis**: Shareable links

## Database Schema

### Users
- id, email, password_hash, name, created_at, last_login

### Analyses
- id, user_id, city_name, coordinates, start_year, end_year, status, created_at

### Results
- id, analysis_id, variable_type, year, data_json, created_at

### Hotspots
- id, analysis_id, coordinates, priority_score, persistence_score, created_at

## Google Earth Engine Integration

### Authentication
- Service account: maan@uni.minerva.edu
- Project ID: MOD11A2

### Data Collections
1. **MODIS/061/MOD11A2** - LST (1km resolution, 8-day composite)
2. **MODIS/061/MOD13Q1** - NDVI (250m resolution, 16-day composite)
3. **MODIS/061/MCD12Q1** - Land Cover (500m resolution, annual)
4. **NASA/VIIRS/002/VNP46A2** - Nighttime Lights (500m resolution, monthly)

### Processing Pipeline
1. Load satellite data for selected region and time period
2. Apply quality filters and cloud masking
3. Calculate temporal composites (mean/median)
4. Extract statistics (mean, min, max, percentiles)
5. Perform spatial analysis (clustering, convergence)
6. Generate visualizations and export results

## API Endpoints

### Authentication
- POST /api/auth/register
- POST /api/auth/login
- POST /api/auth/logout
- GET /api/auth/me

### Analysis
- POST /api/analysis/create
- GET /api/analysis/{id}
- GET /api/analysis/list
- DELETE /api/analysis/{id}
- GET /api/analysis/{id}/status

### Data Processing
- POST /api/gee/lst - Calculate LST data
- POST /api/gee/ndvi - Calculate NDVI data
- POST /api/gee/lulc - Calculate land cover data
- POST /api/gee/ntl - Calculate nighttime lights data
- POST /api/gee/hotspots - Identify UHI hotspots
- POST /api/gee/convergence - Multi-variable convergence analysis

### Cities
- GET /api/cities/search?q={query}
- GET /api/cities/geocode
- GET /api/cities/suggest

## Development Phases

### Phase 1: Foundation (Week 1)
- Set up project structure
- Configure database and authentication
- Implement basic UI framework
- Google Earth Engine integration

### Phase 2: Core Features (Week 2)
- City search and selection
- LST and NDVI analysis
- Basic visualization components
- User dashboard

### Phase 3: Advanced Analysis (Week 3)
- Nighttime lights and land cover
- Spatial statistics implementation
- Hotspot detection
- Multi-variable convergence

### Phase 4: Polish & Deploy (Week 4)
- Recommendations engine
- Report generation
- Performance optimization
- Testing and deployment

## Design Principles

### Visual Excellence
- **Color Palette**: Vibrant gradients (blues for cool, reds/oranges for heat)
- **Typography**: Inter font family
- **Effects**: Glassmorphism, subtle shadows, smooth animations
- **Dark Mode**: Full dark mode support with automatic detection

### User Experience
- **Intuitive Navigation**: Clear hierarchy and flow
- **Responsive Design**: Mobile-first approach
- **Loading States**: Skeleton screens and progress indicators
- **Error Handling**: Friendly error messages with recovery options

### Performance
- **Lazy Loading**: Components and images loaded on demand
- **Caching**: Redis cache for frequent queries
- **Optimization**: Server-side rendering for initial load
- **Progressive Enhancement**: Core functionality works without JS

## Environment Variables

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_MAPBOX_TOKEN=your_token
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your_secret
```

### Backend (.env)
```
DATABASE_URL=postgresql://user:pass@localhost:5432/uhi_db
REDIS_URL=redis://localhost:6379
GEE_SERVICE_ACCOUNT=maan@uni.minerva.edu
GEE_PROJECT_ID=MOD11A2
JWT_SECRET=your_secret
CORS_ORIGINS=http://localhost:3000
```

## Deployment

### Frontend: Vercel
- Automatic deployments from main branch
- Environment variables configured
- Custom domain setup

### Backend: Railway / Google Cloud Run
- Docker container deployment
- Auto-scaling configuration
- PostgreSQL and Redis add-ons

### Database: PostgreSQL on Railway
- Automated backups
- Connection pooling
- PostGIS extension enabled
