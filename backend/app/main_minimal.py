"""
Minimal FastAPI application for development (without database)
Use this to test the frontend while setting up full dependencies
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Create FastAPI app
app = FastAPI(
    title="Illegal Construction Detection API (Minimal)",
    description="Minimal version for development",
    version="1.0.0-dev"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Illegal Construction Detection API (Minimal Mode)",
        "version": "1.0.0-dev",
        "note": "This is a minimal version. Install full dependencies for complete functionality.",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "mode": "minimal"}

# Mock endpoints for frontend testing
@app.get("/api/areas/")
async def list_areas():
    """Mock: List areas"""
    return []

@app.post("/api/areas/select")
async def select_area(data: dict):
    """Mock: Select area"""
    return {
        "id": 1,
        "name": data.get("name", "Test Area"),
        "area_km2": 5.5,
        "status": "pending",
        "created_at": "2024-01-01T00:00:00"
    }

@app.post("/api/areas/select-coordinates")
async def select_area_coords(data: dict):
    """Mock: Select area by coordinates"""
    return {
        "id": 1,
        "name": data.get("name", "Test Area"),
        "area_km2": 5.5,
        "status": "pending",
        "created_at": "2024-01-01T00:00:00"
    }

@app.post("/api/detection/start")
async def start_detection(data: dict):
    """Mock: Start detection"""
    return {
        "task_id": "test-task-123",
        "area_id": data.get("area_id"),
        "status": "started",
        "message": "Detection process started (mock)"
    }

@app.get("/api/violations/")
async def list_violations():
    """Mock: List violations"""
    return {
        "total": 0,
        "violations": [],
        "page": 1,
        "page_size": 50
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
