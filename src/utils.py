import os
import random
import logging

logger = logging.getLogger(__name__)


def generate_random_seed():
    return random.randint(0, 2**32 - 1)


def handle_error(e):
    logger.error(f"An error occurred: {str(e)}", exc_info=True)


def resume_video_generation(video_index, output_dir="videos"):
    """Check if a video has already been generated."""
    output_path = os.path.join(output_dir, f"video_{video_index:03d}.mp4")
    if os.path.exists(output_path):
        size = os.path.getsize(output_path)
        if size > 1024 * 1024:  # >1MB likely means completed
            return True
    return False