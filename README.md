# Network-Aware Video Streaming Simulator

A comprehensive Python-based video streaming simulator that demonstrates how network conditions (packet loss, bandwidth throttling, latency) affect video playback quality. Perfect for understanding real-world streaming challenges in video engineering.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-required-green.svg)](https://ffmpeg.org/)

## 🎯 Project Overview

This simulator recreates real-world network impairments to study their effects on video streaming quality. It supports both UDP (RTP) and HTTP-based (HLS) streaming protocols, allowing comparison of how different protocols handle network degradation.

### Key Features

✅ **Multi-Protocol Support**: RTP (UDP) and HLS (HTTP/TCP)  
✅ **Network Impairment Simulation**: Bandwidth throttling, packet loss, latency injection  
✅ **Real-time Metrics**: Frame drops, buffering events, bitrate tracking  
✅ **Quality Assessment**: Automated quality scoring and analysis  
✅ **Professional Reporting**: Detailed JSON/CSV exports with technical insights  
✅ **Web Dashboard**: Real-time visualization of streaming metrics  

---

## 🏗️ Architecture

```
┌─────────────────┐
│  Video Source   │
│  (MP4/Any)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ FFmpeg Stream   │ ◄── Encodes and streams video
│    Server       │     (RTP/UDP or HLS/HTTP)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    Network      │ ◄── Simulates impairments:
│   Emulator      │     • Bandwidth limits
└────────┬────────┘     • Packet loss
         │              • Latency
         ▼
┌─────────────────┐
│ Stream Client   │ ◄── Receives & plays video
│  + Metrics      │     Measures quality metrics
└─────────────────┘
```

---

## 📋 Prerequisites

### Required Software

1. **Python 3.8+**
   ```bash
   python --version
   ```

2. **FFmpeg** (with FFplay)
   - **Windows**: 
     ```bash
     choco install ffmpeg
     ```
     Or download from [ffmpeg.org](https://ffmpeg.org/download.html)
   
   - **Linux**:
     ```bash
     sudo apt-get update
     sudo apt-get install ffmpeg
     ```
   
   - **macOS**:
     ```bash
     brew install ffmpeg
     ```

3. **Linux Traffic Control** (Optional - for advanced network simulation on Linux)
   ```bash
   sudo apt-get install iproute2
   ```

---

## 🚀 Quick Start

### 1. Clone/Download the Project

```bash
cd network-streaming-simulator
```

### 2. Project Structure

```
network-streaming-simulator/
├── server/
│   └── stream_server.py          # FFmpeg-based streaming server
├── network/
│   └── network_emulator.py       # Network impairment simulator
├── client/
│   └── stream_client.py          # Video client with metrics
├── utils/
│   └── metrics.py                # Metrics collection & analysis
├── web/
│   ├── dashboard.html            # Real-time web dashboard
│   └── dashboard_server.py       # WebSocket server for live data
├── samples/
│   └── (place your test videos here)
└── README.md
```

### 3. Prepare Test Video

Place a sample video file (MP4, MKV, etc.) in the project directory or `samples/` folder.

**Don't have a test video?** Generate one:
```bash
# Create a 30-second test pattern video (requires FFmpeg)
ffmpeg -f lavfi -i testsrc=duration=30:size=1280x720:rate=30 \
       -f lavfi -i sine=frequency=1000:duration=30 \
       -pix_fmt yuv420p -c:v libx264 -b:v 2M -c:a aac sample.mp4
```

---

## 💻 Usage Examples

### Example 1: Basic RTP Streaming (No Impairment)

**Terminal 1** - Start the server:
```bash
python server/stream_server.py --input sample.mp4 --protocol rtp
```

**Terminal 2** - Start the client:
```bash
python client/stream_client.py --protocol rtp
```

**Expected Result**: Smooth playback, minimal frame drops

---

### Example 2: Simulate Packet Loss (UDP/RTP)

**Terminal 1** - Server:
```bash
python server/stream_server.py --input sample.mp4 --protocol rtp
```

**Terminal 2** - Client with 5% packet loss:
```bash
python client/stream_client.py --protocol rtp --loss 5
```

**Expected Result**: Frame drops, possible visual artifacts

**Why?** UDP doesn't retransmit lost packets, so each lost packet = lost frames.

---

### Example 3: Bandwidth Throttling (HLS)

**Terminal 1** - Server:
```bash
python server/stream_server.py --input sample.mp4 --protocol hls
```

**Terminal 2** - Client (normal):
```bash
python client/stream_client.py --protocol hls --port 8080
```

**On Linux** - Simulate 1 Mbps bandwidth limit:
```bash
# Terminal 3
sudo python network/network_emulator.py --bandwidth 1mbit --interface lo
```

**Expected Result**: Rebuffering events, slower playback startup

**Why?** HLS downloads video segments. Limited bandwidth = slower downloads = buffering.

---

### Example 4: Combined Network Stress Test

Simulate a challenging mobile network:

```bash
# Terminal 1 - Server
python server/stream_server.py --input sample.mp4 --protocol rtp

# Terminal 2 - Client with multiple impairments
python client/stream_client.py --protocol rtp --loss 10 --latency 200
```

**Simulation**: 10% packet loss + 200ms latency  
**Expected Result**: Significant quality degradation, frequent frame drops

---

### Example 5: Compare TCP vs UDP

**UDP (RTP)** - Low latency, no recovery:
```bash
python server/stream_server.py --input sample.mp4 --protocol rtp
python client/stream_client.py --protocol rtp --loss 5
```

**TCP (HLS)** - Reliable, higher latency:
```bash
python server/stream_server.py --input sample.mp4 --protocol hls
python client/stream_client.py --protocol hls --port 8080 --loss 5
```

**Observe**: 
- RTP: Frame drops but playback continues
- HLS: Less frame loss but potential rebuffering

---

## 📊 Real-Time Web Dashboard

Monitor streaming metrics in real-time through a web interface:

### Starting the Dashboard

**Terminal 1** - Start metrics WebSocket server:
```bash
python web/dashboard_server.py
```

**Terminal 2** - Start stream server:
```bash
python server/stream_server.py --input sample.mp4 --protocol rtp
```

**Terminal 3** - Start client (with dashboard mode):
```bash
python client/stream_client.py --protocol rtp
```

**Open Browser**: Navigate to `http://localhost:8765/dashboard.html`

### Dashboard Features

- 📈 **Live Frame Rate Graph**: Real-time frame delivery
- 📊 **Bitrate Chart**: Current and average bitrate
- ⏸️ **Buffer Status**: Rebuffering events visualization
- 🔴 **Frame Drop Indicator**: Live quality assessment
- 📉 **Network Stats**: Packet loss, latency, throughput

---

## 📈 Understanding Metrics

### Key Metrics Explained

| Metric | Description | Good Value | Poor Value |
|--------|-------------|------------|------------|
| **Frame Drop Rate** | % of frames lost during transmission | < 1% | > 10% |
| **Rebuffer Count** | Number of times playback paused to buffer | 0-1 | > 5 |
| **Rebuffer Ratio** | % of time spent buffering vs playing | < 5% | > 20% |
| **Initial Buffering** | Time to first frame (startup delay) | < 2s | > 5s |
| **Effective Bitrate** | Actual data rate achieved | Near target | << target |

### Quality Score Calculation

```python
Score = 100
Score -= (Frame Drop Rate × 2)      # Frame drops hurt quality
Score -= (Rebuffer Count × 5)       # Rebuffering is very noticeable
Score -= (Rebuffer Ratio)           # Time wasted buffering
```

**90-100**: 🟢 Excellent  
**70-89**: 🟡 Good  
**50-69**: 🟠 Fair  
**< 50**: 🔴 Poor

---

## 🧠 Technical Deep Dive

### How Packet Loss Affects UDP vs TCP

#### UDP/RTP Streaming
```
Packet Loss → Immediate Frame Loss → Visual Artifacts
```
- **No retransmission**: Lost packets are gone forever
- **Low latency**: No waiting for retransmits
- **Best for**: Live streaming, real-time communication
- **Metric to watch**: Frame drop rate

#### TCP/HLS Streaming
```
Packet Loss → Retransmission → Buffering → Eventual Recovery
```
- **Reliable delivery**: Lost packets are retransmitted
- **Higher latency**: Waiting for retransmits
- **Best for**: VOD (Video on Demand), quality-critical content
- **Metric to watch**: Rebuffer count and duration

### Why Bandwidth Throttling Causes Buffering

1. **Video bitrate** = Data rate needed (e.g., 2 Mbps)
2. **Network bandwidth** = Available data rate (e.g., 1 Mbps)
3. **When bitrate > bandwidth**: Buffer depletes faster than it fills
4. **Result**: Playback catches up to download → rebuffering

**Equation**:
```
Buffer Level = Download Rate - Playback Rate
If negative → Rebuffering occurs
```

### Difference Between Live Streaming and VOD Buffering

#### Live Streaming (RTP)
- **Buffer size**: Small (< 1 second)
- **Goal**: Minimize latency
- **On underrun**: Skip frames, continue playing
- **User impact**: Choppy video but stays "live"

#### VOD (HLS)
- **Buffer size**: Large (5-30 seconds)
- **Goal**: Smooth playback
- **On underrun**: Pause and rebuffer
- **User impact**: Interruption but better quality when playing

### What Engineers Monitor in Production

Real streaming systems (YouTube, Netflix, Twitch) monitor:

1. **Startup Time** (Time to First Byte - TTFB)
2. **Rebuffer Ratio** (% of session spent buffering)
3. **Video Start Failures** (% of failed playback attempts)
4. **Average Bitrate** (quality tier distribution)
5. **Concurrent Viewer Count** (load metrics)
6. **CDN Performance** (origin vs edge performance)
7. **Adaptive Bitrate Switches** (quality changes per session)
8. **Player Errors** (error codes and frequency)

**Industry Benchmarks**:
- Netflix: < 1% rebuffer ratio target
- YouTube: < 2s startup time for 90th percentile
- Twitch: < 3s glass-to-glass latency for low-latency mode

---

## 🔬 Experiments to Try

### Experiment 1: Find the Breaking Point
Gradually increase packet loss:
```bash
# 0%, 1%, 5%, 10%, 20%, 50%
python client/stream_client.py --protocol rtp --loss X
```
**Question**: At what loss % does video become unwatchable?

### Experiment 2: Bandwidth vs Quality
Test different bandwidth limits:
```bash
# 5mbit, 2mbit, 1mbit, 500kbit, 100kbit
python network/network_emulator.py --bandwidth Xmbit
```
**Question**: What's the minimum bandwidth for acceptable quality?

### Experiment 3: Latency Impact
Add increasing latency:
```bash
# 0ms, 50ms, 100ms, 200ms, 500ms, 1000ms
python client/stream_client.py --protocol rtp --latency X
```
**Question**: How does latency affect real-time streaming?

### Experiment 4: Protocol Comparison
Run same test with RTP vs HLS:
```bash
# Test conditions: 5% loss, 100ms latency
# Compare frame drops vs rebuffering
```

---

## 📁 Output Files

### metrics.json
Complete metrics export:
```json
{
  "protocol": "rtp",
  "duration_seconds": 30.5,
  "frames_received": 915,
  "frames_dropped": 45,
  "frame_drop_rate": 4.69,
  "rebuffer_count": 2,
  "avg_bitrate": 1950.5,
  "events": [...]
}
```

### Sample Metrics Report
```
==========================================
VIDEO STREAMING QUALITY REPORT
==========================================

📊 GENERAL
  Protocol:          RTP
  Duration:          30.24 seconds
  Bytes Received:    7,456,832 bytes

🎬 FRAME STATISTICS
  Frames Received:   915
  Frames Dropped:    45
  Drop Rate:         4.69%
  Quality:           🟡 GOOD

⏸️  BUFFERING ANALYSIS
  Rebuffer Events:   2
  Total Rebuffering: 1.5 seconds
  Rebuffer Ratio:    4.96%
  Status:            🟡 OCCASIONAL

📡 BITRATE
  Average:           1950.50 kbps
  Effective:         1972.34 kbps

⭐ OVERALL EXPERIENCE SCORE
  Score: 75.4/100
  🟡 GOOD - Minor quality issues

💡 TECHNICAL INSIGHTS:
  ℹ️  UDP/RTP Protocol Characteristics:
     → No retransmission of lost packets
     → Lower latency but potential quality loss
     → Frame drops indicate packet loss
==========================================
```

---

## 🐛 Troubleshooting

### FFmpeg Not Found
```
Error: ffmpeg: command not found
```
**Solution**: Install FFmpeg (see Prerequisites section)

### Permission Denied (Linux tc)
```
Error: Operation not permitted
```
**Solution**: Run network emulator with sudo:
```bash
sudo python network/network_emulator.py --bandwidth 1mbit
```

### Port Already in Use
```
Error: Address already in use
```
**Solution**: 
- Kill existing process: `netstat -ano | findstr :5004` (Windows) or `lsof -i :5004` (Linux)
- Or use different port: `--port 5005`

### No Video Playback
- Ensure server is running first
- Check firewall settings
- Verify video file exists and is valid
- Try with test pattern video (see Quick Start)

---

## 🎓 Learning Outcomes

After using this simulator, you'll understand:

✅ How network conditions directly impact streaming quality  
✅ The tradeoffs between UDP and TCP for video streaming  
✅ Why buffering happens and how to diagnose it  
✅ Key metrics used in production streaming systems  
✅ How to measure and quantify video quality  
✅ The importance of adaptive bitrate streaming (ABR)  

---

## 🚀 Advanced Features (Future Enhancements)

- [ ] Adaptive Bitrate (ABR) simulation
- [ ] Multiple quality levels
- [ ] Client-side buffer management visualization
- [ ] Network trace replay (pcap files)
- [ ] Machine learning-based quality prediction
- [ ] Multi-client load testing
- [ ] WebRTC support

---

## 📚 References & Resources

### Video Streaming Standards
- [HLS Specification (RFC 8216)](https://tools.ietf.org/html/rfc8216)
- [RTP Specification (RFC 3550)](https://tools.ietf.org/html/rfc3550)
- [MPEG-DASH](https://mpeg.chiariglione.org/standards/mpeg-dash)

### Quality Metrics
- [ITU-T P.1203 - Video Quality Assessment](https://www.itu.int/rec/T-REC-P.1203)
- [Netflix Tech Blog - Video Quality](https://netflixtechblog.com/)
- [YouTube Engineering Blog](https://youtube-eng.googleblog.com/)

### Tools & Libraries
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- [Video.js Player](https://videojs.com/)
- [Linux Traffic Control (tc)](https://man7.org/linux/man-pages/man8/tc.8.html)

---

## 🤝 Contributing

This is an educational project. Suggestions for improvement:
1. Add more network scenarios
2. Improve metrics visualization
3. Add support for additional protocols (WebRTC, RTMP)
4. Create automated test suites

---

## 📄 License

This project is open-source and available for educational purposes.

---

## 👤 Author

**Video Engineer Portfolio Project**  
Demonstrating expertise in:
- Video streaming protocols
- Network performance analysis
- Quality metrics and measurement
- Real-time system debugging

---

## 🏆 Resume Highlights

**Key Achievements**:
- ✅ Implemented multi-protocol video streaming (RTP, HLS)
- ✅ Built network impairment simulation for quality testing
- ✅ Developed comprehensive metrics collection system
- ✅ Created real-time monitoring dashboard
- ✅ Automated quality assessment and reporting

**Technical Skills Demonstrated**:
- Python, FFmpeg, WebSocket, HTTP/TCP/UDP protocols
- Video codecs (H.264), streaming formats (HLS, RTP)
- Network engineering (packet loss, bandwidth, latency)
- Data analysis and visualization
- Performance monitoring and optimization

---

**⭐ If this project helped you, consider starring it on GitHub!**

**📧 Questions?** Open an issue or reach out!

---

*Built with ❤️ for aspiring Video Engineers*
