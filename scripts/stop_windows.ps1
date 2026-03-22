# Stop the FinAlly container (Windows PowerShell)
# Data volume is preserved.

$ContainerName = "finally"

$result = docker rm -f $ContainerName 2>$null
if ($result) {
    Write-Host "Container '$ContainerName' stopped and removed."
} else {
    Write-Host "Container '$ContainerName' is not running."
}
Write-Host "Data volume 'finally-data' preserved. Use 'docker volume rm finally-data' to delete."
