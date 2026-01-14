# HTTP Server for Dashboard
# Simple HTTP server to serve the dashboard HTML file

Write-Host "`n[WEB SERVER] Starting HTTP server for dashboard...`n" -ForegroundColor Cyan

$port = 8765

Write-Host "Dashboard will be available at:" -ForegroundColor Yellow
Write-Host "  → http://localhost:$port/dashboard.html" -ForegroundColor Green
Write-Host "`nPress Ctrl+C to stop the server`n" -ForegroundColor Yellow

# Change to web directory
Set-Location web

# Start Python HTTP server
try {
    python -m http.server $port
} catch {
    Write-Host "`n[ERROR] Failed to start server" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
} finally {
    # Return to project root
    Set-Location ..
}
