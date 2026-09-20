<div align="center">

# UHI Explorer

### Finding a city's urban heat islands from orbit — and only trusting the ones two independent spatial statistics agree on

<img src="https://img.shields.io/badge/Google%20Earth%20Engine-4%20satellite%20collections-4285F4?logo=google&logoColor=white" alt="Google Earth Engine">
<img src="https://img.shields.io/badge/Spatial%20stats-Getis--Ord%20Gi*%20%2B%20Local%20Moran's%20I-2E86AB" alt="Getis-Ord Gi* and Local Moran's I">
<img src="https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white" alt="FastAPI 0.109">
<img src="https://img.shields.io/badge/Next.js-16-black?logo=nextdotjs&logoColor=white" alt="Next.js 16">
<img src="https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white" alt="TypeScript 5">
<img src="https://img.shields.io/badge/status-working%20prototype-E8804A" alt="Working prototype">

</div>

---

## The problem

Cities are hotter than the countryside around them. That much is easy to show. The hard part is
saying **precisely where** inside a city the heat concentrates, and doing it credibly enough that a
planner would act on the answer.

The obvious approach — take satellite land-surface temperature and threshold the top few percent —
produces a map almost immediately. It is also close to worthless, for two reasons:

1. **Hot pixels are not hot places.** A single scorching pixel surrounded by cool ones is sensor
   noise or a metal roof. What matters is a *cluster* of hot pixels that are hot **together**, which
   is a question about spatial autocorrelation, not about magnitude.
2. **Heat alone does not identify a heat island.** An urban heat island is a specific
   co-occurrence — high surface temperature, **low** vegetation, **high** built-up density. A desert
   is hot without being one.

UHI Explorer answers both. It pulls four satellite collections for any city on Earth, runs **two
independent local clustering statistics** over sampled points, and reports a location as a hotspot
only where the two methods **agree** — then repeats the whole thing across a span of years so the
result is a trend rather than a snapshot.

---

## Why two statistics instead of one

This is the design decision the project turns on.

**Getis-Ord Gi\*** asks: *is this point surrounded by a cluster of unusually high values?* It finds
concentrations of intensity, but it will happily flag a smooth regional gradient — the whole city
centre being warmer than the outskirts — as one enormous hotspot.

**Local Moran's I** asks a different question: *is this point similar to its neighbours, and is that
similarity unlikely under spatial randomness?* It separates genuine High-High clusters from
High-Low outliers, which is exactly the distinction Gi\* blurs.

Neither is a strict improvement on the other. They fail differently, which is the useful property:

```python
gi_results    = self.getis_ord_analysis(values, w)     # esda.getis_ord.G_Local(star=True)
moran_results = self.moran_analysis(values, w)         # esda.moran.Moran_Local
consensus     = gi_results['hotspots'] & moran_results['hotspots']
```

Taking the **intersection** trades recall for precision on purpose. A location survives only if a
statistic sensitive to *intensity* and a statistic sensitive to *spatial similarity* both flag it —
so the surviving hotspots are ones where a false positive would have required both methods to fail
in the same place at the same time.

The vote is then run independently over three variables — **LST**, **NDVI** and **nighttime
lights** — and a point is a final hotspot if at least one variable reaches consensus. Spatial
weights come from an **8-nearest-neighbour** matrix over 1,500 randomly sampled points, so
neighbourhood structure is defined by actual proximity rather than an arbitrary distance cutoff.

---

## The four satellite collections

Each one is doing a specific job. None is redundant.

| Signal | Collection | Resolution | What it contributes |
|---|---|---|---|
| **Land Surface Temperature** | `MODIS/061/MOD11A2` | 1 km, 8-day composite | The heat itself — the variable being clustered |
| **Vegetation Index (NDVI)** | `MODIS/061/MOD13Q1` | 250 m, 16-day | Cooling capacity. Low NDVI beside high LST is the heat-island signature; high NDVI with high LST is just a hot region |
| **Land Use / Land Cover** | `MODIS/061/MCD12Q1` | 500 m, annual | Isolates the built environment (MODIS urban class 13) so heat is attributed to development, not bare soil |
| **Nighttime Lights** | `NASA/VIIRS/002/VNP46A2` | 500 m, daily | A proxy for development intensity that is independent of daytime thermal data — and the reason a hotspot can be corroborated by a signal that has nothing to do with temperature |

All four are pulled server-side through the **Earth Engine Python API**, which means the pixel
reduction happens on Google's infrastructure and only sampled points and tile URLs cross the wire.
No raster ever gets downloaded.

---

## How a request flows

```
Browser                    FastAPI                     Earth Engine
   │                          │                             │
   ├─ GET /cities/geocode ───▶│                             │
   │◀──── lat / lon ──────────┤                             │
   │                          │                             │
   ├─ POST /analysis/create ─▶│                             │
   │◀─ 201 { analysis_id } ───┤  (returns immediately;      │
   │                          │   work runs in a            │
   │                          │   BackgroundTask)           │
   │                          ├── per year: load LST, ─────▶│
   │                          │   NDVI, LULC, NTL           │
   │                          │◀── reduced statistics ──────┤
   │                          ├── sample 1,500 points ─────▶│
   │                          │◀── multi-band samples ──────┤
   │                          ├── KNN weights (k=8)         │
   │                          ├── Gi* ∩ Moran's I           │
   │                          ├── consensus vote            │
   │                          ├── getMapId() ──────────────▶│
   │                          │◀── XYZ tile URLs ───────────┤
   ├─ GET /analysis/{id} ────▶│                             │
   │   (polled until done)    │                             │
   │◀─ results + tile URLs ───┤                             │
   │                          │                             │
   └─ Leaflet renders GEE tiles directly from Google
```

