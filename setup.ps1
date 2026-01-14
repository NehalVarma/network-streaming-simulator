# Setup Script - Network-Aware Video Streaming Simulator
# Checks dependencies and sets up the environment

Write-Host "`n╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  Network-Aware Video Streaming Simulator - SETUP        ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

$allGood = $true

# 1. Check Python
Write-Host "[1/4] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python (\d+)\.(\d+)") {
        $major = [int]$Matches[1]
        $minor = [int]$Matches[2]
        
        if ($major -ge 3 -and $minor -ge 8) {
            Write-Host "  ✓ $pythonVersion" -ForegroundColor Green
        } else {
            Write-Host "  ✗ Python 3.8+ required, found: $pythonVersion" -ForegroundColor Red
            $allGood = $false
        }
    }
} catch {
    Write-Host "  ✗ Python not found!" -ForegroundColor Red
    Write-Host "    Install from: https://www.python.org/downloads/" -ForegroundColor Yellow
    $allGood = $false
}

# 2. Check FFmpeg
Write-Host "`n[2/4] Checking FFmpeg installation..." -ForegroundColor Yellow
try {
    $ffmpegOutput = ffmpeg -version 2>&1 | Select-Object -First 1
    if ($ffmpegOutput -match "ffmpeg version") {
        Write-Host "  ✓ FFmpeg installed" -ForegroundColor Green
        
        # Check for ffplay
        try {
            $ffplayOutput = ffplay -version 2>&1 | Select-Object -First 1
            Write-Host "  ✓ FFplay installed" -ForegroundColor Green
        } catch {
            Write-Host "  ✗ FFplay not found (part of FFmpeg)" -ForegroundColor Red
            $allGood = $false
        }
    }
} catch {
    Write-Host "  ✗ FFmpeg not found!" -ForegroundColor Red
    Write-Host "    Install with: choco install ffmpeg" -ForegroundColor Yellow
    Write-Host "    Or download: https://ffmpeg.org/download.html" -ForegroundColor Yellow
    $allGood = $false
}

# 3. Install Python dependencies
Write-Host "`n[3/4] Installing Python dependencies..." -ForegroundColor Yellow
try {
    pip install -q -r requirements.txt
    Write-Host "  ✓ Dependencies installed" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Failed to install dependencies" -ForegroundColor Red
    $allGood = $false
}

# 4. Verify project structure
Write-Host "`n[4/4] Verifying project structure..." -ForegroundColor Yellow
$requiredFiles = @(
    "server/stream_server.py",
    "client/stream_client.py",
    "network/network_emulator.py",
    "utils/metrics.py",
    "web/dashboard.html",
    "web/dashboard_server.py"
)

$missingFiles = @()
foreach ($file in $requiredFiles) {
    if (Test-Path $file) {
        Write-Host "  ✓ $file" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Missing: $file" -ForegroundColor Red
        $missingFiles += $file
        $allGood = $false
    }
}

# Summary
Write-Host "`n╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
if ($allGood) {
    Write-Host "║               ✓ SETUP COMPLETE - ALL GOOD!              ║" -ForegroundColor Green
    Write-Host "╚═══════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan
    
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "  1. Generate test video (if needed):" -ForegroundColor White
    Write-Host "     ffmpeg -f lavfi -i testsrc=duration=30:size=1280x720:rate=30 \" -ForegroundColor Gray
    Write-Host "            -f lavfi -i sine=frequency=1000:duration=30 \" -ForegroundColor Gray
    Write-Host "            -pix_fmt yuv420p -c:v libx264 -b:v 2M -c:a aac sample.mp4`n" -ForegroundColor Gray
    
    Write-Host "  2. Run the demo:" -ForegroundColor White
    Write-Host "     ./run_demo.ps1`n" -ForegroundColor Gray
    
    Write-Host "  3. Or start components individually:" -ForegroundColor White
    Write-Host "     python web/dashboard_server.py --demo" -ForegroundColor Gray
    Write-Host "     Open: http://localhost:8765/dashboard.html`n" -ForegroundColor Gray
    
} else {
    Write-Host "║            ✗ SETUP INCOMPLETE - ISSUES FOUND            ║" -ForegroundColor Red
    Write-Host "╚═══════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan
    
    Write-Host "Please resolve the issues above and run setup again.`n" -ForegroundColor Yellow
}

Write-Host "For help, see:" -ForegroundColor Cyan
Write-Host "  - README.md (comprehensive documentation)" -ForegroundColor White
Write-Host "  - QUICKSTART.md (quick setup guide)" -ForegroundColor White
Write-Host "  - INTERVIEW_GUIDE.md (demo preparation)`n" -ForegroundColor White
