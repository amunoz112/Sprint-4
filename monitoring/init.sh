#!/bin/bash

# Run migrations
python3 manage.py makemigrations --noinput
python3 manage.py migrate --noinput

# Collect static files (if needed)
python3 manage.py collectstatic --noinput || true

# Start server - use gunicorn for production, runserver for development
if [ "$USE_GUNICORN" = "true" ]; then
    exec gunicorn monitoring.wsgi:application --bind 0.0.0.0:8080 --workers 4 --timeout 120
else
    exec python3 manage.py runserver 0.0.0.0:8080
fi