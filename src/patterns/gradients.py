import numpy as np


def generate_gradients(width, height, t, seed=0):
    """Generate a single animated gradient frame (vectorized).

    Returns BGR uint8 numpy array of shape (height, width, 3).
    """
    rng = np.random.RandomState(seed)
    phase_offsets = rng.uniform(0, 2 * np.pi, size=3)

    xs = np.arange(width, dtype=np.float32) / width
    ys = np.arange(height, dtype=np.float32) / height
    gx, gy = np.meshgrid(xs, ys)

    frame = np.zeros((height, width, 3), dtype=np.uint8)

    for ch in range(3):
        r_val = np.sin(gx * np.pi * 2 + t * 0.1 + phase_offsets[ch])
        g_val = np.sin(gy * np.pi * 2 + t * 0.13 + phase_offsets[(ch + 1) % 3])
        combined = (r_val + g_val + 2.0) / 4.0  # normalize to [0, 1]
        frame[:, :, ch] = (combined * 255).astype(np.uint8)

    return frame