# 🚀 UHI Explorer - Quick Start Checklist

Use this checklist to get your application running!

## ✅ Pre-Flight Checklist

### 1. Backend Setup
- [ ] Navigate to backend directory: `cd ~/Desktop/uhi/backend`
- [ ] Create virtual environment: `python -m venv .venv`
- [ ] Activate virtual environment: `source .venv/bin/activate`
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Authenticate GEE: `earthengine authenticate` (use maan@uni.minerva.edu)
- [ ] Create `.env` file: `cp .env.example .env`
- [ ] Test GEE: `python -c "import ee; ee.Initialize(project='MOD11A2'); print('✓ Success')"`

### 2. Frontend Setup
- [ ] Navigate to frontend directory: `cd ~/Desktop/uhi/frontend`
- [ ] Install dependencies: `npm install` (should already be done)
- [ ] Create `.env.local` file with `NEXT_PUBLIC_API_URL=http://localhost:8000`

## 🏃 Running the Application

### Terminal 1: Backend
```bash
cd ~/Desktop/uhi/backend
source .venv/bin/activate
python main.py
```
**Expected output:**
```
🚀 Starting UHI Explorer API...
✓ Google Earth Engine initialized successfully
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Terminal 2: Frontend
```bash
cd ~/Desktop/uhi/frontend
npm run dev
```
**Expected output:**
```
  ▲ Next.js 14.x.x
  - Local:        http://localhost:3000
  ✓ Ready in Xms
```

## 🧪 Testing (Do these in order!)

### Test 1: Backend Health Check
```bash
curl http://localhost:8000/health
```
**Expected:** `{"status":"healthy","version":"1.0.0",...}`

### Test 2: API Documentation
**Action:** Open http://localhost:8000/docs in browser
**Expected:** Swagger UI with API endpoints

### Test 3: Get Popular Cities
```bash
curl http://localhost:8000/api/v1/cities/popular
```
**Expected:** JSON array with Tokyo, New York, London, etc.

### Test 4: Search for a City
```bash
curl "http://localhost:8000/api/v1/cities/search?q=tokyo&limit=3"
```
**Expected:** JSON array with Tokyo search results

### Test 5: Create Test Analysis
```bash
curl -X POST http://localhost:8000/api/v1/analysis/create \
  -H "Content-Type: application/json" \
  -d '{
    "city_name": "Tokyo",
    "latitude": 35.6762,
    "longitude": 139.6503,
    "start_year": 2020,
    "end_year": 2020,
    "include_lst": true,
    "include_ndvi": true
  }'
```
**Expected:** JSON with `analysis_id`, copy this ID!

### Test 6: Check Analysis Status
```bash
# Replace {analysis_id} with the ID from Test 5
curl http://localhost:8000/api/v1/analysis/{analysis_id}/status
```
**Expected:** `{"status":"processing"...}` then later `{"status":"completed"...}`

### Test 7: Frontend Homepage
**Action:** Open http://localhost:3000 in browser
**Expected:** Beautiful homepage with:
- Purple/pink gradient background
- "UHI Explorer" logo
- City search bar
- Feature cards
- Data sources section

## ✨ Success Indicators

You know everything is working when you see:

**Backend:**
- ✅ Server running on port 8000
- ✅ "✓ Google Earth Engine initialized successfully"
- ✅ No error messages in terminal
- ✅ Swagger UI loads at /docs

**Frontend:**
- ✅ Page loads at http://localhost:3000
- ✅ No console errors (check browser DevTools)
- ✅ Smooth gradient background
- ✅ All images and icons load

**API:**
- ✅ Health check returns healthy status
- ✅ Cities endpoint returns data
- ✅ Analysis creation returns analysis_id
- ✅ Status endpoint shows processing/completed

## 🐛 Quick Troubleshooting

### Backend Issues

**Problem:** `ModuleNotFoundError: No module named 'fastapi'`
**Solution:**
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

**Problem:** `Google Earth Engine authentication failed`
**Solution:**
```bash
earthengine authenticate
# Use browser to login with maan@uni.minerva.edu
```

**Problem:** `Port 8000 already in use`
**Solution:**
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9
# Or change port in main.py to 8001
```

### Frontend Issues

**Problem:** `Module not found` errors
**Solution:**
```bash
rm -rf node_modules .next
npm install
npm run dev
```

**Problem:** `API requests failing with CORS error`
**Solution:**
- Check backend is running on port 8000
- Verify `NEXT_PUBLIC_API_URL=http://localhost:8000` in `.env.local`
- Check browser console for exact error

**Problem:** `npm install` takes too long
**Solution:**
```bash
# Use npm cache clean
npm cache clean --force
npm install
```

### GEE Issues

**Problem:** `Project 'MOD11A2' not found`
**Solution:**
- Verify you're logged in as maan@uni.minerva.edu
- Re-authenticate: `earthengine authenticate`
- Check project ID in backend/.env

**Problem:** `Analysis stays in 'processing' forever`
**Solution:**
- Check backend terminal for error messages
- Verify GEE authentication is valid
- Try with smaller date range (single year)

## 📝 Quick Commands Reference

### Backend
```bash
# Activate environment
source .venv/bin/activate

# Run server
python main.py

# Run with specific port
uvicorn main:app --port 8001

# Run with auto-reload
uvicorn main:app --reload
```

### Frontend
```bash
# Development server
npm run dev

# Production build
npm run build

# Start production server
npm start

# Run linter
npm run lint
```

### Testing
```bash
# Test GEE connection
python -c "import ee; ee.Initialize(project='MOD11A2'); print('✓ Success')"

# Test API health
curl http://localhost:8000/health

# Test cities endpoint
curl "http://localhost:8000/api/v1/cities/search?q=tokyo"
```

## 📂 Important Files

| File | Purpose |
|------|---------|
| `backend/main.py` | FastAPI application entry point |
| `backend/app/core/config.py` | Configuration and settings |
| `backend/app/gee/lst.py` | LST data analyzer |
| `backend/app/gee/ndvi.py` | NDVI data analyzer |
| `backend/app/api/routes/analysis.py` | Analysis API endpoints |
| `frontend/app/page.tsx` | Homepage component |
| `frontend/app/layout.tsx` | Root layout |
| `frontend/app/globals.css` | Global styles |

## 🎯 Next Development Steps

After confirming everything works:

1. **Create Dashboard Page**
   - File: `frontend/app/dashboard/page.tsx`
   - Add analysis creation form
   - Display results

2. **Add Map Component**
   - File: `frontend/components/maps/UHIMap.tsx`
   - Integrate Leaflet
   - Show temperature heatmap

3. **Complete Backend Analyzers**
   - File: `backend/app/gee/lulc.py`
   - File: `backend/app/gee/ntl.py`

4. **Add Charts**
   - File: `frontend/components/charts/TemperatureTrend.tsx`
   - Use Recharts library

## 📖 Documentation

- **Main README**: `README.md`
- **Setup Guide**: `STARTUP_GUIDE.md`
- **Project Summary**: `PROJECT_SUMMARY.md`
- **API Docs**: http://localhost:8000/docs (when running)

## 🎉 You're Ready!

Once all checkboxes above are checked, you're ready to start developing!

**Final command to run everything:**
```bash
# Terminal 1 - Backend
cd ~/Desktop/uhi/backend && source .venv/bin/activate && python main.py

# Terminal 2 - Frontend  
cd ~/Desktop/uhi/frontend && npm run dev
```

Then visit: **http://localhost:3000** 🚀

---

**Built with ❤️ for urban climate research**
