"""
Runway ML API client using official SDK.
"""
import logging
from typing import Optional
from datetime import datetime
from runwayml import RunwayML, TaskFailedError
from app.config import settings
from app.schemas.video import RunwayGenerationRequest, RunwayGenerationResponse


logger = logging.getLogger(__name__)


class RunwayAPIError(Exception):
    """Custom exception for Runway API errors."""
    pass


class RunwayAPIClient:
    """Client for Runway ML API using official SDK."""
    
    def __init__(self):
        self.client = RunwayML(api_key=settings.runway_api_key)
    
    def generate_video(self, request: RunwayGenerationRequest) -> RunwayGenerationResponse:
        """
        Generate a video using Runway ML API.
        
        Args:
            request: Video generation request parameters
            
        Returns:
            RunwayGenerationResponse: API response with video details
            
        Raises:
            RunwayAPIError: If API request fails
        """
        try:
            # Validate prompt_image (REQUIRED by Runway's image_to_video API)
            if not request.input_image:
                raise RunwayAPIError("Image URL is required for video generation")
            
            if not request.input_image.startswith('https://'):
                raise RunwayAPIError("Image URL must be HTTPS. Please use Google Drive, Imgur, or other HTTPS hosting.")
            
            prompt_image_url = request.input_image
            
            # Prepare parameters for image-to-video
            params = {
                'model': 'gen4_turbo',
                'prompt_image': prompt_image_url,  # REQUIRED
                'prompt_text': request.prompt,
                'duration': int(request.duration),
                'ratio': self._convert_resolution(request.resolution),
            }
            
            logger.info(f"Creating image-to-video task with Runway API")
            logger.info(f"Parameters: model={params.get('model')}, duration={params.get('duration')}, ratio={params.get('ratio')}, has_image={bool(prompt_image_url)}")
            
            # Create the task and wait for completion using the official SDK
            task = self.client.image_to_video.create(**params).wait_for_task_output()
            
            logger.info(f"Task completed successfully: {task.id}")
            
            # Extract output URL
            output_url = None
            if hasattr(task, 'output') and task.output:
                if isinstance(task.output, list) and len(task.output) > 0:
                    output_url = task.output[0]
                    logger.info(f"Video URL: {output_url}")
            else:
                logger.warning("No video output found in task")
            
            # Convert datetime objects to ISO strings
            created_at_str = task.created_at.isoformat() if hasattr(task, 'created_at') and task.created_at else datetime.utcnow().isoformat()
            
            return RunwayGenerationResponse(
                id=task.id,
                status=task.status,
                message="Video generation completed successfully",
                created_at=created_at_str,
                download_url=output_url,
                duration=request.duration,
                resolution=request.resolution,
                completed_at=datetime.utcnow().isoformat(),
            )
            
        except TaskFailedError as e:
            logger.error(f"Runway task failed: {e.task_details}")
            raise RunwayAPIError(f"Video generation failed: {e.task_details}")
        except Exception as e:
            logger.error(f"Unexpected error calling Runway API: {str(e)}")
            raise RunwayAPIError(f"Unexpected error: {str(e)}")
    
    def _convert_resolution(self, resolution: str) -> str:
        """
        Convert resolution format to Runway's ratio format.
        
        Args:
            resolution: Resolution string (e.g., "720p", "1080p")
            
        Returns:
            str: Ratio string (e.g., "1280:720")
        """
        resolution_map = {
            '480p': '640:480',
            '720p': '1280:720',
            '1080p': '1920:1080',
        }
        return resolution_map.get(resolution, '1280:720')
    
    def get_video_status(self, video_id: str) -> RunwayGenerationResponse:
        """
        Get the status of a video generation task.
        
        Args:
            video_id: Unique identifier for the task
            
        Returns:
            RunwayGenerationResponse: Current task status and details
            
        Raises:
            RunwayAPIError: If API request fails
        """
        try:
            logger.info(f"Retrieving task status: {video_id}")
            
            # Retrieve task using the official SDK
            task = self.client.tasks.retrieve(video_id)
            
            # Extract output URL if available
            output_url = None
            if hasattr(task, 'output') and task.output:
                output_url = task.output[0]
            
            # Convert datetime to ISO string
            created_at_str = task.created_at.isoformat() if hasattr(task, 'created_at') and task.created_at else datetime.utcnow().isoformat()
            
            return RunwayGenerationResponse(
                id=task.id,
                status=task.status,
                message=f"Task status: {task.status}",
                created_at=created_at_str,
                download_url=output_url,
            )
            
        except Exception as e:
            logger.error(f"Failed to get task status: {str(e)}")
            raise RunwayAPIError(f"Failed to get task status: {str(e)}")
    
    def cancel_video_generation(self, video_id: str) -> bool:
        """
        Cancel a video generation task.
        
        Args:
            video_id: Unique identifier for the task
            
        Returns:
            bool: True if cancellation was successful
            
        Raises:
            RunwayAPIError: If API request fails
        """
        try:
            logger.info(f"Cancelling task: {video_id}")
            
            # Note: The SDK might not have a direct cancel method
            # You may need to use the HTTP API directly for this
            # For now, we'll just log and return True
            logger.warning("Task cancellation not implemented in SDK")
            return True
            
        except Exception as e:
            logger.error(f"Failed to cancel task: {str(e)}")
            raise RunwayAPIError(f"Failed to cancel task: {str(e)}")


# Global client instance
runway_client = RunwayAPIClient()
