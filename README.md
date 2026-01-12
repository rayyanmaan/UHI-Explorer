# 🌡️ UHI Explorer - Urban Heat Island Analysis Platform

A comprehensive web application for analyzing Urban Heat Islands using satellite data and Google Earth Engine. Built with modern technologies and designed for researchers, urban planners, and climate scientists.

![UHI Explorer](https://img.shields.io/badge/status-active-success.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![TypeScript](https://img.shields.io/badge/typescript-5.0+-blue.svg)
![Next.js](https://img.shields.io/badge/next.js-14.0+-black.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)

## 🎯 Overview

UHI Explorer enables comprehensive Urban Heat Island analysis for any city worldwide using four integrated satellite datasets:

- **Land Surface Temperature** (LST) - MODIS MOD11A2 at 1km resolution
- **Normalized Difference Vegetation Index** (NDVI) - MODIS MOD13Q1 at 250m resolution
- **Land Use/Land Cover** (LULC) - MODIS MCD12Q1 at 500m resolution
- **Nighttime Lights** (NTL) - NASA VIIRS VNP46A2 at 500m resolution

## ✨ Features

### Core Capabilities
- 🌍 **Global Coverage**: Analyze any city worldwide
- 📊 **Multi-Year Analysis**: Track heat island evolution (2000-2024)
- 🗺️ **Interactive Visualizations**: Dynamic maps and charts
- 🔥 **Hotspot Detection**: Statistical clustering analysis (Getis-Ord Gi*)
- 📈 **Temporal Trends**: Multi-year comparison and trend analysis
- 💡 **Smart Recommendations**: Data-driven mitigation strategies
- 📄 **Report Generation**: Comprehensive PDF reports
- 🔄 **Real-time Processing**: Background analysis with status updates

### Analysis Algorithms
- Dynamic percentile-based thresholds
- Multi-variable convergence zone identification
- Spatial autocorrelation statistics
- Composite vulnerability scoring
- Temporal persistence analysis

## 🏗️ Architecture

### Frontend (Next.js 14)
```
frontend/
├── app/
│   ├── page.tsx           # Homepage
│   ├── layout.tsx         # Root layout
│   ├── globals.css        # Global styles
│   └── dashboard/         # Dashboard pages
├── components/            # Reusable components
├── lib/                  # Utilities and helpers
└── public/               # Static assets
```

### Backend (FastAPI)
```
backend/
├── app/
│   ├── api/routes/       # API endpoints
│   ├── core/            # Configuration
│   ├── gee/             # Google Earth Engine modules
│   │   ├── lst.py       # LST analyzer
│   │   ├── ndvi.py      # NDVI analyzer
│   │   └── hotspot.py   # Hotspot detection
│   └── schemas/         # Pydantic models
└── main.py              # Entry point
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Google Earth Engine account
- (Optional) PostgreSQL and Redis

### 1. Clone and Setup

```bash
# Clone the repository
cd ~/Desktop/uhi

# Backend setup
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Authenticate Google Earth Engine
earthengine authenticate
# Login with: maan@uni.minerva.edu

# Frontend setup
cd ../frontend
npm install
```

### 2. Environment Configuration

**Backend `.env`:**
```env
GEE_SERVICE_ACCOUNT=maan@uni.minerva.edu
GEE_PROJECT_ID=MOD11A2
SECRET_KEY=your-secret-key-here
BACKEND_CORS_ORIGINS=http://localhost:3000
```

**Frontend `.env.local`:**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Run the Application

**Terminal 1 - Backend:**
```bash
cd backend
source .venv/bin/activate
python main.py
```
→ API available at **http://localhost:8000**
→ API Docs at **http://localhost:8000/docs**

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```
→ App available at **http://localhost:3000**

## 📚 Documentation

### API Endpoints

#### Analysis
```
POST   /api/v1/analysis/create      Create new analysis
GET    /api/v1/analysis/{id}        Get analysis results
GET    /api/v1/analysis/            List all analyses
GET    /api/v1/analysis/{id}/status Get analysis status
DELETE /api/v1/analysis/{id}        Delete analysis
```

#### Cities
```
GET /api/v1/cities/search?q={query}  Search cities
GET /api/v1/cities/geocode           Geocode city
GET /api/v1/cities/suggest           Autocomplete
GET /api/v1/cities/popular           Popular cities
```

### Example API Request

```bash
curl -X POST http://localhost:8000/api/v1/analysis/create \
  -H "Content-Type: application/json" \
  -d '{
    "city_name": "Tokyo",
    "latitude": 35.6762,
    "longitude": 139.6503,
    "start_year": 2020,
    "end_year": 2023,
    "include_lst": true,
    "include_ndvi": true,
    "include_lulc": true,
    "include_ntl": true
  }'
```

## 🔬 Technical Details

### Data Processing Pipeline

1. **Data Acquisition**: Load satellite imagery from Google Earth Engine
2. **Quality Control**: Apply cloud masking and quality flags
3. **Temporal Aggregation**: Create composite images (mean/median)
4. **Statistical Analysis**: Extract regional statistics and percentiles
5. **Hotspot Detection**: Identify convergence zones and spatial clusters
6. **Visualization**: Generate maps and charts
7. **Export**: Save results and generate reports

### Spatial Statistics

- **Getis-Ord Gi\***: Local hotspot analysis with Z-scores
- **Local Moran's I**: Spatial autocorrelation validation
- **K-Nearest Neighbors**: Spatial weights construction (k=8)
- **Confidence Levels**: 90%, 95%, 99% significance testing

### Multi-Variable Convergence

Hotspots identified where ALL conditions are met:
1. ✓ High LST (> 80th percentile)
2. ✓ Low NDVI (< 20th percentile)
3. ✓ Urban land use (LULC class 13)
4. ✓ High nighttime lights (> 80th percentile)

## 🛠️ Technology Stack

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS + Custom glassmorphism
- **Maps**: Leaflet / React-Leaflet
- **Charts**: Recharts
- **State**: React Query (TanStack Query)
- **HTTP**: Axios

### Backend
- **Framework**: FastAPI
- **Language**: Python 3.9+
- **GEE**: earthengine-api
- **Spatial**: GeoPandas, PySAL, ESDA
- **Stats**: NumPy, SciPy, Pandas
- **Viz**: Matplotlib, Seaborn
- **DB**: SQLAlchemy (optional)
- **Cache**: Redis (optional)

## 📊 Data Sources

| Dataset | Collection | Resolution | Temporal | Purpose |
|---------|-----------|------------|----------|---------|
| LST | MODIS/061/MOD11A2 | 1km | 8-day composite | Temperature analysis |
| NDVI | MODIS/061/MOD13Q1 | 250m | 16-day composite | Vegetation coverage |
| LULC | MODIS/061/MCD12Q1 | 500m | Annual | Land use classification |
| NTL | NASA/VIIRS/002/VNP46A2 | 500m | Monthly composite | Urban activity |

## 🎨 Design Philosophy

- **Visual Excellence**: Rich gradients, glassmorphism, smooth animations
- **Modern Aesthetics**: Dark mode, vibrant colors, premium feel
- **Responsive**: Mobile-first design approach
- **Accessible**: WCAG 2.1 AA compliance
- **Fast**: Optimized loading and rendering

## 📝 Development Roadmap

### Phase 1: Foundation ✅
- [x] Project setup and architecture
- [x] Backend API with FastAPI
- [x] Google Earth Engine integration
- [x] LST and NDVI analysis
- [x] Frontend homepage
- [x] City search and geocoding

### Phase 2: Core Features (In Progress)
- [ ] Interactive dashboard
- [ ] Map visualizations
- [ ] Charts and graphs
- [ ] LULC and NTL analysis
- [ ] Hotspot detection
- [ ] Multi-year comparison

### Phase 3: Advanced Features
- [ ] User authentication
- [ ] Spatial statistics (Getis-Ord Gi*)
- [ ] Temporal persistence analysis
- [ ] Recommendations engine
- [ ] PDF report generation

### Phase 4: Production
- [ ] Database integration (PostgreSQL)
- [ ] Redis caching
- [ ] Performance optimization
- [ ] Testing suite
- [ ] Deployment (Vercel + Railway)

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test

# End-to-end tests
npm run test:e2e
```

## 🚢 Deployment

### Frontend (Vercel)
```bash
cd frontend
vercel deploy
```

### Backend (Railway/Google Cloud Run)
```bash
cd backend
# Using Docker
docker build -t uhi-backend .
docker push your-registry/uhi-backend
```

## 📖 Research Background

This application is based on peer-reviewed research on Urban Heat Islands using satellite data analysis. The methodology implements:

- Two-tier analytical framework (convergence + spatial statistics)
- Dynamic percentile-based thresholds
- Multi-variable integration (LST, NDVI, LULC, NTL)
- Statistical validation through spatial autocorrelation
- Temporal evolution tracking

For more details, see the research documentation in `End of Year Report_compressed.txt`.

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines before submitting PRs.

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- Google Earth Engine for satellite data and processing infrastructure
- NASA and USGS for MODIS and VIIRS datasets
- Minerva University for research support
- OpenStreetMap for geocoding services

## 📧 Contact

For questions or support:
- Email: maan@uni.minerva.edu
- Project: MOD11A2

## 🔗 Links

- [Google Earth Engine](https://earthengine.google.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [MODIS Data](https://modis.gsfc.nasa.gov/)

---

**Built with ❤️ for urban climate research and sustainable city planning**
