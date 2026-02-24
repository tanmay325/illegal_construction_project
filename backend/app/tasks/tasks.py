"""
Celery background tasks for detection workflow
"""
from celery import Task
from sqlalchemy.orm import Session
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import shape as shapely_shape

from ..core.celery_app import celery_app
from ..core.database import SessionLocal
from ..models.models import SelectedArea, Detection, CadastralBuilding, Violation, ProcessingTask
from ..services.image_service import ImageService
from ..services.detection_service import DetectionService
from ..services.cadastral_service import CadastralService
from ..services.verification_service import VerificationService
from ..services.report_service import ReportService


class DatabaseTask(Task):
    """Base task with database session"""
    _db = None
    
    @property
    def db(self):
        if self._db is None:
            self._db = SessionLocal()
        return self._db
    
    def after_return(self, *args, **kwargs):
        if self._db is not None:
            self._db.close()
            self._db = None


@celery_app.task(bind=True, base=DatabaseTask)
def process_area_detection(self, area_id: int):
    """
    Main task to process detection for a selected area
    Orchestrates the entire workflow
    """
    db = self.db
    
    try:
        # Update task status
        self.update_state(state='PROGRESS', meta={'progress': 0, 'status': 'Starting detection'})
        
        # Get area
        area = db.query(SelectedArea).filter(SelectedArea.id == area_id).first()
        if not area:
            raise Exception(f"Area {area_id} not found")
        
        # Convert geometry to Shapely polygon
        polygon = to_shape(area.geometry)
        bounds = polygon.bounds  # (minx, miny, maxx, maxy)
        
        # Step 1: Fetch satellite image
        self.update_state(state='PROGRESS', meta={'progress': 20, 'status': 'Fetching satellite image'})
        image_service = ImageService()
        image_path, image_metadata = image_service.fetch_satellite_image(polygon)
        
        # Step 2: Run YOLOv8 detection
        self.update_state(state='PROGRESS', meta={'progress': 40, 'status': 'Running building detection'})
        detection_service = DetectionService()
        detections = detection_service.detect_buildings(image_path, bounds)
        
        # Save detections to database
        detection_records = []
        for det in detections:
            detection_record = Detection(
                area_id=area_id,
                geometry=from_shape(det['geometry'], srid=4326),
                centroid=from_shape(det['centroid'], srid=4326),
                confidence=det['confidence'],
                estimated_height_m=det['estimated_height_m'],
                class_name=det['class_name'],
                bbox_coords=det['bbox_pixels']
            )
            db.add(detection_record)
            detection_records.append(detection_record)
        
        db.commit()
        
        # Step 3: Fetch cadastral data
        self.update_state(state='PROGRESS', meta={'progress': 60, 'status': 'Fetching cadastral data'})
        cadastral_service = CadastralService()
        cadastral_buildings = cadastral_service.fetch_cadastral_data(polygon)
        
        # Save cadastral data to database
        for cad in cadastral_buildings:
            # Check if already exists
            existing = db.query(CadastralBuilding).filter(
                CadastralBuilding.cadastral_id == cad['cadastral_id']
            ).first()
            
            if not existing:
                cadastral_record = CadastralBuilding(
                    cadastral_id=cad['cadastral_id'],
                    geometry=from_shape(cad['geometry'], srid=4326),
                    building_geometry=from_shape(cad['building_geometry'], srid=4326) if cad.get('building_geometry') else None,
                    approved_height_m=cad.get('approved_height_m'),
                    building_type=cad.get('building_type'),
                    approval_date=cad.get('approval_date'),
                    owner_name=cad.get('owner_name'),
                    plot_number=cad.get('plot_number'),
                    zone_type=cad.get('zone_type'),
                    metadata=cad.get('metadata')
                )
                db.add(cadastral_record)
        
        db.commit()
        
        # Step 4: Cross-verify detections
        self.update_state(state='PROGRESS', meta={'progress': 80, 'status': 'Cross-verifying with cadastral data'})
        verification_service = VerificationService()
        violations = verification_service.cross_verify(detections, cadastral_buildings)
        
        # Save violations to database
        violation_records = []
        for viol in violations:
            # Find detection record
            det = viol['detection']
            detection_record = db.query(Detection).filter(
                Detection.area_id == area_id,
                Detection.bbox_coords == det['bbox_pixels']
            ).first()
            
            if detection_record:
                violation_record = Violation(
                    area_id=area_id,
                    detection_id=detection_record.id,
                    violation_type=viol['violation_type'],
                    severity=viol['severity'],
                    confidence_score=viol['confidence_score'],
                    shape_overlap_percent=viol.get('shape_overlap_percent'),
                    height_difference_m=viol.get('height_difference_m'),
                    boundary_extension_m2=viol.get('boundary_extension_m2'),
                    satellite_image_path=image_path,
                    notes=viol.get('details')
                )
                db.add(violation_record)
                violation_records.append(violation_record)
        
        db.commit()
        
        # Step 5: Generate reports (optional, can be done on-demand)
        self.update_state(state='PROGRESS', meta={'progress': 90, 'status': 'Finalizing results'})
        
        # Update area status
        area.status = 'completed'
        db.commit()
        
        # Return results
        return {
            'area_id': area_id,
            'detections_count': len(detections),
            'violations_count': len(violations),
            'status': 'completed'
        }
        
    except Exception as e:
        # Update area status to failed
        area = db.query(SelectedArea).filter(SelectedArea.id == area_id).first()
        if area:
            area.status = 'failed'
            db.commit()
        
        raise e


@celery_app.task
def generate_violation_report_task(violation_id: int):
    """
    Generate PDF report for a violation
    """
    db = SessionLocal()
    
    try:
        violation = db.query(Violation).filter(Violation.id == violation_id).first()
        if not violation:
            raise Exception(f"Violation {violation_id} not found")
        
        # Get area name
        area = db.query(SelectedArea).filter(SelectedArea.id == violation.area_id).first()
        area_name = area.name or f"Area {area.id}"
        
        # Generate report
        report_service = ReportService()
        
        # Prepare violation data
        violation_data = {
            'detection': {
                'bbox_pixels': violation.detection.bbox_coords,
                'centroid': to_shape(violation.detection.centroid),
                'estimated_height_m': violation.detection.estimated_height_m
            },
            'violation_type': violation.violation_type,
            'severity': violation.severity,
            'confidence_score': violation.confidence_score,
            'shape_overlap_percent': violation.shape_overlap_percent,
            'height_difference_m': violation.height_difference_m,
            'boundary_extension_m2': violation.boundary_extension_m2,
            'details': violation.notes or ''
        }
        
        report_path = report_service.generate_violation_report(
            violation_data,
            area_name,
            violation.satellite_image_path
        )
        
        # Save report record
        from ..models.models import Report
        report = Report(
            violation_id=violation_id,
            report_type='violation',
            file_path=report_path
        )
        db.add(report)
        db.commit()
        
        return {
            'violation_id': violation_id,
            'report_path': report_path
        }
        
    finally:
        db.close()
