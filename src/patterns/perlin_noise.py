import numpy as np


def generate_perlin_noise(width, height, t=0.0, scale=300.0, octaves=4, seed=0):
    """Generate an animated noise-like pattern (vectorized).

    Uses layered sinusoidal functions as a fast Perlin-noise approximation.
    Returns a float32 array of shape (height, width) in range [0, 1].
    """
    rng = np.random.RandomState(seed)

    xs = np.arange(width, dtype=np.float32)
    ys = np.arange(height, dtype=np.float32)
    gx, gy = np.meshgrid(xs, ys)

    result = np.zeros((height, width), dtype=np.float32)
    amplitude = 1.0
    total_amplitude = 0.0

    for octave in range(octaves):
        freq = (2 ** octave) / scale
        phase_x = rng.uniform(0, 100)
        phase_y = rng.uniform(0, 100)

        noise_layer = np.sin(gx * freq + phase_x + t * 0.5) * \
                      np.cos(gy * freq + phase_y + t * 0.3) * \
                      np.sin((gx + gy) * freq * 0.5 + t * 0.2)

        result += noise_layer * amplitude
        total_amplitude += amplitude
        amplitude *= 0.5  # persistence

    # Normalize to [0, 1]
    result = result / total_amplitude
    result = (result - result.min()) / (result.max() - result.min() + 1e-8)

    return result


def noise_to_bgr(noise_array, color_scale=None):
    """Convert a 2D noise array [0,1] to a BGR uint8 image."""
    h, w = noise_array.shape
    if color_scale is None:
        color_scale = np.array([1.0, 0.7, 0.5], dtype=np.float32)

    frame = np.zeros((h, w, 3), dtype=np.uint8)
    for ch in range(3):
        frame[:, :, ch] = (noise_array * color_scale[ch] * 255).astype(np.uint8)

    return frame