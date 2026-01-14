# Network-Aware Video Streaming Simulator - Demo Script
# This script demonstrates the complete streaming pipeline

Write-Host "`n╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  Network-Aware Video Streaming Simulator - DEMO         ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Check if FFmpeg is installed
Write-Host "[CHECK] Verifying FFmpeg installation..." -ForegroundColor Yellow
try {
    $ffmpegVersion = ffmpeg -version 2>&1 | Select-Object -First 1
    Write-Host "✓ FFmpeg found: $ffmpegVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ FFmpeg not found!" -ForegroundColor Red
    Write-Host "  Please install FFmpeg:" -ForegroundColor Yellow
    Write-Host "    choco install ffmpeg" -ForegroundColor White
    Write-Host "  Or download from: https://ffmpeg.org/download.html`n" -ForegroundColor White
    exit 1
}

# Check if Python is installed
Write-Host "[CHECK] Verifying Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found!" -ForegroundColor Red
    Write-Host "  Please install Python 3.8 or higher`n" -ForegroundColor Yellow
    exit 1
}

# Install dependencies
Write-Host "`n[SETUP] Installing Python dependencies..." -ForegroundColor Yellow
pip install -q websockets
Write-Host "✓ Dependencies installed" -ForegroundColor Green

# Check for sample video
Write-Host "`n[VIDEO] Checking for sample video..." -ForegroundColor Yellow
if (-not (Test-Path "sample.mp4")) {
    Write-Host "  Sample video not found. Generating test video..." -ForegroundColor Yellow
    Write-Host "  This may take 10-20 seconds...`n" -ForegroundColor White
    
    ffmpeg -f lavfi -i testsrc=duration=30:size=1280x720:rate=30 `
           -f lavfi -i sine=frequency=1000:duration=30 `
           -pix_fmt yuv420p -c:v libx264 -b:v 2M -c:a aac `
           -y sample.mp4 2>&1 | Out-Null
    
    if (Test-Path "sample.mp4") {
        Write-Host "✓ Test video generated: sample.mp4" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to generate test video" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "✓ Sample video found: sample.mp4" -ForegroundColor Green
}

# Display menu
Write-Host "`n╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║                    SELECT DEMO MODE                      ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

Write-Host "1. Web Dashboard Demo (with simulated data)" -ForegroundColor White
Write-Host "2. RTP Streaming (UDP) - Basic" -ForegroundColor White
Write-Host "3. RTP Streaming with Packet Loss Simulation" -ForegroundColor White
Write-Host "4. HLS Streaming (HTTP)" -ForegroundColor White
Write-Host "5. Full Demo with Web Dashboard" -ForegroundColor White
Write-Host "6. Exit`n" -ForegroundColor White

$choice = Read-Host "Enter your choice (1-6)"

switch ($choice) {
    "1" {
        Write-Host "`n[DEMO] Starting Web Dashboard with simulated data..." -ForegroundColor Green
        Write-Host "→ Dashboard will open at: http://localhost:8765/dashboard.html" -ForegroundColor Yellow
        Write-Host "→ Press Ctrl+C to stop`n" -ForegroundColor Yellow
        python web/dashboard_server.py --demo
    }
    
    "2" {
        Write-Host "`n[DEMO] Starting RTP Streaming..." -ForegroundColor Green
        Write-Host "`nYou need to run these in SEPARATE PowerShell windows:`n" -ForegroundColor Yellow
        
        Write-Host "Terminal 1 - Server:" -ForegroundColor Cyan
        Write-Host "  python server/stream_server.py --input sample.mp4 --protocol rtp`n" -ForegroundColor White
        
        Write-Host "Terminal 2 - Client:" -ForegroundColor Cyan
        Write-Host "  python client/stream_client.py --protocol rtp`n" -ForegroundColor White
        
        $run = Read-Host "Start server now? (y/n)"
        if ($run -eq "y") {
            python server/stream_server.py --input sample.mp4 --protocol rtp
        }
    }
    
    "3" {
        Write-Host "`n[DEMO] Starting RTP with 5% Packet Loss..." -ForegroundColor Green
        Write-Host "`nYou need to run these in SEPARATE PowerShell windows:`n" -ForegroundColor Yellow
        
        Write-Host "Terminal 1 - Server:" -ForegroundColor Cyan
        Write-Host "  python server/stream_server.py --input sample.mp4 --protocol rtp`n" -ForegroundColor White
        
        Write-Host "Terminal 2 - Client with packet loss:" -ForegroundColor Cyan
        Write-Host "  python client/stream_client.py --protocol rtp --loss 5`n" -ForegroundColor White
        
        $run = Read-Host "Start server now? (y/n)"
        if ($run -eq "y") {
            python server/stream_server.py --input sample.mp4 --protocol rtp
        }
    }
    
    "4" {
        Write-Host "`n[DEMO] Starting HLS Streaming..." -ForegroundColor Green
        Write-Host "`nYou need to run these in SEPARATE PowerShell windows:`n" -ForegroundColor Yellow
        
        Write-Host "Terminal 1 - Server:" -ForegroundColor Cyan
        Write-Host "  python server/stream_server.py --input sample.mp4 --protocol hls`n" -ForegroundColor White
        
        Write-Host "Terminal 2 - Client:" -ForegroundColor Cyan
        Write-Host "  python client/stream_client.py --protocol hls --port 8080`n" -ForegroundColor White
        
        $run = Read-Host "Start server now? (y/n)"
        if ($run -eq "y") {
            python server/stream_server.py --input sample.mp4 --protocol hls
        }
    }
    
    "5" {
        Write-Host "`n[DEMO] Full Demo with Web Dashboard..." -ForegroundColor Green
        Write-Host "`nYou need to run these in SEPARATE PowerShell windows:`n" -ForegroundColor Yellow
        
        Write-Host "Terminal 1 - Dashboard Server:" -ForegroundColor Cyan
        Write-Host "  python web/dashboard_server.py`n" -ForegroundColor White
        
        Write-Host "Terminal 2 - Stream Server:" -ForegroundColor Cyan
        Write-Host "  python server/stream_server.py --input sample.mp4 --protocol rtp`n" -ForegroundColor White
        
        Write-Host "Terminal 3 - Client:" -ForegroundColor Cyan
        Write-Host "  python client/stream_client.py --protocol rtp`n" -ForegroundColor White
        
        Write-Host "Browser:" -ForegroundColor Cyan
        Write-Host "  http://localhost:8765/dashboard.html`n" -ForegroundColor White
        
        $run = Read-Host "Start dashboard server now? (y/n)"
        if ($run -eq "y") {
            python web/dashboard_server.py
        }
    }
    
    "6" {
        Write-Host "`nExiting... Goodbye!`n" -ForegroundColor Yellow
        exit 0
    }
    
    default {
        Write-Host "`nInvalid choice. Exiting...`n" -ForegroundColor Red
        exit 1
    }
}
