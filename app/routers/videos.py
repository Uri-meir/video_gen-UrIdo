"""
Video generation and status endpoints.
"""
import logging
from fastapi import APIRouter, HTTPException, status, Form
from app.services.runway_client import RunwayAPIError
from app.schemas.video import (
    VideoGenerationRequest,
    VideoGenerationResponse,
    VideoStatusResponse,
    ErrorResponse,
    RunwayGenerationRequest,
    Resolution,
    Motion
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/videos", tags=["Runway Video Generation"])


@router.post(
    "/generate",
    response_model=VideoGenerationResponse,
    summary="Generate a video using Runway ML",
    description="Submit a prompt and optional images to generate a video using Runway ML's Gen-3 or Gen-4 API."
)
async def generate_video(
    prompt: str = Form(..., description="Natural language description of the video"),
    image_url: str = Form(..., description="HTTPS URL of your image (Google Drive/Imgur link)"),
    duration: float = Form(default=4.0, ge=1.0, le=10.0, description="Video duration in seconds"),
    resolution: Resolution = Form(default=Resolution.HD_720P, description="Video resolution"),
    motion: Motion = Form(default=Motion.NORMAL, description="Motion style")
):
    """
    Generate a video using Runway ML API.
    
    This endpoint accepts a text prompt and an HTTPS image URL to generate a video.
    """
    try:
        # Validate prompt
        if not prompt or not prompt.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Prompt is required and cannot be empty"
            )
        
        # Validate and use the HTTPS URL
        if not image_url or not image_url.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image URL is required"
            )
        
        if not image_url.startswith('https://'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image URL must be HTTPS (not HTTP). Please use Google Drive, Imgur, or Dropbox."
            )
        
        input_image_url = image_url.strip()
        logger.info(f"Using HTTPS image URL: {input_image_url}")
        
        # Create Runway API request
        runway_request = RunwayGenerationRequest(
            prompt=prompt.strip(),
            input_image=input_image_url,
            reference_image=None,  # Not using reference image currently
            duration=duration,
            resolution=resolution.value,
            motion=motion.value
        )
        
        # Call Runway API
        try:
            from app.services.runway_client import runway_client as client
            runway_response = client.generate_video(runway_request)
            
            # Convert to our response format
            return VideoGenerationResponse(
                video_id=runway_response.id,
                status=runway_response.status,
                message=runway_response.message or "Video generation started",
                estimated_completion_time=runway_response.estimated_completion_time,
                created_at=runway_response.created_at
            )
            
        except RunwayAPIError as e:
            logger.error(f"Runway API error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Runway ML API error: {str(e)}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in video generation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during video generation"
        )


@router.get(
    "/{video_id}/status",
    response_model=VideoStatusResponse,
    summary="Get video generation status",
    description="Check the current status of a video generation request."
)
async def get_video_status(
    video_id: str
):
    """
    Get the status of a video generation.
    
    This endpoint allows you to poll the status of a video generation request
    and get the download URL when the video is ready.
    """
    try:
        # Validate video ID
        if not video_id or not video_id.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Video ID is required"
            )
        
        # Get status from Runway API
        try:
            from app.services.runway_client import runway_client as client
            runway_response = client.get_video_status(video_id.strip())
            
            # Convert to our response format
            return VideoStatusResponse(
                video_id=runway_response.id,
                status=runway_response.status,
                progress=None,  # Runway API doesn't provide progress percentage
                download_url=runway_response.download_url,
                thumbnail_url=runway_response.thumbnail_url,
                duration=runway_response.duration,
                resolution=runway_response.resolution,
                created_at=runway_response.created_at,
                completed_at=runway_response.completed_at,
                error_message=runway_response.error
            )
            
        except RunwayAPIError as e:
            if "not found" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Video with ID {video_id} not found"
                )
            else:
                logger.error(f"Runway API error: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"Runway ML API error: {str(e)}"
                )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting video status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while checking video status"
        )


@router.delete(
    "/{video_id}",
    summary="Cancel video generation",
    description="Cancel a video generation request if it's still in progress."
)
async def cancel_video_generation(
    video_id: str
):
    """
    Cancel a video generation request.
    
    This endpoint allows you to cancel a video generation request
    if it's still in progress.
    """
    try:
        # Validate video ID
        if not video_id or not video_id.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Video ID is required"
            )
        
        # Cancel generation via Runway API
        try:
            from app.services.runway_client import runway_client as client
            success = client.cancel_video_generation(video_id.strip())
            
            if success:
                return {"message": f"Video generation {video_id} cancelled successfully"}
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to cancel video generation"
                )
                
        except RunwayAPIError as e:
            if "not found" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Video with ID {video_id} not found"
                )
            else:
                logger.error(f"Runway API error: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"Runway ML API error: {str(e)}"
                )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error cancelling video generation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while cancelling video generation"
        )


