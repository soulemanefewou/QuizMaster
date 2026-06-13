#!/usr/bin/env bash
# Render build script — runs during deployment
set -o errexit

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Collect static files
python manage.py collectstatic --no-input

# Apply database migrations
python manage.py migrate --no-input

# Seed the default admin user
python manage.py seed_admin
