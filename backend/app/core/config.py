"""
Configuration management using Pydantic Settings
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/illegal_construction_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # API Keys (for future use)
    GOOGLE_EARTH_ENGINE_API_KEY: str = ""
    CADASTRAL_MAP_API_KEY: str = ""
    CADASTRAL_MAP_API_URL: str = ""
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"
    
    # YOLOv8 Model Settings
    YOLOV8_MODEL_PATH: str = "./models/yolov8n.pt"
    YOLOV8_CONFIDENCE_THRESHOLD: float = 0.5
    YOLOV8_IOU_THRESHOLD: float = 0.45
    
    # File Storage
    UPLOAD_DIR: str = "./data/uploads"
    SAMPLE_IMAGES_DIR: str = "./data/sample_images"
    REPORTS_DIR: str = "./data/reports"
    
    # Detection Settings
    MAX_AREA_SIZE_KM2: float = 10.0
    DEFAULT_IMAGE_RESOLUTION: str = "high"
    SHAPE_OVERLAP_THRESHOLD: float = 0.8  # 80% overlap required
    HEIGHT_TOLERANCE_PERCENT: float = 10.0  # 10% height tolerance
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Environment
    ENVIRONMENT: str = "development"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

# Create necessary directories
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.SAMPLE_IMAGES_DIR, exist_ok=True)
os.makedirs(settings.REPORTS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(settings.YOLOV8_MODEL_PATH), exist_ok=True)
