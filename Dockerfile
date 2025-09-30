# syntax=docker/dockerfile:1.7
FROM --platform=$BUILDPLATFORM python:3.12-slim AS base

WORKDIR /app

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser

# Copy app files
COPY hello.py /app/hello.py

# Drop privileges
USER appuser

ENTRYPOINT ["python", "/app/hello.py"]

