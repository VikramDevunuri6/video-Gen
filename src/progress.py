import time
import logging

logger = logging.getLogger(__name__)


class ProgressTracker:
    def __init__(self, total_videos):
        self.total_videos = total_videos
        self.current_video = 0
        self.start_time = None
        self.completed = []
        self.failed = []

    def start(self):
        self.start_time = time.time()

    def update(self, video_index=None):
        self.current_video += 1
        if video_index:
            self.completed.append(video_index)

        elapsed = time.time() - self.start_time if self.start_time else 0
        percentage = (self.current_video / self.total_videos) * 100

        if self.current_video > 0 and elapsed > 0:
            avg_time = elapsed / self.current_video
            remaining = avg_time * (self.total_videos - self.current_video)
        else:
            remaining = 0

        self.log_progress(percentage, remaining)

    def log_progress(self, percentage, estimated_time):
        hours = int(estimated_time // 3600)
        minutes = int((estimated_time % 3600) // 60)
        logger.info(
            f"Overall: {self.current_video}/{self.total_videos} videos "
            f"({percentage:.1f}%) - ETA: {hours}h {minutes}m"
        )

    def log_error(self, video_index, error_msg):
        self.failed.append(video_index)
        logger.error(f"Video {video_index:03d} failed: {error_msg}")

    def reset(self):
        self.current_video = 0
        self.start_time = None
        self.completed.clear()
        self.failed.clear()