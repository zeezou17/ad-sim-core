# Use Python 3.10 as base image
FROM python:3.10

# Install system dependencies for CARLA and development tools
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /workspace

# Copy requirements file first for better Docker layer caching
COPY requirements.txt /workspace/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Keep container running
CMD ["/bin/bash"]

