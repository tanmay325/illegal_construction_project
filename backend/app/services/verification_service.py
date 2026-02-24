"""
Cross-Verification Service
Compares detected buildings with cadastral data to identify violations
"""
from typing import List, Dict, Tuple, Optional
from shapely.geometry import Polygon
from shapely.ops import unary_union
import numpy as np

from ..core.config import settings


class VerificationService:
    """Service for cross-verifying detections with cadastral data"""
    
    def __init__(self):
        self.shape_overlap_threshold = settings.SHAPE_OVERLAP_THRESHOLD
        self.height_tolerance_percent = settings.HEIGHT_TOLERANCE_PERCENT
        
    def cross_verify(
        self,
        detections: List[Dict],
        cadastral_buildings: List[Dict]
    ) -> List[Dict]:
        """
        Cross-verify detected buildings with cadastral data
        
        Args:
            detections: List of YOLOv8 detections
            cadastral_buildings: List of approved buildings from cadastral data
            
        Returns:
            List of violations with mismatch details
        """
        violations = []
        
        for detection in detections:
            detected_polygon = detection['geometry']
            detected_centroid = detection['centroid']
            detected_height = detection.get('estimated_height_m', 0)
            
            # Find matching cadastral building
            match_result = self._find_matching_cadastral(
                detected_polygon,
                detected_centroid,
                detected_height,
                cadastral_buildings
            )
            
            if match_result['violation_type']:
                # Violation detected
                violation = {
                    'detection': detection,
                    'violation_type': match_result['violation_type'],
                    'severity': match_result['severity'],
                    'confidence_score': match_result['confidence_score'],
                    'shape_overlap_percent': match_result.get('shape_overlap_percent'),
                    'height_difference_m': match_result.get('height_difference_m'),
                    'boundary_extension_m2': match_result.get('boundary_extension_m2'),
                    'matched_cadastral': match_result.get('matched_cadastral'),
                    'details': match_result.get('details', '')
                }
                violations.append(violation)
        
        return violations
    
    def _find_matching_cadastral(
        self,
        detected_polygon: Polygon,
        detected_centroid,
        detected_height: float,
        cadastral_buildings: List[Dict]
    ) -> Dict:
        """
        Find matching cadastral building and check for violations
        
        Returns:
            Dictionary with violation details or None if no violation
        """
        best_match = None
        best_overlap = 0
        
        # Find cadastral building with highest overlap
        for cadastral in cadastral_buildings:
            cadastral_polygon = cadastral['geometry']
            
            # Check if polygons intersect
            if detected_polygon.intersects(cadastral_polygon):
                # Calculate overlap percentage
                intersection = detected_polygon.intersection(cadastral_polygon)
                overlap_percent = (intersection.area / detected_polygon.area) * 100
                
                if overlap_percent > best_overlap:
                    best_overlap = overlap_percent
                    best_match = cadastral
        
        # No cadastral match found
        if best_match is None:
            return {
                'violation_type': 'no_cadastral_match',
                'severity': 'high',
                'confidence_score': 0.9,
                'details': 'Building detected but no approved cadastral record exists at this location',
                'matched_cadastral': None
            }
        
        # Check for violations with matched cadastral building
        violations = []
        
        # 1. Shape Mismatch Check
        if best_overlap < (self.shape_overlap_threshold * 100):
            shape_violation = {
                'type': 'shape_mismatch',
                'shape_overlap_percent': best_overlap,
                'details': f'Building shape differs significantly from approved plan (overlap: {best_overlap:.1f}%)'
            }
            violations.append(shape_violation)
        
        # 2. Height Violation Check
        approved_height = best_match.get('approved_height_m')
        if approved_height and detected_height:
            height_diff = detected_height - approved_height
            tolerance = (self.height_tolerance_percent / 100) * approved_height
            
            if height_diff > tolerance:
                height_violation = {
                    'type': 'height_violation',
                    'height_difference_m': height_diff,
                    'details': f'Building height ({detected_height:.1f}m) exceeds approved height ({approved_height:.1f}m) by {height_diff:.1f}m'
                }
                violations.append(height_violation)
        
        # 3. Boundary Violation Check
        cadastral_polygon = best_match['geometry']
        if not detected_polygon.within(cadastral_polygon):
            # Building extends beyond approved plot
            extension = detected_polygon.difference(cadastral_polygon)
            extension_area = extension.area * 111 * 111 * 1000000  # Convert to m² (approximate)
            
            boundary_violation = {
                'type': 'boundary_violation',
                'boundary_extension_m2': extension_area,
                'details': f'Building extends beyond approved plot boundary by {extension_area:.1f}m²'
            }
            violations.append(boundary_violation)
        
        # Return most severe violation
        if violations:
            primary_violation = violations[0]  # Take first violation as primary
            
            # Determine severity
            severity = 'medium'
            if primary_violation['type'] == 'no_cadastral_match':
                severity = 'high'
            elif primary_violation['type'] == 'height_violation':
                if primary_violation.get('height_difference_m', 0) > 10:
                    severity = 'high'
            elif primary_violation['type'] == 'boundary_violation':
                if primary_violation.get('boundary_extension_m2', 0) > 100:
                    severity = 'high'
            
            return {
                'violation_type': primary_violation['type'],
                'severity': severity,
                'confidence_score': 0.8,
                'shape_overlap_percent': best_overlap,
                'height_difference_m': primary_violation.get('height_difference_m'),
                'boundary_extension_m2': primary_violation.get('boundary_extension_m2'),
                'matched_cadastral': best_match,
                'details': primary_violation['details']
            }
        
        # No violations found
        return {
            'violation_type': None,
            'severity': None,
            'confidence_score': None,
            'matched_cadastral': best_match
        }
    
    def calculate_overlap_percentage(
        self,
        polygon1: Polygon,
        polygon2: Polygon
    ) -> float:
        """
        Calculate overlap percentage between two polygons
        
        Returns:
            Overlap percentage (0-100)
        """
        if not polygon1.intersects(polygon2):
            return 0.0
        
        intersection = polygon1.intersection(polygon2)
        overlap_percent = (intersection.area / polygon1.area) * 100
        
        return overlap_percent
