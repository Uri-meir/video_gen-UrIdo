"""
Pydantic schemas for video generation requests and responses.
"""
from typing import Optional, List
from pydantic import BaseModel, Field, validator
from enum import Enum


class Resolution(str, Enum):
    """Supported video resolutions."""
    SD_480P = "480p"
    HD_720P = "720p"
    FHD_1080P = "1080p"


class Motion(str, Enum):
    """Supported motion styles."""
    SLOW = "slow"
    NORMAL = "normal"
    DYNAMIC = "dynamic"


class VideoGenerationRequest(BaseModel):
    """Request model for video generation."""
    prompt: str = Field(..., min_length=1, max_length=1000, description="Natural language description of the video")
    duration: float = Field(default=4.0, ge=1.0, le=10.0, description="Video duration in seconds")
    resolution: Resolution = Field(default=Resolution.HD_720P, description="Video resolution")
    motion: Motion = Field(default=Motion.NORMAL, description="Motion style")
    
    @validator('prompt')
    def validate_prompt(cls, v):
        if not v.strip():
            raise ValueError("Prompt cannot be empty")
        return v.strip()


class VideoGenerationResponse(BaseModel):
    """Response model for video generation."""
    video_id: str = Field(..., description="Unique identifier for the generated video")
    status: str = Field(..., description="Current status of the video generation")
    message: str = Field(..., description="Human-readable status message")
    estimated_completion_time: Optional[int] = Field(None, description="Estimated completion time in seconds")
    created_at: str = Field(..., description="ISO timestamp when the generation was started")


class VideoStatusResponse(BaseModel):
    """Response model for video status check."""
    video_id: str = Field(..., description="Unique identifier for the video")
    status: str = Field(..., description="Current status of the video")
    progress: Optional[float] = Field(None, ge=0.0, le=100.0, description="Generation progress percentage")
    download_url: Optional[str] = Field(None, description="URL to download the completed video")
    thumbnail_url: Optional[str] = Field(None, description="URL to the video thumbnail")
    duration: Optional[float] = Field(None, description="Actual video duration in seconds")
    resolution: Optional[str] = Field(None, description="Actual video resolution")
    created_at: str = Field(..., description="ISO timestamp when the generation was started")
    completed_at: Optional[str] = Field(None, description="ISO timestamp when the generation completed")
    error_message: Optional[str] = Field(None, description="Error message if generation failed")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[dict] = Field(None, description="Additional error details")


class RunwayGenerationRequest(BaseModel):
    """Internal model for Runway API request."""
    prompt: str
    input_image: Optional[str] = None
    reference_image: Optional[str] = None
    duration: float = 4.0
    resolution: str = "720p"
    motion: str = "normal"


class RunwayGenerationResponse(BaseModel):
    """Internal model for Runway API response."""
    id: str
    status: str
    message: Optional[str] = None
    estimated_completion_time: Optional[int] = None
    created_at: str
    download_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    duration: Optional[float] = None
    resolution: Optional[str] = None
    completed_at: Optional[str] = None
    error: Optional[str] = None
