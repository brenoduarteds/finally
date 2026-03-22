#!/usr/bin/env bash
# Start the FinAlly container (macOS/Linux)
# Usage: ./scripts/start_mac.sh [--build]

set -e

CONTAINER_NAME="finally"
IMAGE_NAME="finally"
PORT=8003

# Stop existing container if running
docker rm -f "$CONTAINER_NAME" 2>/dev/null || true

# Build if --build flag passed or image doesn't exist
if [[ "$1" == "--build" ]] || ! docker image inspect "$IMAGE_NAME" &>/dev/null; then
    echo "Building Docker image..."
    docker build -t "$IMAGE_NAME" .
fi

# Check for .env file
if [ ! -f .env ]; then
    echo "Warning: .env file not found. Copy .env.example to .env and set your keys."
    echo "Continuing without environment file..."
    docker run -d \
        --name "$CONTAINER_NAME" \
        -v finally-data:/app/db \
        -p "$PORT:$PORT" \
        "$IMAGE_NAME"
else
    docker run -d \
        --name "$CONTAINER_NAME" \
        -v finally-data:/app/db \
        -p "$PORT:$PORT" \
        --env-file .env \
        "$IMAGE_NAME"
fi

echo ""
echo "FinAlly is running at http://localhost:$PORT"
echo "Stop with: ./scripts/stop_mac.sh"
