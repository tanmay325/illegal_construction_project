# Backend Setup Instructions

## Current Status

✅ **Frontend**: Running on http://localhost:3000  
✅ **Backend (Minimal)**: Running on http://localhost:8000

## What's Running

The backend is currently running in **minimal mode** with mock endpoints. This allows you to test the frontend interface without the full database and ML dependencies.

### Minimal Mode Features:
- ✅ Basic API endpoints
- ✅ CORS enabled for frontend
- ✅ Mock responses for area selection
- ✅ Mock responses for detection workflow
- ❌ No database (PostgreSQL not required)
- ❌ No YOLOv8 detection
- ❌ No actual processing

## To Enable Full Functionality

### Option 1: Install All Dependencies (Recommended for Production)

```bash
cd backend

# Install all dependencies
pip install -r requirements.txt

# This may take 10-15 minutes due to large packages like PyTorch
```

**Note**: The requirements.txt has been updated to fix Python 3.12 compatibility:
- PyTorch: 2.1.2 → 2.2.0
- TorchVision: 0.16.2 → 0.17.0

### Option 2: Install Dependencies Gradually

```bash
# Core API (already installed)
pip install fastapi uvicorn[standard] pydantic pydantic-settings python-dotenv

# Database support
pip install sqlalchemy psycopg2-binary geoalchemy2 alembic

# Geospatial libraries
pip install geopandas shapely rasterio pyproj fiona

# Machine Learning (largest packages)
pip install torch==2.2.0 torchvision==0.17.0
pip install ultralytics opencv-python pillow

# Background tasks
pip install celery redis

# Report generation
pip install reportlab matplotlib
```

### Option 3: Use Docker (Easiest)

```bash
# Make sure Docker Desktop is running
docker-compose up -d
```

## Current Commands

### Frontend (Running)
```bash
cd frontend
npm run dev
```
Access: http://localhost:3000

### Backend (Running - Minimal Mode)
```bash
cd backend
python -m uvicorn app.main_minimal:app --reload --port 8000
```
Access: http://localhost:8000/docs

### Backend (Full Mode - After Installing Dependencies)
```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

## Troubleshooting

### Issue: pip install hangs or gets interrupted
**Solution**: Install packages in smaller batches (see Option 2 above)

### Issue: PyTorch version error
**Solution**: Already fixed! Using PyTorch 2.2.0 for Python 3.12 compatibility

### Issue: Docker not working
**Solution**: Make sure Docker Desktop is installed and running

## What You Can Do Now

With the current minimal setup:
1. ✅ Test the frontend UI
2. ✅ Test area selection (polygon drawing and coordinates)
3. ✅ Test navigation between pages
4. ❌ Actual detection won't work (needs full dependencies)
5. ❌ Database operations won't work (needs PostgreSQL)

The frontend will work perfectly for UI testing, but backend processing requires full dependencies!
