# Network-Aware Video Streaming Simulator

## Quick Start Scripts

Run these scripts to test the streaming simulator quickly.

### For Windows (PowerShell)

```powershell
# 1. Install dependencies
pip install websockets

# 2. Generate a test video (if you don't have one)
ffmpeg -f lavfi -i testsrc=duration=30:size=1280x720:rate=30 -f lavfi -i sine=frequency=1000:duration=30 -pix_fmt yuv420p -c:v libx264 -b:v 2M -c:a aac sample.mp4

# 3. Run complete demo with dashboard
# Terminal 1 - Start dashboard
python web/dashboard_server.py

# Terminal 2 - Start streaming server
python server/stream_server.py --input sample.mp4 --protocol rtp

# Terminal 3 - Start client
python client/stream_client.py --protocol rtp

# Then open browser to: http://localhost:8765/dashboard.html
```

### Quick Demo (Single Command)

```powershell
# Run demo mode to see the dashboard
python web/dashboard_server.py --demo
# Then open: http://localhost:8765/dashboard.html
```
