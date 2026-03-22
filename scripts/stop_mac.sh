#!/usr/bin/env bash
# Stop the FinAlly container (macOS/Linux)
# Data volume is preserved.

set -e

CONTAINER_NAME="finally"

docker rm -f "$CONTAINER_NAME" 2>/dev/null && echo "Container '$CONTAINER_NAME' stopped and removed." || echo "Container '$CONTAINER_NAME' is not running."
echo "Data volume 'finally-data' preserved. Use 'docker volume rm finally-data' to delete."
