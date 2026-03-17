import numpy as np


class ParticleSystem:
    """Vectorized particle system."""

    def __init__(self, width, height, num_particles=1000, seed=0):
        self.width = width
        self.height = height
        self.rng = np.random.RandomState(seed)

        self.positions = self.rng.rand(num_particles, 2).astype(np.float32)
        self.positions[:, 0] *= width
        self.positions[:, 1] *= height

        self.velocities = (self.rng.rand(num_particles, 2).astype(np.float32) - 0.5) * 3
        self.colors = self.rng.randint(80, 255, size=(num_particles, 3), dtype=np.uint8)
        self.sizes = self.rng.randint(2, 6, size=num_particles)
        self.num_particles = num_particles

    def update(self):
        self.positions += self.velocities
        self.positions[:, 0] %= self.width
        self.positions[:, 1] %= self.height

    def draw(self, frame):
        """Draw particles onto a BGR frame (modifies in place)."""
        pos = self.positions.astype(np.int32)
        for i in range(self.num_particles):
            x, y = pos[i]
            sz = int(self.sizes[i])
            x1, y1 = max(0, x - sz), max(0, y - sz)
            x2, y2 = min(self.width, x + sz), min(self.height, y + sz)
            if x2 > x1 and y2 > y1:
                frame[y1:y2, x1:x2] = self.colors[i]
        return frame