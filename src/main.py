# main.py

import argparse
import os
import sys
import logging
import time
from multiprocessing import Pool, cpu_count

# Add project root to sys.path so config can be imported
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from generator import VideoGenerator
from progress import ProgressTracker
from config.settings import (
    OUTPUT_DIRECTORY, VIDEO_COUNT, VIDEO_LENGTH,
    RESOLUTION, FRAME_RATE, ERROR_LOG_FILE, PROGRESS_LOG_FILE,
    USE_MULTITHREADING
)
from utils import resume_video_generation

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(PROGRESS_LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def generate_single_video(args):
    """Worker function for generating a single video."""
    video_index, total_videos, output_dir, duration, resolution, fps = args

    output_path = os.path.join(output_dir, f"video_{video_index:03d}.mp4")

    # Skip if already completed (resume support)
    if os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        if file_size > 1024 * 1024:  # >1MB means likely completed
            logger.info(f"Video {video_index:03d} already exists ({file_size / (1024*1024):.1f} MB), skipping.")
            return video_index, True, "skipped"

    try:
        logger.info(f"Starting video {video_index:03d}/{total_videos}")
        start_time = time.time()

        gen = VideoGenerator(
            output_dir=output_dir,
            video_index=video_index,
            duration=duration,
            resolution=resolution,
            fps=fps
        )
        gen.generate_video()

        elapsed = time.time() - start_time
        logger.info(
            f"Completed video {video_index:03d}/{total_videos} "
            f"in {elapsed / 60:.1f} minutes"
        )
        return video_index, True, None

    except Exception as e:
        error_msg = f"Error generating video {video_index:03d}: {e}"
        logger.error(error_msg)
        # Log to error file
        with open(ERROR_LOG_FILE, 'a') as ef:
            ef.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {error_msg}\n")
        return video_index, False, str(e)


def main():
    parser = argparse.ArgumentParser(description="Generate unique abstract art videos.")
    parser.add_argument('--count', type=int, default=VIDEO_COUNT,
                        help='Number of videos to generate')
    parser.add_argument('--start', type=int, default=1,
                        help='Starting video index')
    parser.add_argument('--duration', type=int, default=VIDEO_LENGTH,
                        help='Duration of each video in seconds')
    parser.add_argument('--fps', type=int, default=FRAME_RATE,
                        help='Frames per second')
    parser.add_argument('--workers', type=int, default=0,
                        help='Number of parallel workers (0=auto, 1=sequential)')
    args = parser.parse_args()

    # Create output directories
    os.makedirs(OUTPUT_DIRECTORY, exist_ok=True)
    os.makedirs('logs', exist_ok=True)

    total_videos = args.count
    start_index = args.start
    end_index = start_index + total_videos

    logger.info(f"=== Video Generator Started ===")
    logger.info(f"Videos to generate: {total_videos}")
    logger.info(f"Duration per video: {args.duration}s ({args.duration / 3600:.1f}h)")
    logger.info(f"Resolution: {RESOLUTION[0]}x{RESOLUTION[1]}")
    logger.info(f"FPS: {args.fps}")
    logger.info(f"Total frames per video: {args.duration * args.fps:,}")

    overall_start = time.time()

    # Build task list
    tasks = [
        (i, total_videos, OUTPUT_DIRECTORY, args.duration, RESOLUTION, args.fps)
        for i in range(start_index, end_index)
    ]

    num_workers = args.workers
    if num_workers == 0:
        # Auto: use half of CPUs (video gen is memory-heavy at 4K)
        num_workers = max(1, cpu_count() // 2)

    if USE_MULTITHREADING and num_workers > 1 and total_videos > 1:
        logger.info(f"Using {num_workers} parallel workers")
        with Pool(processes=num_workers) as pool:
            results = pool.map(generate_single_video, tasks)
    else:
        logger.info("Running sequentially")
        results = [generate_single_video(task) for task in tasks]

    # Summary
    succeeded = sum(1 for _, ok, _ in results if ok)
    failed = sum(1 for _, ok, _ in results if not ok)
    total_time = time.time() - overall_start

    logger.info(f"=== Generation Complete ===")
    logger.info(f"Succeeded: {succeeded}/{total_videos}")
    logger.info(f"Failed: {failed}/{total_videos}")
    logger.info(f"Total time: {total_time / 3600:.2f} hours")

    if failed > 0:
        logger.warning("Failed videos:")
        for idx, ok, err in results:
            if not ok:
                logger.warning(f"  Video {idx:03d}: {err}")


if __name__ == "__main__":
    main()