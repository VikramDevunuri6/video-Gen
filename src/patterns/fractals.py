import numpy as np


def generate_fractal(width, height, max_iter=100, c_real=-0.7, c_imag=0.27015,
                     zoom=1.0, center_x=0.0, center_y=0.0):
    """Generate a Julia set fractal as a BGR uint8 numpy array.

    Fully vectorized with NumPy.
    """
    x_range = np.linspace(center_x - 1.5 / zoom, center_x + 1.5 / zoom, width, dtype=np.float32)
    y_range = np.linspace(center_y - 1.5 / zoom * height / width,
                          center_y + 1.5 / zoom * height / width, height, dtype=np.float32)

    gx, gy = np.meshgrid(x_range, y_range)
    z = gx + 1j * gy
    c = complex(c_real, c_imag)

    iterations = np.zeros(z.shape, dtype=np.int32)
    mask = np.ones(z.shape, dtype=bool)

    for i in range(max_iter):
        z[mask] = z[mask] * z[mask] + c
        diverged = np.abs(z) > 4
        new_diverged = diverged & mask
        iterations[new_diverged] = i
        mask &= ~diverged

    # Colorize
    normalized = iterations.astype(np.float32) / max_iter
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:, :, 0] = (np.sin(normalized * np.pi * 2) * 127 + 128).astype(np.uint8)
    frame[:, :, 1] = (np.sin(normalized * np.pi * 2 + 2.094) * 127 + 128).astype(np.uint8)
    frame[:, :, 2] = (np.sin(normalized * np.pi * 2 + 4.189) * 127 + 128).astype(np.uint8)

    return frame