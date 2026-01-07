#!/bin/bash
set -e

echo "Starting rumen.news generator..."

# Run the initial generation
python /app/src/generator.py

# Start nginx in background
echo "Starting nginx..."
nginx -g 'daemon off;' &
NGINX_PID=$!

# Watch for changes and regenerate
while true; do
    inotifywait -r -e modify,create,delete,move /app/bolus/rehydrate 2>/dev/null || true
    echo "Change detected, regenerating..."
    sleep 2  # Wait for file to be fully written
    python /app/src/generator.py

    # Reload nginx to pick up new files
    echo "Reloading nginx..."
    nginx -s reload 2>/dev/null || true
done

