from setuptools import setup, find_packages

setup(
    name='video-generator',
    version='0.1.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='A project to generate unique abstract art videos programmatically.',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'numpy',
        'opencv-python',
        'moviepy',
        'matplotlib',
        'Pillow',
        'perlin-noise',
    ],
    entry_points={
        'console_scripts': [
            'video-generator=main:main',
        ],
    },
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)