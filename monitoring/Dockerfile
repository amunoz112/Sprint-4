FROM python:3.8.10-alpine3.13

WORKDIR /app

# Install system dependencies
RUN apk update && apk add gcc python3-dev musl-dev

# Copy requirements first for better caching
COPY requirements.txt /app/

# Install Python dependencies
# Install djongo first with compatible pymongo version
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir pymongo==3.12.3 && \
    pip install --no-cache-dir djongo==1.3.6 pytz tzdata && \
    pip install --no-cache-dir Django==4.2.16 requests==2.31.0 gunicorn==21.2.0 && \
    pip install --no-cache-dir --upgrade sqlparse

# Copy the django app to the working directory
COPY . /app

# Set default environment variables (can be overridden via environment)
ENV MONGODB_HOST=localhost
ENV MONGODB_PORT=27017
ENV MONGODB_DB=pedidos_db
ENV MONGODB_USER=""
ENV MONGODB_PASSWORD=""
ENV PRODUCTOS_HOST=localhost
ENV PRODUCTOS_PORT=8080
ENV DJANGO_SETTINGS_MODULE=monitoring.settings
ENV USE_GUNICORN=true

# Make init.sh executable
RUN chmod +x init.sh

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8080/pedidos/', timeout=5)" || exit 1

# Run migrations and start server
ENTRYPOINT ["sh", "init.sh"]
