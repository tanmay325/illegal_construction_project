"""
API routes for violations
"""
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
import os

from ...core.database import get_db
from ...models.models import Violation, Report
from ...models.schemas import ViolationResponse, ViolationListResponse, ReportResponse
from ...tasks.tasks import generate_violation_report_task


class UpdateStatusRequest(BaseModel):
    """Request body for updating violation status"""
    status: str
    notes: Optional[str] = None


router = APIRouter(prefix="/api/violations", tags=["violations"])


@router.get("/", response_model=ViolationListResponse)
async def list_violations(
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List all violations with optional filters
    """
    query = db.query(Violation)
    
    # Apply filters
    if status:
        query = query.filter(Violation.status == status)
    if severity:
        query = query.filter(Violation.severity == severity)
    
    # Get total count
    total = query.count()
    
    # Get paginated results
    violations = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "violations": violations,
        "page": skip // limit + 1,
        "page_size": limit
    }


@router.get("/{violation_id}", response_model=ViolationResponse)
async def get_violation(violation_id: int, db: Session = Depends(get_db)):
    """
    Get violation details by ID
    """
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    return violation


@router.patch("/{violation_id}/status")
async def update_violation_status(
    violation_id: int,
    body: UpdateStatusRequest,
    db: Session = Depends(get_db)
):
    """
    Update violation status (verify, mark as false positive, etc.)
    Accepts JSON body: { "status": "...", "notes": "..." }
    """
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    violation.status = body.status
    if body.notes:
        violation.notes = body.notes
    
    db.commit()
    db.refresh(violation)
    
    return violation


@router.get("/report/{violation_id}")
async def get_violation_report(violation_id: int, db: Session = Depends(get_db)):
    """
    Get or generate violation report
    """
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    # Check if report already exists
    report = db.query(Report).filter(Report.violation_id == violation_id).first()
    
    if not report:
        # Trigger report generation via Celery task
        task = generate_violation_report_task.delay(violation_id)
        return {
            "violation_id": violation_id,
            "status": "generating",
            "task_id": task.id,
            "message": "Report generation started. Poll this endpoint again shortly."
        }
    
    # If file exists on disk, return it as a download; otherwise return metadata
    if report.file_path and os.path.exists(report.file_path):
        return FileResponse(
            path=report.file_path,
            media_type="application/pdf",
            filename=f"violation_report_{violation_id}.pdf"
        )
    
    return {
        "violation_id": violation_id,
        "report_id": report.id,
        "file_path": report.file_path,
        "generated_at": report.generated_at
    }


@router.delete("/{violation_id}")
async def delete_violation(violation_id: int, db: Session = Depends(get_db)):
    """
    Delete a violation
    """
    violation = db.query(Violation).filter(Violation.id == violation_id).first()
    if not violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    db.delete(violation)
    db.commit()
    
    return {"message": "Violation deleted successfully"}
