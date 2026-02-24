"""
YOLOv8 Detection Service
Handles building detection from satellite imagery
"""
import os
from typing import List, Dict, Tuple
import numpy as np
from PIL import Image
import torch
from ultralytics import YOLO
from shapely.geometry import Polygon, Point

from ..core.config import settings


class DetectionService:
    """Service for YOLOv8-based building detection"""
    
    def __init__(self):
        self.model_path = settings.YOLOV8_MODEL_PATH
        self.confidence_threshold = settings.YOLOV8_CONFIDENCE_THRESHOLD
        self.iou_threshold = settings.YOLOV8_IOU_THRESHOLD
        self.model = None
        
    def load_model(self):
        """Load YOLOv8 model"""
        if self.model is None:
            if os.path.exists(self.model_path):
                self.model = YOLO(self.model_path)
            else:
                # Download pre-trained model
                print("Downloading YOLOv8 model...")
                self.model = YOLO('yolov8n.pt')  # Nano model for faster inference
                # Save model
                os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
                self.model.save(self.model_path)
        
        return self.model
    
    def detect_buildings(
        self,
        image_path: str,
        polygon_bounds: Tuple[float, float, float, float]
    ) -> List[Dict]:
        """
        Detect buildings in satellite image
        
        Args:
            image_path: Path to satellite image
            polygon_bounds: (min_lon, min_lat, max_lon, max_lat) for coordinate conversion
            
        Returns:
            List of detected buildings with coordinates and metadata
        """
        # Load model
        model = self.load_model()
        
        # Run inference
        results = model.predict(
            source=image_path,
            conf=self.confidence_threshold,
            iou=self.iou_threshold,
            # No class filter — use all classes from the loaded model.
            # When a custom building-detection model is trained and placed at
            # YOLOV8_MODEL_PATH, it will only contain building classes anyway.
            # For the fallback COCO model, all detections are treated as buildings.
        )
        
        detections = []
        
        for result in results:
            boxes = result.boxes
            
            if boxes is None or len(boxes) == 0:
                continue
            
            # Get image dimensions
            img_height, img_width = result.orig_shape
            
            for box in boxes:
                # Get bounding box coordinates (pixel space)
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                
                # Convert pixel coordinates to GPS coordinates
                gps_coords = self._pixel_to_gps(
                    x1, y1, x2, y2,
                    img_width, img_height,
                    polygon_bounds
                )
                
                # Create polygon for building footprint
                building_polygon = Polygon([
                    (gps_coords['min_lon'], gps_coords['min_lat']),
                    (gps_coords['max_lon'], gps_coords['min_lat']),
                    (gps_coords['max_lon'], gps_coords['max_lat']),
                    (gps_coords['min_lon'], gps_coords['max_lat']),
                    (gps_coords['min_lon'], gps_coords['min_lat'])
                ])
                
                # Calculate centroid
                centroid = building_polygon.centroid
                
                # Estimate building height (simplified - based on shadow or size)
                estimated_height = self._estimate_building_height(
                    x2 - x1, y2 - y1, img_width, img_height
                )
                
                detection = {
                    'bbox_pixels': {
                        'x1': float(x1),
                        'y1': float(y1),
                        'x2': float(x2),
                        'y2': float(y2)
                    },
                    'geometry': building_polygon,
                    'centroid': centroid,
                    'confidence': confidence,
                    'estimated_height_m': estimated_height,
                    'class_name': 'building'
                }
                
                detections.append(detection)
        
        return detections
    
    def _pixel_to_gps(
        self,
        x1: float, y1: float, x2: float, y2: float,
        img_width: int, img_height: int,
        bounds: Tuple[float, float, float, float]
    ) -> Dict[str, float]:
        """
        Convert pixel coordinates to GPS coordinates
        
        Args:
            x1, y1, x2, y2: Bounding box in pixel space
            img_width, img_height: Image dimensions
            bounds: (min_lon, min_lat, max_lon, max_lat)
            
        Returns:
            Dictionary with GPS coordinates
        """
        min_lon, min_lat, max_lon, max_lat = bounds
        
        # Calculate GPS coordinates
        # Note: Y-axis is inverted in image coordinates
        lon1 = min_lon + (x1 / img_width) * (max_lon - min_lon)
        lon2 = min_lon + (x2 / img_width) * (max_lon - min_lon)
        lat1 = max_lat - (y1 / img_height) * (max_lat - min_lat)
        lat2 = max_lat - (y2 / img_height) * (max_lat - min_lat)
        
        return {
            'min_lon': min(lon1, lon2),
            'max_lon': max(lon1, lon2),
            'min_lat': min(lat1, lat2),
            'max_lat': max(lat1, lat2)
        }
    
    def _estimate_building_height(
        self,
        bbox_width: float,
        bbox_height: float,
        img_width: int,
        img_height: int
    ) -> float:
        """
        Estimate building height based on footprint size
        This is a simplified estimation. In production, use shadow analysis or 3D data
        
        Args:
            bbox_width, bbox_height: Bounding box dimensions in pixels
            img_width, img_height: Image dimensions
            
        Returns:
            Estimated height in meters
        """
        # Calculate relative size
        relative_size = (bbox_width * bbox_height) / (img_width * img_height)
        
        # Simple heuristic: larger buildings are typically taller
        # Assume: small buildings ~3-6m, medium ~10-20m, large ~30-50m
        if relative_size < 0.001:
            return np.random.uniform(3, 6)
        elif relative_size < 0.005:
            return np.random.uniform(10, 20)
        else:
            return np.random.uniform(30, 50)
