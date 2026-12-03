#!/bin/sh

set -e

echo "Starting Hospital Management API..."

echo "Collecting static files..."

python manage.py collectstatic --noinput

echo "Starting application process..."

exec "$@"