Multi-year analysis over four collections takes well past any sane HTTP timeout, so
`POST /analysis/create` returns a `201` with an `analysis_id` straight away and the work continues
in a FastAPI `BackgroundTask`. The client polls `GET /analysis/{id}/status` until the state leaves
`PROCESSING`. The map layers are **Earth Engine XYZ tile URLs** handed to Leaflet, so the browser
streams imagery from Google directly and the API never proxies pixels.

---

## API

Base path `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/analysis/create` | Start an analysis for a city over a year range. Returns `201` + `analysis_id` |
| `GET` | `/analysis/{id}` | Full results: per-year statistics, hotspots, tile URLs |
| `GET` | `/analysis/{id}/status` | Lightweight poll target — `PENDING` / `PROCESSING` / `COMPLETED` / `FAILED` |
| `GET` | `/analysis/` | List analyses |
| `GET` | `/cities/search` | City search |
| `GET` | `/cities/geocode` | Resolve a city name to coordinates |
| `GET` | `/cities/suggest` | Typeahead suggestions |
| `GET` | `/cities/popular` | Preset cities |

Interactive OpenAPI docs are served at `/docs` once the backend is running.

---

## Stack

<table>
<tr><td width="50%" valign="top">

**Backend**

| | |
|---|---|
| FastAPI 0.109 | Async API, `BackgroundTasks`, auto OpenAPI |
| earthengine-api | Server-side satellite processing |
| esda / libpysal | `G_Local`, `Moran_Local`, KNN spatial weights |
| GeoPandas / Shapely | Geometry handling, spatial joins |
| NumPy / pandas / SciPy | Sampling, reductions, z-scores |
| Pydantic v2 + pydantic-settings | Schema validation, env-based config |

</td><td width="50%" valign="top">

**Frontend**

| | |
|---|---|
| Next.js 16 (App Router) | Routing, SSR |
| React 19 + TypeScript 5 | Typed component tree |
| Leaflet + react-leaflet | Slippy map, GEE tile overlays |
| Recharts | Time-series charts |
| TanStack Query + SWR | Async state, polling |
| Tailwind CSS 4 | Styling |

</td></tr>
</table>

Leaflet touches `window` at import time and breaks under server rendering, so `MapComponent` is
pulled in through `next/dynamic` with `ssr: false` — the standard fix, applied deliberately rather
than discovered at deploy time.

---

## Running it

**Prerequisites:** Python 3.10+, Node 18+, and a Google Cloud project **registered for Earth
Engine** with a service account key. Earth Engine access is not automatic — register at
[earthengine.google.com](https://earthengine.google.com/) first.

```bash
git clone https://github.com/rayyanmaan/UHI-Explorer.git
cd UHI-Explorer

# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # fill in GEE_SERVICE_ACCOUNT, GEE_PROJECT_ID,
                              # GEE_PRIVATE_KEY_PATH and SECRET_KEY
uvicorn main:app --reload     # → http://localhost:8000  (docs at /docs)

# Frontend, in a second terminal
cd ../frontend
npm install
npm run dev                   # → http://localhost:3000
```

Never commit the service account JSON. `.gitignore` excludes `*service-account*.json`, `*-key.json`
and `.env*`, and `SECRET_KEY` has **no default value in code** — a literal fallback in `config.py` is
how an example key ends up signing real tokens.

---

## Repository map

```
UHI-Explorer/
├── backend/
│   ├── main.py                     FastAPI app + CORS
│   ├── app/
│   │   ├── core/config.py          pydantic-settings, collection IDs, KNN k
│   │   ├── core/gee_init.py        Earth Engine service-account auth
│   │   ├── gee/
│   │   │   ├── lst.py              MOD11A2  — land surface temperature
│   │   │   ├── ndvi.py             MOD13Q1  — vegetation index
│   │   │   ├── lulc.py             MCD12Q1  — land cover, urban class
│   │   │   ├── ntl.py              VNP46A2  — nighttime lights
│   │   │   └── hotspot.py          Gi* + Moran's I consensus, KNN weights
│   │   ├── api/routes/analysis.py  async pipeline, background processing
│   │   ├── api/routes/cities.py    geocoding and search
│   │   └── schemas/analysis.py     request/response models
│   └── .env.example
└── frontend/
    ├── app/page.tsx                landing + city selection
    ├── app/dashboard/page.tsx      analysis dashboard, layer switching
    └── components/MapComponent.tsx Leaflet map, dynamically imported
```

---

## Current state, stated plainly

This is a **working prototype**, and the README should say which parts are load-bearing and which
are not:

- **Real and working:** Earth Engine authentication and data loading for all four collections;
  multi-year processing; the Gi\* + Moran's I consensus pipeline; KNN spatial weights; background
  task handling with status polling; city geocoding; live GEE tile rendering with layer switching.
- **Prototype-grade:** analyses are held in an **in-memory dictionary** (`analyses_db = {}`), so
  they are lost on restart and the API will not scale past one process. Postgres and Redis appear in
  `requirements.txt` for that migration but are **not wired up yet**.
- **Placeholder:** the four summary index tiles on the dashboard (LST 34.2 °C, NDVI 0.18, …) are
  **hardcoded display values**, not live figures. The map, the layers and the analysis pipeline
  behind them are real; those four cards still need connecting to the response payload.

### Next steps, in priority order

1. Replace the in-memory store with Postgres so analyses survive a restart.
2. Wire the dashboard summary tiles to the live analysis payload.
3. Cache Earth Engine reductions in Redis — the same city-year is currently recomputed every time.
4. Add tests. There are none, and the consensus logic in `hotspot.py` is the part most worth
   pinning down with fixtures.
