# ─────────────────────────────────────────────────────────────────────────────
#  Dockerfile — NLP Lab 4 Spelling Corrector (Tkinter GUI)
#  Supports X11 forwarding for desktop GUI display
# ─────────────────────────────────────────────────────────────────────────────

FROM python:3.11-slim

LABEL maintainer="NLP Lab 4 — AI-23 NUTECH"
LABEL description="Tkinter Spelling Corrector with X11 GUI support"

# System deps for Tkinter + X11 display forwarding
RUN apt-get update && apt-get install -y \
    python3-tk \
    tk-dev \
    tcl-dev \
    libx11-6 \
    libxext6 \
    libxrender1 \
    libxtst6 \
    libxi6 \
    fonts-liberation \
    fonts-dejavu \
    curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY app.py .

# Download corpus at build time (optional — app also downloads at runtime)
RUN curl -o big.txt http://norvig.com/big.txt || echo "Will download at runtime"

# Environment variables for X11 display
ENV DISPLAY=:0
ENV PYTHONUNBUFFERED=1

# Run the GUI application
CMD ["python", "app.py"]
