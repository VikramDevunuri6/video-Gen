import os
import sys
import time
import random
import subprocess
import shutil
import numpy as np
import logging

logger = logging.getLogger(__name__)


class VideoGenerator:
    def __init__(self, output_dir, video_index, duration=3600,
                 resolution=(3840, 2160), fps=30):
        self.output_dir = os.path.abspath(output_dir)
        self.video_index = video_index
        self.duration = duration
        self.width, self.height = resolution
        self.fps = fps
        self.total_frames = int(duration * fps)
        self.current_frame = 0
        self.output_path = os.path.join(self.output_dir, f"video_{video_index:03d}.mp4")
        self.temp_path = os.path.join(self.output_dir, f"video_{video_index:03d}_tmp.mp4")

        # Unique seed per video
        self.seed = video_index * 31337 + 42
        self.rng = np.random.RandomState(self.seed)
        random.seed(self.seed)

        self._init_pattern_params()

    def _init_pattern_params(self):
        """Generate unique visual parameters for this video."""
        self.base_hue = self.rng.uniform(0, 360)
        self.hue_speed = self.rng.uniform(0.01, 0.05)
        self.wave_freqs_x = self.rng.uniform(0.001, 0.01, size=3)
        self.wave_freqs_y = self.rng.uniform(0.001, 0.01, size=3)
        self.wave_speeds = self.rng.uniform(0.02, 0.1, size=3)
        self.wave_phases = self.rng.uniform(0, 2 * np.pi, size=3)
        self.noise_scale = self.rng.uniform(200, 600)
        self.color_palette = self.rng.uniform(0, 1, size=(5, 3)).astype(np.float32)
        self.blend_mode = self.rng.choice(['additive', 'multiply', 'overlay'])
        self.pattern_weights = self.rng.dirichlet(np.ones(3))

        self.num_particles = self.rng.randint(500, 3000)
        self.particle_positions = self.rng.rand(self.num_particles, 2).astype(np.float32)
        self.particle_positions[:, 0] *= self.width
        self.particle_positions[:, 1] *= self.height
        self.particle_velocities = (self.rng.rand(self.num_particles, 2).astype(np.float32) - 0.5) * 4
        self.particle_colors = self.rng.randint(100, 255, size=(self.num_particles, 3), dtype=np.uint8)
        self.particle_sizes = self.rng.randint(2, 8, size=self.num_particles)

        self.julia_c_real = self.rng.uniform(-0.8, 0.8)
        self.julia_c_imag = self.rng.uniform(-0.8, 0.8)
        self.fractal_zoom_speed = self.rng.uniform(0.0001, 0.001)

        self.xs = np.arange(self.width, dtype=np.float32)
        self.ys = np.arange(self.height, dtype=np.float32)
        self.grid_x, self.grid_y = np.meshgrid(self.xs, self.ys)

    def generate_video(self):
        """Generate the complete video by streaming frames to FFmpeg."""
        os.makedirs(self.output_dir, exist_ok=True)

        ffmpeg_path = shutil.which('ffmpeg')
        if ffmpeg_path is None:
            raise RuntimeError("FFmpeg not found! Install with: brew install ffmpeg")
        logger.info(f"Using FFmpeg: {ffmpeg_path}")

        encoder = self._detect_encoder(ffmpeg_path)
        logger.info(f"Using encoder: {encoder}")

        process = None
        try:
            process = self._start_ffmpeg(ffmpeg_path, encoder)

            time.sleep(0.3)
            if process.poll() is not None:
                stderr_out = process.stderr.read().decode()
                raise RuntimeError(f"FFmpeg failed to start: {stderr_out}")

            log_interval = max(1, self.total_frames // 200)
            start_time = time.time()

            for frame_idx in range(self.total_frames):
                frame = self._create_frame(frame_idx)

                try:
                    process.stdin.write(frame.tobytes())
                    process.stdin.flush()
                except BrokenPipeError:
                    stderr_out = process.stderr.read().decode()
                    raise RuntimeError(f"FFmpeg pipe broke: {stderr_out}")

                self.current_frame = frame_idx + 1

                if (frame_idx + 1) % log_interval == 0:
                    self._log_progress(frame_idx + 1, start_time)

            process.stdin.close()
            process.wait(timeout=300)

            if process.returncode != 0:
                stderr_out = process.stderr.read().decode()
                raise RuntimeError(
                    f"FFmpeg exited with code {process.returncode}: {stderr_out}"
                )

            # Rename temp to final
            if os.path.exists(self.temp_path):
                os.replace(self.temp_path, self.output_path)

            file_size = os.path.getsize(self.output_path) / (1024 * 1024)
            logger.info(
                f"Video {self.video_index:03d}: 100% complete - "
                f"saved to {self.output_path} ({file_size:.1f} MB)"
            )

        except Exception as e:
            if process and process.poll() is None:
                process.kill()
                process.wait()
            if os.path.exists(self.temp_path):
                try:
                    os.remove(self.temp_path)
                except OSError:
                    pass
            raise

    def _detect_encoder(self, ffmpeg_path):
        """Detect the best available H.264 encoder."""
        try:
            result = subprocess.run(
                [ffmpeg_path, '-encoders'],
                capture_output=True, text=True, timeout=10
            )
            output = result.stdout
            if 'h264_videotoolbox' in output:
                return 'h264_videotoolbox'
            if 'h264_nvenc' in output:
                return 'h264_nvenc'
            if 'libx264' in output:
                return 'libx264'
        except Exception:
            pass
        return 'libx264'

    def _start_ffmpeg(self, ffmpeg_path, encoder):
        """Start FFmpeg subprocess for encoding."""
        cmd = [
            ffmpeg_path, '-y',
            '-f', 'rawvideo',
            '-vcodec', 'rawvideo',
            '-s', f'{self.width}x{self.height}',
            '-pix_fmt', 'bgr24',
            '-r', str(self.fps),
            '-i', 'pipe:0',
        ]

        if encoder == 'h264_videotoolbox':
            cmd += ['-c:v', 'h264_videotoolbox', '-b:v', '20M', '-realtime', 'false']
        elif encoder == 'h264_nvenc':
            cmd += ['-c:v', 'h264_nvenc', '-preset', 'p4', '-cq', '23']
        else:
            cmd += ['-c:v', 'libx264', '-preset', 'fast', '-crf', '23']

        cmd += [
            '-pix_fmt', 'yuv420p',
            '-movflags', '+faststart',
            '-f', 'mp4',
            self.temp_path
        ]

        logger.info(f"FFmpeg command: {' '.join(cmd)}")
        logger.info(f"Output temp file: {self.temp_path}")

        return subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=self.width * self.height * 3 * 10
        )

    def _create_frame(self, frame_idx):
        """Create a unique frame by blending multiple pattern layers."""
        t = frame_idx / self.fps

        layer1 = self._generate_color_waves(t)
        layer2 = self._generate_gradient(t)
        layer3 = self._generate_particle_frame(t)

        w = self.pattern_weights
        frame = (layer1 * w[0] + layer2 * w[1] + layer3 * w[2])
        np.clip(frame, 0, 255, out=frame)

        return frame.astype(np.uint8)

    def _generate_color_waves(self, t):
        """Vectorized color wave generation."""
        frame = np.zeros((self.height, self.width, 3), dtype=np.float32)

        for ch in range(3):
            freq_x = self.wave_freqs_x[ch]
            freq_y = self.wave_freqs_y[ch]
            speed = self.wave_speeds[ch]
            phase = self.wave_phases[ch]

            wave = np.sin(self.grid_x * freq_x + t * speed + phase) * \
                   np.cos(self.grid_y * freq_y + t * speed * 0.7 + phase * 1.3)
            frame[:, :, ch] = (wave + 1.0) * 127.5

        hue_shift = (self.base_hue + t * self.hue_speed * 360) % 360
        shift_val = int(hue_shift) % 3
        if shift_val == 1:
            frame = frame[:, :, [1, 2, 0]]
        elif shift_val == 2:
            frame = frame[:, :, [2, 0, 1]]

        return frame

    def _generate_gradient(self, t):
        """Vectorized radial gradient with animation."""
        frame = np.zeros((self.height, self.width, 3), dtype=np.float32)

        cx = self.width * (0.5 + 0.3 * np.sin(t * 0.05 + self.wave_phases[0]))
        cy = self.height * (0.5 + 0.3 * np.cos(t * 0.07 + self.wave_phases[1]))

        dx = self.grid_x - cx
        dy = self.grid_y - cy
        dist = np.sqrt(dx * dx + dy * dy)
        max_dist = np.sqrt(self.width ** 2 + self.height ** 2) * 0.5
        normalized = dist / max_dist

        for ch in range(3):
            palette_idx = int(t * 0.1 + ch) % 5
            color_val = self.color_palette[palette_idx, ch]
            wave = np.sin(normalized * np.pi * 2 + t * self.wave_speeds[ch])
            frame[:, :, ch] = (wave + 1.0) * 0.5 * color_val * 255

        return frame

    def _generate_particle_frame(self, t):
        """Draw particles on a black frame and update positions."""
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        self.particle_positions += self.particle_velocities
        self.particle_positions[:, 0] %= self.width
        self.particle_positions[:, 1] %= self.height

        if int(t * self.fps) % 60 == 0:
            self.particle_velocities += \
                (self.rng.rand(self.num_particles, 2).astype(np.float32) - 0.5) * 0.5

        positions = self.particle_positions.astype(np.int32)
        for i in range(self.num_particles):
            x, y = positions[i]
            sz = int(self.particle_sizes[i])
            x1 = max(0, x - sz)
            y1 = max(0, y - sz)
            x2 = min(self.width, x + sz)
            y2 = min(self.height, y + sz)
            if x2 > x1 and y2 > y1:
                frame[y1:y2, x1:x2] = self.particle_colors[i]

        return frame.astype(np.float32)

    def _log_progress(self, current_frame, start_time):
        elapsed = time.time() - start_time
        percent = (current_frame / self.total_frames) * 100
        fps_actual = current_frame / max(elapsed, 0.001)
        remaining = (self.total_frames - current_frame) / max(fps_actual, 0.001)
        logger.info(
            f"Video {self.video_index:03d}: {percent:6.2f}% "
            f"({current_frame:,}/{self.total_frames:,} frames) "
            f"[{fps_actual:.1f} fps, ETA: {remaining / 60:.1f} min]"
        )