# Quick Test - Metrics System
# Tests the metrics collection system

Write-Host "`n[TEST] Testing Metrics Collection System...`n" -ForegroundColor Cyan

try {
    python utils/metrics.py
    
    if (Test-Path "test_metrics.json") {
        Write-Host "`n✓ Test completed successfully!" -ForegroundColor Green
        Write-Host "✓ Metrics file created: test_metrics.json" -ForegroundColor Green
        
        # Display the metrics
        Write-Host "`nMetrics content:" -ForegroundColor Yellow
        Get-Content test_metrics.json
        
        # Cleanup
        Remove-Item test_metrics.json -ErrorAction SilentlyContinue
    }
} catch {
    Write-Host "`n✗ Test failed!" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
}

Write-Host "`n"
