"""
Cadastral Data Service
Handles fetching and managing approved building data from cadastral maps
"""
import os
import json
from typing import List, Dict, Optional
from shapely.geometry import Polygon, shape
import geopandas as gpd
from datetime import datetime

from ..core.config import settings


class CadastralService:
    """Service for managing cadastral/approved building data"""
    
    def __init__(self):
        self.api_key = settings.CADASTRAL_MAP_API_KEY
        self.api_url = settings.CADASTRAL_MAP_API_URL
        
    def fetch_cadastral_data(
        self,
        polygon: Polygon
    ) -> List[Dict]:
        """
        Fetch cadastral data for the given area
        
        Args:
            polygon: Shapely Polygon defining the area
            
        Returns:
            List of approved buildings with metadata
        """
        
        # TODO: Implement Cadastral Map API integration
        if self.api_key and self.api_url:
            # Cadastral API integration (commented for future use)
            """
            import requests
            
            # Prepare request
            bounds = polygon.bounds  # (minx, miny, maxx, maxy)
            
            params = {
                'bbox': f'{bounds[0]},{bounds[1]},{bounds[2]},{bounds[3]}',
                'api_key': self.api_key,
                'format': 'geojson'
            }
            
            # Make API request
            response = requests.get(
                f'{self.api_url}/buildings',
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_cadastral_response(data)
            else:
                raise Exception(f'Cadastral API error: {response.status_code}')
            """
            pass
        
        # Use mock data for development
        return self._generate_mock_cadastral_data(polygon)
    
    def _generate_mock_cadastral_data(self, polygon: Polygon) -> List[Dict]:
        """
        Generate mock cadastral data for testing
        Creates sample approved buildings within the polygon
        """
        bounds = polygon.bounds  # (minx, miny, maxx, maxy)
        min_lon, min_lat, max_lon, max_lat = bounds
        
        # Generate 5-15 mock approved buildings
        import numpy as np
        num_buildings = np.random.randint(5, 15)
        
        buildings = []
        
        for i in range(num_buildings):
            # Random location within bounds
            center_lon = np.random.uniform(min_lon, max_lon)
            center_lat = np.random.uniform(min_lat, max_lat)
            
            # Random building size (in degrees, roughly 10-50 meters)
            width = np.random.uniform(0.0001, 0.0005)
            height = np.random.uniform(0.0001, 0.0005)
            
            # Create building polygon
            building_polygon = Polygon([
                (center_lon - width/2, center_lat - height/2),
                (center_lon + width/2, center_lat - height/2),
                (center_lon + width/2, center_lat + height/2),
                (center_lon - width/2, center_lat + height/2),
                (center_lon - width/2, center_lat - height/2)
            ])
            
            # Random approved height
            approved_height = np.random.choice([6, 9, 12, 15, 18, 24, 30])
            
            # Random building type
            building_type = np.random.choice([
                'residential',
                'commercial',
                'industrial',
                'mixed_use'
            ])
            
            building = {
                'cadastral_id': f'CAD-{i+1:04d}',
                'geometry': building_polygon,
                'building_geometry': building_polygon,
                'approved_height_m': float(approved_height),
                'building_type': building_type,
                'approval_date': datetime(2020 + np.random.randint(0, 4), 
                                        np.random.randint(1, 13), 
                                        np.random.randint(1, 28)),
                'owner_name': f'Owner {i+1}',
                'plot_number': f'PLOT-{i+1:04d}',
                'zone_type': np.random.choice(['residential', 'commercial', 'industrial']),
                'metadata': {
                    'source': 'mock_data',
                    'note': 'Generated for testing'
                }
            }
            
            buildings.append(building)
        
        return buildings
    
    def load_cadastral_from_file(self, file_path: str) -> List[Dict]:
        """
        Load cadastral data from GeoJSON or Shapefile
        
        Args:
            file_path: Path to GeoJSON or Shapefile
            
        Returns:
            List of approved buildings
        """
        if file_path.endswith('.geojson') or file_path.endswith('.json'):
            # Load GeoJSON
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            buildings = []
            for feature in data['features']:
                geom = shape(feature['geometry'])
                props = feature['properties']
                
                building = {
                    'cadastral_id': props.get('cadastral_id', 'UNKNOWN'),
                    'geometry': geom,
                    'building_geometry': geom,
                    'approved_height_m': props.get('approved_height_m'),
                    'building_type': props.get('building_type'),
                    'approval_date': props.get('approval_date'),
                    'owner_name': props.get('owner_name'),
                    'plot_number': props.get('plot_number'),
                    'zone_type': props.get('zone_type'),
                    'metadata': props
                }
                buildings.append(building)
            
            return buildings
        
        elif file_path.endswith('.shp'):
            # Load Shapefile
            gdf = gpd.read_file(file_path)
            
            buildings = []
            for idx, row in gdf.iterrows():
                building = {
                    'cadastral_id': row.get('cadastral_id', f'CAD-{idx}'),
                    'geometry': row['geometry'],
                    'building_geometry': row['geometry'],
                    'approved_height_m': row.get('height'),
                    'building_type': row.get('type'),
                    'approval_date': row.get('approval_date'),
                    'owner_name': row.get('owner'),
                    'plot_number': row.get('plot_num'),
                    'zone_type': row.get('zone'),
                    'metadata': row.to_dict()
                }
                buildings.append(building)
            
            return buildings
        
        else:
            raise ValueError(f"Unsupported file format: {file_path}")
    
    def _parse_cadastral_response(self, data: Dict) -> List[Dict]:
        """
        Parse cadastral API response
        
        Args:
            data: API response data (GeoJSON format)
            
        Returns:
            List of approved buildings
        """
        buildings = []
        
        for feature in data.get('features', []):
            geom = shape(feature['geometry'])
            props = feature['properties']
            
            building = {
                'cadastral_id': props.get('id', props.get('cadastral_id')),
                'geometry': geom,
                'building_geometry': geom,
                'approved_height_m': props.get('height', props.get('approved_height')),
                'building_type': props.get('type', props.get('building_type')),
                'approval_date': props.get('approval_date'),
                'owner_name': props.get('owner'),
                'plot_number': props.get('plot_number'),
                'zone_type': props.get('zone'),
                'metadata': props
            }
            buildings.append(building)
        
        return buildings
