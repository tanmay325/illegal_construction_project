"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# Area Selection Schemas
class AreaCoordinates(BaseModel):
    """Coordinates for area selection"""
    type: str = "Polygon"
    coordinates: List[List[List[float]]]  # GeoJSON format


class AreaSelectionRequest(BaseModel):
    """Request to select an area for detection"""
    name: Optional[str] = None
    geometry: AreaCoordinates
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Downtown Area",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[72.8777, 19.0760], [72.8877, 19.0760], [72.8877, 19.0860], [72.8777, 19.0860], [72.8777, 19.0760]]]
                }
            }
        }


class ManualCoordinatesRequest(BaseModel):
    """Manual coordinate input (bounding box)"""
    name: Optional[str] = None
    min_lat: float = Field(..., ge=-90, le=90)
    max_lat: float = Field(..., ge=-90, le=90)
    min_lon: float = Field(..., ge=-180, le=180)
    max_lon: float = Field(..., ge=-180, le=180)
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Test Area",
                "min_lat": 19.0760,
                "max_lat": 19.0860,
                "min_lon": 72.8777,
                "max_lon": 72.8877
            }
        }


class AreaResponse(BaseModel):
    """Response for area selection"""
    id: int
    name: Optional[str]
    area_km2: Optional[float]
    status: str
    created_at: datetime
    geometry: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True


# Detection Schemas
class DetectionStartRequest(BaseModel):
    """Request to start detection for an area"""
    area_id: int


class DetectionResponse(BaseModel):
    """Detection result"""
    id: int
    area_id: int
    confidence: float
    estimated_height_m: Optional[float]
    class_name: str
    detected_at: datetime
    
    class Config:
        from_attributes = True


class DetectionStatusResponse(BaseModel):
    """Detection task status"""
    task_id: str
    status: str
    progress: int
    result: Optional[Dict[str, Any]]
    error_message: Optional[str]


# Violation Schemas
class ViolationResponse(BaseModel):
    """Violation details"""
    id: int
    area_id: int
    detection_id: int
    violation_type: str
    severity: str
    confidence_score: float
    shape_overlap_percent: Optional[float]
    height_difference_m: Optional[float]
    boundary_extension_m2: Optional[float] = None
    status: str
    notes: Optional[str] = None
    detected_at: datetime
    
    class Config:
        from_attributes = True


class ViolationListResponse(BaseModel):
    """List of violations with pagination"""
    total: int
    violations: List[ViolationResponse]
    page: int
    page_size: int


# Report Schemas
class ReportResponse(BaseModel):
    """Report details"""
    id: int
    violation_id: int
    report_type: str
    file_path: str
    generated_at: datetime
    
    class Config:
        from_attributes = True


# WebSocket Messages
class WSMessage(BaseModel):
    """WebSocket message format"""
    type: str  # progress, result, error
    data: Dict[str, Any]
