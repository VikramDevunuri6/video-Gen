# Configuration settings for the video generation process

VIDEO_COUNT = 100
VIDEO_LENGTH = 3600  # in seconds (1 hour)
RESOLUTION = (3840, 2160)  # 4K resolution
FRAME_RATE = 30  # frames per second
OUTPUT_DIRECTORY = 'videos'
LOG_DIRECTORY = 'logs'
PATTERNS = [
    'perlin_noise',
    'fractals',
    'color_waves',
    'particle_system',
    'gradients'
]
USE_MULTITHREADING = True  # Set to True to enable multithreading for performance
SEED_RANGE = 10000  # Range for random seed generation
ERROR_LOG_FILE = 'logs/error.log'  # File to log errors during video generation
PROGRESS_LOG_FILE = 'logs/progress.log'  # File to log progress of video generation