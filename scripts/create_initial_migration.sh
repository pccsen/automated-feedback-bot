#!/bin/bash
# Create initial database migration

echo "Creating initial migration..."
alembic revision --autogenerate -m "Initial migration: create users, purchases, feedbacks, and message_logs tables"

echo "Migration created! Review the file in alembic/versions/ and run 'alembic upgrade head' to apply it."

