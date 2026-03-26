from setuptools import setup, find_packages

setup(
    name="neokboverlay",
    version="0.1.0",
    description="A keyboard overlay app that shows keys being pressed",
    author="NeoDreamer77",
    url="https://github.com/NeoDreamer77/NeoKBOverlay",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "PyQt6>=6.5.0",
        "evdev>=1.6.0",
    ],
    entry_points={
        "console_scripts": [
            "neokboverlay=neokboverlay.app:main",
        ],
    },
    python_requires=">=3.11",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
