# Video Generator

This project is designed to automatically generate 100 unique 4K videos, each lasting exactly 1 hour. The videos feature abstract art-style visuals with continuously changing colors, gradients, and patterns. The generation process is optimized for performance and memory efficiency.

## Project Structure

```
video-generator
├── src
│   ├── main.py               # Entry point of the application
│   ├── generator.py          # Video generation logic
│   ├── patterns              # Module for visual generation algorithms
│   │   ├── __init__.py       # Initializes patterns module
│   │   ├── perlin_noise.py    # Generates Perlin noise patterns
│   │   ├── fractals.py        # Generates fractal patterns
│   │   ├── color_waves.py     # Generates color wave patterns
│   │   ├── particle_system.py  # Generates particle system visuals
│   │   └── gradients.py       # Generates gradient patterns
│   ├── encoder.py            # Handles video encoding
│   ├── progress.py           # Manages progress tracking
│   └── utils.py              # Utility functions
├── config
│   └── settings.py           # Configuration settings
├── videos                    # Directory for output videos
│   └── .gitkeep              # Placeholder for version control
├── logs                       # Directory for logs
│   └── .gitkeep              # Placeholder for version control
├── requirements.txt          # Project dependencies
├── setup.py                  # Packaging configuration
└── README.md                 # Project documentation
```

## Features

- Generates 100 unique 4K videos (3840x2160) with a duration of 1 hour each.
- Utilizes various abstract art styles including Perlin noise, fractals, color waves, and particle systems.
- Ensures no two videos are visually identical through randomness and algorithm variation.
- Exports videos in MP4 format using H.264 or H.265 codec at a smooth frame rate (30fps or 60fps).
- Implements performance optimizations using multiprocessing, multithreading, or GPU acceleration.
- Includes progress tracking with logs for video index, completion percentage, and estimated time remaining.
- Efficient memory usage by streaming frames to the encoder without loading entire videos into RAM.
- Features error handling and the ability to resume incomplete video generation.

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/video-generator.git
   cd video-generator
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

Run the main script to start the video generation process:
```
python src/main.py
```

## Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue for any suggestions or improvements.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.