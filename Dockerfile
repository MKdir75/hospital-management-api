FROM python:3.13-slim

# Prevent Python from writing bytecode
ENV PYTHONDONTWRITEBYTECODE=1

# Show Python output immediately
ENV PYTHONUNBUFFERED=1

# Application directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir --upgrade "setuptools>=84.1.0"
    
# Copy project source code
COPY . .

# Create a non-root application user
RUN addgroup --system appgroup \
    && adduser --system --ingroup appgroup appuser \
    && mkdir -p /app/staticfiles /app/media \
    && chown -R appuser:appgroup /app

# Entrypoint
RUN chmod +x /app/entrypoint.sh

# Use non-root user
USER appuser

# Application port
EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]

# Production default command
# Production default command
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "1", "--access-logfile", "-", "--error-logfile", "-", "--no-control-socket"]
