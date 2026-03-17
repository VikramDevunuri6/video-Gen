import subprocess
import logging

logger = logging.getLogger(__name__)


class VideoEncoder:
    """Encodes raw frames to H.264 MP4 using FFmpeg subprocess pipe."""

    def __init__(self, output_path, width=3840, height=2160, frame_rate=30):
        self.output_path = output_path
        self.width = width
        self.height = height
        self.frame_rate = frame_rate
        self.process = None
        self.frames_written = 0

    def start_encoding(self):
        cmd = [
            'ffmpeg', '-y',
            '-f', 'rawvideo',
            '-vcodec', 'rawvideo',
            '-s', f'{self.width}x{self.height}',
            '-pix_fmt', 'bgr24',
            '-r', str(self.frame_rate),
            '-i', '-',
            '-c:v', 'libx264',
            '-preset', 'fast',
            '-crf', '23',
            '-pix_fmt', 'yuv420p',
            '-movflags', '+faststart',
            self.output_path
        ]
        self.process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE
        )
        self.frames_written = 0
        logger.info(f"Started encoding to {self.output_path}")

    def write_frame(self, frame):
        """Write a single BGR numpy frame (H x W x 3, uint8)."""
        if self.process is None:
            raise RuntimeError("Encoder not started. Call start_encoding() first.")
        self.process.stdin.write(frame.tobytes())
        self.frames_written += 1

    def finish_encoding(self):
        if self.process is not None:
            self.process.stdin.close()
            self.process.wait(timeout=120)
            if self.process.returncode != 0:
                stderr = self.process.stderr.read().decode()
                raise RuntimeError(f"FFmpeg error: {stderr}")
            logger.info(
                f"Finished encoding {self.output_path} "
                f"({self.frames_written} frames)"
            )
            self.process = None

    def encode_video(self, frame_generator, total_frames):
        """Encode from a frame generator/iterator."""
        self.start_encoding()
        try:
            for i, frame in enumerate(frame_generator):
                self.write_frame(frame)
                if (i + 1) % 1000 == 0:
                    pct = (i + 1) / total_frames * 100
                    logger.info(f"Encoding: {i + 1}/{total_frames} ({pct:.1f}%)")
                if i + 1 >= total_frames:
                    break
        except Exception as e:
            logger.error(f"Error during encoding: {e}")
            raise
        finally:
            self.finish_encoding()