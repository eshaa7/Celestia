# ── Stage 1: Base image with system-level GIS libraries ──────────────────────
FROM python:3.10-slim AS base

# Avoid interactive prompts during apt install
ENV DEBIAN_FRONTEND=noninteractive

# Install GDAL / PROJ / GEOS system libraries + wkhtmltopdf (optional PDF)
RUN apt-get update && apt-get install -y --no-install-recommends \
        gdal-bin \
        libgdal-dev \
        libgeos-dev \
        libproj-dev \
        libspatialindex-dev \
        build-essential \
        gcc \
        g++ \
        curl \
        git \
    && rm -rf /var/lib/apt/lists/*

# Set GDAL environment variables so Python bindings pick them up
ENV GDAL_VERSION=3.6.2
ENV CPLUS_INCLUDE_PATH=/usr/include/gdal
ENV C_INCLUDE_PATH=/usr/include/gdal

# ── Stage 2: Install Python dependencies ─────────────────────────────────────
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ── Stage 3: Copy application source ─────────────────────────────────────────
COPY . .

# Create data cache directory
RUN mkdir -p /app/data /app/data/cache

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Default entrypoint: run the Streamlit app
ENTRYPOINT ["streamlit", "run", "app/app.py", \
            "--server.port=8501", \
            "--server.address=0.0.0.0", \
            "--server.headless=true", \
            "--browser.gatherUsageStats=false"]
