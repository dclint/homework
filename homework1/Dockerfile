# syntax=docker/dockerfile:1.7
FROM --platform=$BUILDPLATFORM python:3.12-slim AS base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser

# Copy requirements and install Python dependencies
COPY web_app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy app files
COPY web_app/ /app/

# Change ownership to appuser
RUN chown -R appuser:appuser /app

# Drop privileges
USER appuser

# Expose port
EXPOSE 5000

# Run Flask app
CMD ["python", "app.py"]

