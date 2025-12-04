FROM python:3.8.10-alpine3.13

WORKDIR /app

# Install system dependencies for PostgreSQL
RUN apk update && apk add postgresql-dev gcc python3-dev musl-dev

# Copy requirements first for better caching
COPY requirements.txt /app/

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the FastAPI app to the working directory
COPY . /app

# Set default environment variables (can be overridden via environment)
ENV PRODUCTOS_DB_HOST=localhost
ENV PRODUCTOS_DB_PORT=5432
ENV PRODUCTOS_DB=productos_db
ENV PRODUCTOS_DB_USER=productos_user
ENV PRODUCTOS_DB_PASSWD=isis2503
ENV PRODUCTOS_SERVICE_PORT=8080

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8080/api/productos/', timeout=5)" || exit 1

# Run the application
CMD ["python", "main.py"]
