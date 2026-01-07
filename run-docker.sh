#!/bin/bash

# rumen.news - Docker management script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored messages
print_status() {
    local color=$1
    local message=$2
    echo -e "${color}[rumen.news]${NC} $message"
}

# Build the Docker image
build() {
    print_status "$BLUE" "Building Docker image..."
    docker compose build
    print_status "$GREEN" "Build complete!"
}

# Start the container
start() {
    print_status "$BLUE" "Starting rumen.news container..."
    docker compose up -d
    print_status "$GREEN" "Container started!"
    print_status "$YELLOW" "Site available at: http://localhost:8002"
}

# Stop the container
stop() {
    print_status "$BLUE" "Stopping rumen.news container..."
    docker compose down
    print_status "$GREEN" "Container stopped."
}

# Restart the container
restart() {
    print_status "$BLUE" "Restarting rumen.news container..."
    docker compose restart
    print_status "$GREEN" "Container restarted!"
    print_status "$YELLOW" "Site available at: http://localhost:8080"
}

# View logs
logs() {
    docker compose logs -f --tail=100
}

# Rebuild and restart
rebuild() {
    print_status "$YELLOW" "Rebuilding and restarting..."
    stop
    build
    start
}

# Show container status
status() {
    docker compose ps
}

# Clean up everything
clean() {
    print_status "$RED" "WARNING: This will remove the container and all generated HTML."
    read -p "Are you sure? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker compose down -v
        rm -rf output/*
        print_status "$GREEN" "Cleanup complete."
    else
        print_status "$YELLOW" "Aborted."
    fi
}

# Show help
show_help() {
    cat << EOF
${GREEN}rumen.news${NC} - Gothic News Site

Usage: $0 [command]

Commands:
    build       Build the Docker image
    start       Start the container
    stop        Stop the container
    restart     Restart the container
    logs        View container logs (follow mode)
    rebuild     Rebuild and restart
    status      Show container status
    clean       Remove container and generated HTML
    help        Show this help message

Examples:
    $0 build    # Build the image
    $0 start    # Start the site
    $0 logs     # View logs

EOF
}

# Main script logic
case "${1:-help}" in
    build)
        build
        ;;
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        restart
        ;;
    logs)
        logs
        ;;
    rebuild)
        rebuild
        ;;
    status)
        status
        ;;
    clean)
        clean
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_status "$RED" "Unknown command: $1"
        show_help
        exit 1
        ;;
esac
