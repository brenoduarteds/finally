# Start the FinAlly container (Windows PowerShell)
# Usage: .\scripts\start_windows.ps1 [-Build]

param(
    [switch]$Build
)

$ErrorActionPreference = "Stop"

$ContainerName = "finally"
$ImageName = "finally"
$Port = 8003

# Stop existing container if running
docker rm -f $ContainerName 2>$null | Out-Null

# Build if -Build flag passed or image doesn't exist
$imageExists = docker image inspect $ImageName 2>$null
if ($Build -or -not $imageExists) {
    Write-Host "Building Docker image..."
    docker build -t $ImageName .
}

# Check for .env file
if (Test-Path .env) {
    docker run -d `
        --name $ContainerName `
        -v finally-data:/app/db `
        -p "${Port}:${Port}" `
        --env-file .env `
        $ImageName
} else {
    Write-Host "Warning: .env file not found. Copy .env.example to .env and set your keys."
    Write-Host "Continuing without environment file..."
    docker run -d `
        --name $ContainerName `
        -v finally-data:/app/db `
        -p "${Port}:${Port}" `
        $ImageName
}

Write-Host ""
Write-Host "FinAlly is running at http://localhost:$Port"
Write-Host "Stop with: .\scripts\stop_windows.ps1"
