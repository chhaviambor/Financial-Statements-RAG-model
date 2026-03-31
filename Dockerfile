# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set work directory
WORKDIR /app

# Install system dependencies (for building if needed)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Ensure the deployment script is executable
RUN chmod +x deploy.sh

# Expose ports (internal 8001 for backend, Railway will provide $PORT for frontend)
EXPOSE 8001
# The frontend uses $PORT which is dynamic on Railway

# Run the unified deployment script
CMD ["sh", "deploy.sh"]
