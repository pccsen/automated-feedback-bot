#!/bin/bash
# Initialize database with migrations

echo "Running database migrations..."
alembic upgrade head

echo "Database initialized successfully!"

