"""
Database models with PostGIS geometry support
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from datetime import datetime
from ..core.database import Base


class SelectedArea(Base):
    """User-selected areas for detection"""
    __tablename__ = "selected_areas"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    geometry = Column(Geometry('POLYGON', srid=4326), nullable=False)  # WGS84
    area_km2 = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String, default="admin")
    status = Column(String, default="pending")  # pending, processing, completed, failed
    
    # Relationships
    detections = relationship("Detection", back_populates="area", cascade="all, delete-orphan")
    violations = relationship("Violation", back_populates="area", cascade="all, delete-orphan")


class Detection(Base):
    """YOLOv8 detected buildings"""
    __tablename__ = "detections"
    
    id = Column(Integer, primary_key=True, index=True)
    area_id = Column(Integer, ForeignKey("selected_areas.id"), nullable=False)
    geometry = Column(Geometry('POLYGON', srid=4326), nullable=False)  # Building footprint
    centroid = Column(Geometry('POINT', srid=4326), nullable=False)  # Building center
    confidence = Column(Float)  # YOLOv8 confidence score
    estimated_height_m = Column(Float, nullable=True)  # Estimated building height
    class_name = Column(String, default="building")
    bbox_coords = Column(JSON)  # Bounding box in pixel coordinates
    detected_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    area = relationship("SelectedArea", back_populates="detections")
    violation = relationship("Violation", back_populates="detection", uselist=False)


class CadastralBuilding(Base):
    """Approved buildings from cadastral data"""
    __tablename__ = "cadastral_buildings"
    
    id = Column(Integer, primary_key=True, index=True)
    cadastral_id = Column(String, unique=True, index=True)  # Official cadastral ID
    geometry = Column(Geometry('POLYGON', srid=4326), nullable=False)  # Approved plot boundary
    building_geometry = Column(Geometry('POLYGON', srid=4326), nullable=True)  # Approved building footprint
    approved_height_m = Column(Float, nullable=True)
    building_type = Column(String)  # residential, commercial, industrial, etc.
    approval_date = Column(DateTime, nullable=True)
    owner_name = Column(String, nullable=True)
    plot_number = Column(String, nullable=True)
    zone_type = Column(String, nullable=True)  # zoning classification
    metadata = Column(JSON, nullable=True)  # Additional cadastral data
    created_at = Column(DateTime, default=datetime.utcnow)


class Violation(Base):
    """Detected violations (illegal constructions)"""
    __tablename__ = "violations"
    
    id = Column(Integer, primary_key=True, index=True)
    area_id = Column(Integer, ForeignKey("selected_areas.id"), nullable=False)
    detection_id = Column(Integer, ForeignKey("detections.id"), nullable=False)
    violation_type = Column(String)  # no_cadastral_match, shape_mismatch, height_violation, boundary_violation
    severity = Column(String, default="medium")  # low, medium, high
    confidence_score = Column(Float)  # Confidence in violation detection
    
    # Mismatch details
    shape_overlap_percent = Column(Float, nullable=True)
    height_difference_m = Column(Float, nullable=True)
    boundary_extension_m2 = Column(Float, nullable=True)
    
    # Evidence
    satellite_image_path = Column(String, nullable=True)
    overlay_image_path = Column(String, nullable=True)
    
    # Status
    status = Column(String, default="pending")  # pending, verified, false_positive, resolved
    notes = Column(Text, nullable=True)
    detected_at = Column(DateTime, default=datetime.utcnow)
    verified_at = Column(DateTime, nullable=True)
    verified_by = Column(String, nullable=True)
    
    # Relationships
    area = relationship("SelectedArea", back_populates="violations")
    detection = relationship("Detection", back_populates="violation")
    reports = relationship("Report", back_populates="violation", cascade="all, delete-orphan")


class Report(Base):
    """Generated violation reports"""
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    violation_id = Column(Integer, ForeignKey("violations.id"), nullable=False)
    report_type = Column(String, default="violation")  # violation, summary, analytics
    file_path = Column(String)  # Path to PDF report
    generated_at = Column(DateTime, default=datetime.utcnow)
    generated_by = Column(String, default="admin")
    metadata = Column(JSON, nullable=True)  # Report metadata
    
    # Relationships
    violation = relationship("Violation", back_populates="reports")


class ProcessingTask(Base):
    """Track background processing tasks"""
    __tablename__ = "processing_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String, unique=True, index=True)  # Celery task ID
    area_id = Column(Integer, ForeignKey("selected_areas.id"), nullable=True)
    task_type = Column(String)  # detection, verification, report_generation
    status = Column(String, default="pending")  # pending, running, completed, failed
    progress = Column(Integer, default=0)  # 0-100
    result = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
