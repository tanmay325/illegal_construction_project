"""
Satellite Image Acquisition Service
Handles fetching satellite imagery from Google Earth Engine or sample images
"""
import os
from typing import Optional, Tuple
from shapely.geometry import Polygon
import numpy as np
from PIL import Image
import rasterio
from rasterio.transform import from_bounds

from ..core.config import settings


class ImageService:
    """Service for acquiring satellite images"""
    
    def __init__(self):
        self.sample_images_dir = settings.SAMPLE_IMAGES_DIR
        self.gee_api_key = settings.GOOGLE_EARTH_ENGINE_API_KEY
        
    def fetch_satellite_image(
        self,
        polygon: Polygon,
        resolution: str = "high"
    ) -> Tuple[str, dict]:
        """
        Fetch satellite image for the given polygon area
        
        Args:
            polygon: Shapely Polygon defining the area
            resolution: Image resolution (high, medium, low)
            
        Returns:
            Tuple of (image_path, metadata)
        """
        
        # TODO: Implement Google Earth Engine API integration
        # For now, use sample images
        
        if self.gee_api_key:
            # Google Earth Engine integration (commented for future use)
            """
            import ee
            
            # Initialize Earth Engine
            ee.Initialize()
            
            # Get bounds from polygon
            bounds = polygon.bounds  # (minx, miny, maxx, maxy)
            
            # Define region of interest
            roi = ee.Geometry.Rectangle([bounds[0], bounds[1], bounds[2], bounds[3]])
            
            # Get Sentinel-2 or Landsat imagery
            image_collection = ee.ImageCollection('COPERNICUS/S2_SR') \
                .filterBounds(roi) \
                .filterDate('2023-01-01', '2024-01-01') \
                .sort('CLOUDY_PIXEL_PERCENTAGE') \
                .first()
            
            # Select RGB bands
            rgb_image = image_collection.select(['B4', 'B3', 'B2'])
            
            # Export image
            url = rgb_image.getDownloadURL({
                'region': roi,
                'scale': 10 if resolution == 'high' else 30,
                'format': 'GEO_TIFF'
            })
            
            # Download and save image
            import requests
            response = requests.get(url)
            image_path = os.path.join(settings.UPLOAD_DIR, f'satellite_{area_id}.tif')
            with open(image_path, 'wb') as f:
                f.write(response.content)
            
            return image_path, {'source': 'google_earth_engine', 'resolution': resolution}
            """
            pass
        
        # Use sample image for development
        return self._get_sample_image(polygon)
    
    def _get_sample_image(self, polygon: Polygon) -> Tuple[str, dict]:
        """
        Get a sample satellite image for testing
        Creates a synthetic image if no sample exists
        """
        sample_files = [f for f in os.listdir(self.sample_images_dir) if f.endswith(('.jpg', '.png', '.tif'))]
        
        if sample_files:
            # Use existing sample image
            image_path = os.path.join(self.sample_images_dir, sample_files[0])
            metadata = {
                'source': 'sample_image',
                'resolution': 'medium',
                'note': 'Using sample image for development'
            }
            return image_path, metadata
        else:
            # Create synthetic satellite image
            image_path = self._create_synthetic_image(polygon)
            metadata = {
                'source': 'synthetic',
                'resolution': 'medium',
                'note': 'Synthetic image created for testing'
            }
            return image_path, metadata
    
    def _create_synthetic_image(self, polygon: Polygon) -> str:
        """
        Create a synthetic satellite-like image for testing
        """
        # Get bounds
        bounds = polygon.bounds  # (minx, miny, maxx, maxy)
        
        # Create image dimensions (1000x1000 pixels)
        width, height = 1000, 1000
        
        # Create synthetic RGB image (simulating urban area)
        # Base layer: greenish (vegetation)
        image_array = np.random.randint(100, 150, (height, width, 3), dtype=np.uint8)
        
        # Add some "buildings" (gray rectangles)
        num_buildings = np.random.randint(10, 30)
        for _ in range(num_buildings):
            x = np.random.randint(0, width - 100)
            y = np.random.randint(0, height - 100)
            w = np.random.randint(30, 100)
            h = np.random.randint(30, 100)
            
            # Gray color for buildings
            image_array[y:y+h, x:x+w] = [180, 180, 180]
        
        # Add some roads (dark lines)
        for _ in range(5):
            if np.random.random() > 0.5:
                # Horizontal road
                y = np.random.randint(0, height)
                image_array[y:y+10, :] = [60, 60, 60]
            else:
                # Vertical road
                x = np.random.randint(0, width)
                image_array[:, x:x+10] = [60, 60, 60]
        
        # Save as image
        image = Image.fromarray(image_array)
        image_path = os.path.join(self.sample_images_dir, 'synthetic_satellite.jpg')
        image.save(image_path)
        
        return image_path
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess satellite image for YOLOv8 detection
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Preprocessed image as numpy array
        """
        # Load image
        if image_path.endswith('.tif'):
            # GeoTIFF format
            with rasterio.open(image_path) as src:
                image = src.read([1, 2, 3])  # Read RGB bands
                image = np.transpose(image, (1, 2, 0))  # Convert to HWC format
        else:
            # Regular image format
            image = Image.open(image_path)
            image = np.array(image)
        
        # Ensure RGB format
        if len(image.shape) == 2:
            # Grayscale to RGB
            image = np.stack([image] * 3, axis=-1)
        
        return image
