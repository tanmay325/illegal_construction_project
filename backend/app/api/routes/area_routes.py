"""
API routes for area selection
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import Polygon, box
from shapely import wkt

from ...core.database import get_db
from ...models.models import SelectedArea
from ...models.schemas import (
    AreaSelectionRequest,
    ManualCoordinatesRequest,
    AreaResponse
)


def _area_to_response(area: SelectedArea) -> dict:
    """Convert a SelectedArea ORM object to a response dict with GeoJSON geometry"""
    from geoalchemy2.shape import to_shape
    from shapely.geometry import mapping
    geom = to_shape(area.geometry)
    return {
        "id": area.id,
        "name": area.name,
        "area_km2": area.area_km2,
        "status": area.status,
        "created_at": area.created_at,
        "geometry": mapping(geom),
    }

router = APIRouter(prefix="/api/areas", tags=["areas"])


@router.post("/select", response_model=AreaResponse)
async def select_area_polygon(
    request: AreaSelectionRequest,
    db: Session = Depends(get_db)
):
    """
    Select an area by drawing a polygon on the map
    """
    try:
        # Convert GeoJSON coordinates to Shapely Polygon
        coords = request.geometry.coordinates[0]
        polygon = Polygon(coords)
        
        # Calculate area in km²
        # Note: This is approximate. For accurate area calculation, use projected CRS
        area_km2 = polygon.area * 111 * 111  # Rough conversion from degrees to km²
        
        # Create database record
        area = SelectedArea(
            name=request.name,
            geometry=from_shape(polygon, srid=4326),
            area_km2=area_km2,
            status="pending"
        )
        
        db.add(area)
        db.commit()
        db.refresh(area)
        
        return _area_to_response(area)
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error creating area: {str(e)}")


@router.post("/select-coordinates", response_model=AreaResponse)
async def select_area_coordinates(
    request: ManualCoordinatesRequest,
    db: Session = Depends(get_db)
):
    """
    Select an area by entering coordinates manually (bounding box)
    """
    try:
        # Validate coordinates
        if request.min_lat >= request.max_lat:
            raise HTTPException(status_code=400, detail="min_lat must be less than max_lat")
        if request.min_lon >= request.max_lon:
            raise HTTPException(status_code=400, detail="min_lon must be less than max_lon")
        
        # Create bounding box polygon
        polygon = box(request.min_lon, request.min_lat, request.max_lon, request.max_lat)
        
        # Calculate area in km²
        area_km2 = polygon.area * 111 * 111
        
        # Create database record
        area = SelectedArea(
            name=request.name,
            geometry=from_shape(polygon, srid=4326),
            area_km2=area_km2,
            status="pending"
        )
        
        db.add(area)
        db.commit()
        db.refresh(area)
        
        return _area_to_response(area)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error creating area: {str(e)}")


@router.get("/{area_id}", response_model=AreaResponse)
async def get_area(area_id: int, db: Session = Depends(get_db)):
    """
    Get area details by ID
    """
    area = db.query(SelectedArea).filter(SelectedArea.id == area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="Area not found")
    return _area_to_response(area)


@router.get("/", response_model=List[AreaResponse])
async def list_areas(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all selected areas
    """
    areas = db.query(SelectedArea).offset(skip).limit(limit).all()
    return [_area_to_response(a) for a in areas]


@router.delete("/{area_id}")
async def delete_area(area_id: int, db: Session = Depends(get_db)):
    """
    Delete an area and all associated data
    """
    area = db.query(SelectedArea).filter(SelectedArea.id == area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="Area not found")
    
    db.delete(area)
    db.commit()
    
    return {"message": "Area deleted successfully"}
