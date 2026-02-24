"""
API routes for detection workflow
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from ...core.database import get_db
from ...models.models import SelectedArea, Detection, ProcessingTask
from ...models.schemas import (
    DetectionStartRequest,
    DetectionResponse,
    DetectionStatusResponse
)
# Import tasks
from ...tasks.tasks import process_area_detection

router = APIRouter(prefix="/api/detection", tags=["detection"])


@router.post("/start")
async def start_detection(
    request: DetectionStartRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Start detection process for a selected area
    """
    # Check if area exists
    area = db.query(SelectedArea).filter(SelectedArea.id == request.area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="Area not found")
    
    # Check if area is already being processed
    if area.status == "processing":
        raise HTTPException(status_code=400, detail="Area is already being processed")
    
    # Update area status
    area.status = "processing"
    db.commit()
    
    # Create processing task record
    import uuid
    task_id = str(uuid.uuid4())
    
    task = ProcessingTask(
        task_id=task_id,
        area_id=request.area_id,
        task_type="detection",
        status="pending"
    )
    db.add(task)
    db.commit()
    
    # Trigger Celery task for background processing
    result = process_area_detection.delay(request.area_id)
    
    return {
        "task_id": task_id,
        "area_id": request.area_id,
        "status": "started",
        "message": "Detection process started"
    }


@router.get("/status/{task_id}", response_model=DetectionStatusResponse)
async def get_detection_status(task_id: str, db: Session = Depends(get_db)):
    """
    Get status of a detection task
    """
    task = db.query(ProcessingTask).filter(ProcessingTask.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task


@router.get("/results/{area_id}", response_model=List[DetectionResponse])
async def get_detection_results(area_id: int, db: Session = Depends(get_db)):
    """
    Get detection results for an area
    """
    area = db.query(SelectedArea).filter(SelectedArea.id == area_id).first()
    if not area:
        raise HTTPException(status_code=404, detail="Area not found")
    
    detections = db.query(Detection).filter(Detection.area_id == area_id).all()
    return detections
