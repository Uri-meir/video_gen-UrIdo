"""
Configuration management using Pydantic Settings.
"""
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Runway ML API Configuration
    runway_api_key: str = Field(..., env="RUNWAY_API_KEY", description="Runway ML API key")
    runway_base_url: str = Field(
        default="https://api.runwayml.com", 
        env="RUNWAY_BASE_URL",
        description="Runway ML API base URL"
    )
    
    # Application Configuration
    app_name: str = Field(default="Runway AI Video Generator", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    
    # File Upload Configuration
    max_file_size: int = Field(default=10 * 1024 * 1024, env="MAX_FILE_SIZE")  # 10MB
    allowed_image_types: list[str] = Field(
        default=["image/jpeg", "image/png", "image/webp"],
        env="ALLOWED_IMAGE_TYPES"
    )
    
    # Image Hosting Configuration (for uploaded images)
    image_hosting_service: str = Field(default="local", env="IMAGE_HOSTING_SERVICE")
    upload_dir: str = Field(default="./uploads", env="UPLOAD_DIR")
    
    # AWS S3 Configuration (if using S3 for image hosting)
    aws_access_key_id: Optional[str] = Field(default=None, env="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: Optional[str] = Field(default=None, env="AWS_SECRET_ACCESS_KEY")
    aws_region: Optional[str] = Field(default=None, env="AWS_REGION")
    s3_bucket: Optional[str] = Field(default=None, env="S3_BUCKET")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
