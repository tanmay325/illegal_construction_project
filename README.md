# AI-based Illegal Construction Detection System

An intelligent system for detecting illegal construction using satellite imagery, YOLOv8 object detection, and GIS cross-verification.

## Features

- 🛰️ **Satellite Image Analysis**: Fetch and process high-resolution satellite imagery
- 🤖 **AI Detection**: YOLOv8-based building detection
- 🗺️ **GIS Cross-Verification**: Compare with cadastral maps and zoning data
- 📊 **Interactive Dashboard**: Web-based monitoring and visualization
- 📍 **Geo-tagged Reports**: Violation reports with GPS coordinates and visual evidence
- ⚡ **Real-time Processing**: Background task processing with Celery

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL + PostGIS** - Geospatial database
- **YOLOv8** (Ultralytics) - Object detection
- **Celery + Redis** - Background task processing
- **GeoPandas, Shapely** - Geospatial operations

### Frontend
- **React.js** - UI framework
- **Leaflet** - Interactive maps
- **Ant Design** - UI components

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (recommended)
- PostgreSQL with PostGIS extension

### Installation

#### Option 1: Docker (Recommended)

1. Clone the repository
```bash
cd IllegalConstructionDetection
```

2. Copy environment file
```bash
copy .env.example .env
```

3. Start all services
```bash
docker-compose up -d
```

4. Access the application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

#### Option 2: Local Development

**Backend Setup:**

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` file with database credentials.

```bash
# Run database migrations
python -m app.core.database

# Start FastAPI server
uvicorn app.main:app --reload

# Start Celery worker (in another terminal)
celery -A app.core.celery_app worker --loglevel=info
```

**Frontend Setup:**

```bash
cd frontend
npm install
npm start
```

## Usage

1. **Select Area**: Draw a polygon on the map or enter coordinates manually
2. **Start Detection**: Trigger the detection process
3. **View Results**: Monitor real-time progress and view detected buildings
4. **Review Violations**: Check flagged illegal constructions
5. **Generate Reports**: Download PDF reports with visual evidence

## API Integration

### Google Earth Engine (Future)

Uncomment the GEE integration code in `backend/app/services/image_service.py` and add your API key to `.env`:

```
GOOGLE_EARTH_ENGINE_API_KEY=your_key_here
```

### Cadastral Map API (Future)

Uncomment the cadastral API integration in `backend/app/services/cadastral_service.py` and configure:

```
CADASTRAL_MAP_API_KEY=your_key_here
CADASTRAL_MAP_API_URL=https://api.cadastral.example.com
```

## Project Structure

```
IllegalConstructionDetection/
├── backend/
│   ├── app/
│   │   ├── api/routes/      # API endpoints
│   │   ├── core/            # Configuration & database
│   │   ├── models/          # Database models & schemas
│   │   ├── services/        # Business logic
│   │   ├── tasks/           # Celery tasks
│   │   └── main.py          # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   └── App.jsx
│   └── package.json
├── data/
│   ├── sample_images/       # Sample satellite images
│   ├── uploads/             # User uploads
│   └── reports/             # Generated reports
├── models/                  # YOLOv8 models
├── docker-compose.yml
└── .env.example
```

## Development

### Running Tests

```bash
cd backend
pytest tests/
```

### API Documentation

Visit http://localhost:8000/docs for interactive API documentation (Swagger UI).

## License

MIT License

## Contributors

- Prof. Swati G. Salunkhe
- Yash Salunke
- Tanmay Bhujbal
- Pragati Jagtap
- Harshawardhan Chavan
