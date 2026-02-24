# Quick Start Guide

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ with PostGIS extension
- Redis (optional, for Celery)

## Local Development Setup

### 1. Environment Setup

Copy the environment file:
```bash
copy .env.example .env
```

Edit `.env` and configure your database credentials.

### 2. Database Setup

Install PostgreSQL with PostGIS extension:
```bash
# On Windows, download and install from:
# https://www.postgresql.org/download/windows/
# Make sure to install PostGIS extension during setup
```

Create database:
```sql
CREATE DATABASE illegal_construction_db;
\c illegal_construction_db
CREATE EXTENSION postgis;
```

### 3. Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Initialize database tables:
```bash
python -c "from app.core.database import create_tables; create_tables()"
```

Start FastAPI server:
```bash
uvicorn app.main:app --reload
```

API will be available at: http://localhost:8000
API Docs: http://localhost:8000/docs

### 4. Celery Worker (Optional)

Install and start Redis:
```bash
# Download Redis for Windows from:
# https://github.com/microsoftarchive/redis/releases
```

Start Celery worker:
```bash
celery -A app.core.celery_app worker --loglevel=info --pool=solo
```

### 5. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at: http://localhost:3000

## Docker Setup (Recommended)

```bash
docker-compose up -d
```

This will start:
- PostgreSQL with PostGIS (port 5432)
- Redis (port 6379)
- FastAPI backend (port 8000)
- Celery worker
- React frontend (port 3000)

## Usage

1. **Select Area**: Go to http://localhost:3000 and draw a polygon or enter coordinates
2. **Start Detection**: Navigate to Detection tab and click "Start Detection"
3. **View Results**: Monitor progress and view detected buildings on the map
4. **Review Violations**: Check the Violations tab for flagged illegal constructions
5. **Analytics**: View statistics and trends in the Analytics tab

## Troubleshooting

### Database Connection Error
- Ensure PostgreSQL is running
- Check DATABASE_URL in `.env`
- Verify PostGIS extension is installed

### YOLOv8 Model Download
- On first run, YOLOv8 model will be downloaded automatically
- Requires internet connection
- Model will be saved to `./models/yolov8n.pt`

### Celery Worker Not Starting
- Ensure Redis is running
- Check REDIS_URL in `.env`
- On Windows, use `--pool=solo` flag

## API Integration

### Enable Google Earth Engine

1. Get API key from https://earthengine.google.com/
2. Add to `.env`:
   ```
   GOOGLE_EARTH_ENGINE_API_KEY=your_key_here
   ```
3. Uncomment GEE code in `backend/app/services/image_service.py`

### Enable Cadastral Map API

1. Get API credentials
2. Add to `.env`:
   ```
   CADASTRAL_MAP_API_KEY=your_key_here
   CADASTRAL_MAP_API_URL=https://api.example.com
   ```
3. Uncomment cadastral API code in `backend/app/services/cadastral_service.py`
