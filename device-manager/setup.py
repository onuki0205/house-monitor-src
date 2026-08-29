"""
House Monitor Device Manager - Python パッケージセットアップ
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="house-monitor-device-manager",
    version="1.0.0",
    author="Shunsuke Onuki",
    description="Raspberry Pi デバイス管理・制御システム",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/YOUR_ACCOUNT/house-monitor",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.11",
    install_requires=[
        "requests>=2.31.0",
        "pyserial>=3.5",
        "RPi.GPIO>=0.7.0; python_version >= '3.11'",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "house-monitor-device-manager=src.main:main",
        ],
    },
)