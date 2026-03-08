FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (ffmpeg for audio conversion)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files first for layer caching
COPY pyproject.toml ./
COPY src/ ./src/

# Install the project
RUN pip install --no-cache-dir .

# Create temp dir for audio files
RUN mkdir -p /app/data/audio_temp

CMD ["python", "-m", "calldesk.main"]
