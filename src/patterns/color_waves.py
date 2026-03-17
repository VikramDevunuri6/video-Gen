import numpy as np


def generate_color_waves(width, height, t, freqs_x=None, freqs_y=None,
                         speed=0.1, phase=0.0):
    """Generate a single color wave frame (vectorized).

    Returns BGR uint8 numpy array of shape (height, width, 3).
    """
    if freqs_x is None:
        freqs_x = [0.005, 0.007, 0.003]
    if freqs_y is None:
        freqs_y = [0.006, 0.004, 0.008]

    xs = np.arange(width, dtype=np.float32)
    ys = np.arange(height, dtype=np.float32)
    gx, gy = np.meshgrid(xs, ys)

    frame = np.zeros((height, width, 3), dtype=np.uint8)

    for ch in range(3):
        wave = np.sin(gx * freqs_x[ch] + t * speed + phase + ch * 2.0) * \
               np.cos(gy * freqs_y[ch] + t * speed * 0.7 + phase * 1.3 + ch)
        frame[:, :, ch] = ((wave + 1.0) * 127.5).astype(np.uint8)

    return frame