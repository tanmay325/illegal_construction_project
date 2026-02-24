"""
Report Generation Service
Creates violation reports with visual evidence and geo-tagged information
"""
import os
from typing import Dict, Optional
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from shapely.geometry import Polygon

from ..core.config import settings


class ReportService:
    """Service for generating violation reports"""
    
    def __init__(self):
        self.reports_dir = settings.REPORTS_DIR
        os.makedirs(self.reports_dir, exist_ok=True)
        
    def generate_violation_report(
        self,
        violation: Dict,
        area_name: str,
        satellite_image_path: str
    ) -> str:
        """
        Generate comprehensive violation report with visual evidence
        
        Args:
            violation: Violation details
            area_name: Name of the area
            satellite_image_path: Path to satellite image
            
        Returns:
            Path to generated PDF report
        """
        # Generate overlay image
        overlay_path = self._create_overlay_image(
            satellite_image_path,
            violation
        )
        
        # Generate PDF report
        report_path = self._create_pdf_report(
            violation,
            area_name,
            overlay_path
        )
        
        return report_path
    
    def _create_overlay_image(
        self,
        satellite_image_path: str,
        violation: Dict
    ) -> str:
        """
        Create overlay image showing detected vs approved buildings
        """
        # Load satellite image
        img = Image.open(satellite_image_path)
        draw = ImageDraw.Draw(img, 'RGBA')
        
        # Get detection bbox
        detection = violation['detection']
        bbox = detection['bbox_pixels']
        
        # Draw detected building (red)
        draw.rectangle(
            [bbox['x1'], bbox['y1'], bbox['x2'], bbox['y2']],
            outline=(255, 0, 0, 255),
            width=3
        )
        
        # Draw label
        label = f"Detected: {violation['violation_type']}"
        draw.text(
            (bbox['x1'], bbox['y1'] - 20),
            label,
            fill=(255, 0, 0, 255)
        )
        
        # If there's a matched cadastral building, draw it (green)
        if violation.get('matched_cadastral'):
            # This would require converting GPS coordinates back to pixels
            # For now, we'll skip this in the overlay
            pass
        
        # Save overlay image
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        overlay_path = os.path.join(
            self.reports_dir,
            f'overlay_{timestamp}.jpg'
        )
        img.save(overlay_path)
        
        return overlay_path
    
    def _create_pdf_report(
        self,
        violation: Dict,
        area_name: str,
        overlay_image_path: str
    ) -> str:
        """
        Create PDF report with violation details
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = os.path.join(
            self.reports_dir,
            f'violation_report_{timestamp}.pdf'
        )
        
        # Create PDF
        c = canvas.Canvas(report_path, pagesize=A4)
        width, height = A4
        
        # Title
        c.setFont("Helvetica-Bold", 20)
        c.drawString(50, height - 50, "Illegal Construction Violation Report")
        
        # Report metadata
        c.setFont("Helvetica", 12)
        y_pos = height - 100
        
        c.drawString(50, y_pos, f"Area: {area_name}")
        y_pos -= 20
        c.drawString(50, y_pos, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        y_pos -= 20
        c.drawString(50, y_pos, f"Violation Type: {violation['violation_type']}")
        y_pos -= 20
        c.drawString(50, y_pos, f"Severity: {violation['severity']}")
        y_pos -= 20
        c.drawString(50, y_pos, f"Confidence: {violation['confidence_score']:.2%}")
        y_pos -= 40
        
        # Violation details
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_pos, "Violation Details:")
        y_pos -= 25
        
        c.setFont("Helvetica", 11)
        c.drawString(50, y_pos, violation.get('details', 'No additional details'))
        y_pos -= 30
        
        # Measurements
        if violation.get('shape_overlap_percent'):
            c.drawString(50, y_pos, f"Shape Overlap: {violation['shape_overlap_percent']:.1f}%")
            y_pos -= 20
        
        if violation.get('height_difference_m'):
            c.drawString(50, y_pos, f"Height Difference: {violation['height_difference_m']:.1f}m")
            y_pos -= 20
        
        if violation.get('boundary_extension_m2'):
            c.drawString(50, y_pos, f"Boundary Extension: {violation['boundary_extension_m2']:.1f}m²")
            y_pos -= 30
        
        # GPS Coordinates
        detection = violation['detection']
        centroid = detection['centroid']
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y_pos, "GPS Coordinates:")
        y_pos -= 20
        c.setFont("Helvetica", 11)
        c.drawString(50, y_pos, f"Latitude: {centroid.y:.6f}")
        y_pos -= 20
        c.drawString(50, y_pos, f"Longitude: {centroid.x:.6f}")
        y_pos -= 40
        
        # Add overlay image
        if os.path.exists(overlay_image_path):
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y_pos, "Visual Evidence:")
            y_pos -= 20
            
            # Insert image
            try:
                c.drawImage(
                    overlay_image_path,
                    50, y_pos - 300,
                    width=500,
                    height=300,
                    preserveAspectRatio=True
                )
            except Exception as e:
                c.drawString(50, y_pos, f"Error loading image: {str(e)}")
        
        # Save PDF
        c.save()
        
        return report_path
