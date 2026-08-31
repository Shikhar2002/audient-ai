FROM python:3.11-slim

# Install system dependencies including FFmpeg
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and configs
COPY src/ ./src/
COPY config.yaml .
COPY .env.example .env

EXPOSE 8000

CMD ["uvicorn", "src.adapters.api.fastapi_app:app", "--host", "0.0.0.0", "--port", "8000"]
