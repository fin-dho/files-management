#!/bin/sh

set -e

echo "Waiting for database..."
python << END
import sys
import time
import psycopg2
from decouple import config

max_retries = 30
retry_count = 0

while retry_count < max_retries:
    try:
        conn = psycopg2.connect(
            dbname=config('POSTGRES_DB'),
            user=config('POSTGRES_USER'),
            password=config('POSTGRES_PASSWORD'),
            host=config('POSTGRES_HOST'),
            port=config('POSTGRES_PORT')
        )
        conn.close()
        print("Database is ready!")
        sys.exit(0)
    except psycopg2.OperationalError:
        retry_count += 1
        print(f"Database not ready, retrying... ({retry_count}/{max_retries})")
        time.sleep(1)

print("Could not connect to database after {max_retries} attempts")
sys.exit(1)
END

echo "Creating migrations..."
python manage.py makemigrations

echo "Running migrations..."
python manage.py migrate --noinput

echo "Seeding database..."
python manage.py seed_data

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Starting server..."
exec python manage.py runserver 0.0.0.0:8000
