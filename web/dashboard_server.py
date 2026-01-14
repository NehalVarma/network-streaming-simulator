#!/usr/bin/env python3
"""
WebSocket Server for Real-time Dashboard Updates
Streams metrics to the web dashboard
"""

import asyncio
import websockets
import json
import time
import os
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

class DashboardServer:
    def __init__(self, host='localhost', port=8765, metrics_file='metrics.json'):
        self.host = host
        self.port = port
        self.metrics_file = Path(metrics_file)
        self.clients = set()
        self.running = False
        
        print(f"[DASHBOARD SERVER] Initialized")
        print(f"  - Host: {host}:{port}")
        print(f"  - Metrics file: {metrics_file}")
    
    async def register(self, websocket):
        """Register new client connection"""
        self.clients.add(websocket)
        client_count = len(self.clients)
        print(f"[DASHBOARD] Client connected. Total clients: {client_count}")
        
        # Send welcome message
        await websocket.send(json.dumps({
            'type': 'welcome',
            'message': 'Connected to streaming metrics server',
            'timestamp': datetime.now().isoformat()
        }))
    
    async def unregister(self, websocket):
        """Unregister client connection"""
        self.clients.discard(websocket)
        client_count = len(self.clients)
        print(f"[DASHBOARD] Client disconnected. Total clients: {client_count}")
    
    async def send_metrics(self, metrics):
        """Send metrics to all connected clients"""
        if self.clients:
            message = json.dumps(metrics)
            # Send to all clients
            websockets.broadcast(self.clients, message)
    
    async def handle_client(self, websocket):
        """Handle individual client connection"""
        await self.register(websocket)
        try:
            async for message in websocket:
                # Handle incoming messages from clients if needed
                try:
                    data = json.loads(message)
                    print(f"[DASHBOARD] Received from client: {data}")
                except json.JSONDecodeError:
                    print(f"[DASHBOARD] Invalid JSON received: {message}")
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            await self.unregister(websocket)
    
    async def monitor_metrics(self):
        """Monitor metrics file and broadcast updates"""
        print("[DASHBOARD] Starting metrics monitor...")
        
        last_mtime = 0
        last_data = {}
        
        while self.running:
            try:
                # Check if metrics file exists and has been updated
                if self.metrics_file.exists():
                    current_mtime = self.metrics_file.stat().st_mtime
                    
                    if current_mtime > last_mtime:
                        # File has been updated, read new metrics
                        with open(self.metrics_file, 'r') as f:
                            metrics = json.load(f)
                        
                        # Add timestamp
                        metrics['server_timestamp'] = datetime.now().isoformat()
                        
                        # Send to all clients
                        await self.send_metrics(metrics)
                        
                        last_mtime = current_mtime
                        last_data = metrics
                        
                        print(f"[DASHBOARD] Broadcasted metrics to {len(self.clients)} client(s)")
                    
                    # Also send periodic updates even if file hasn't changed
                    # This keeps the connection alive and updates timestamps
                    elif last_data and len(self.clients) > 0:
                        # Send last known data with updated timestamp
                        last_data['server_timestamp'] = datetime.now().isoformat()
                        await self.send_metrics(last_data)
                
                else:
                    # Metrics file doesn't exist yet, send placeholder
                    if len(self.clients) > 0:
                        placeholder = {
                            'protocol': 'waiting',
                            'duration_seconds': 0,
                            'frames_received': 0,
                            'frames_dropped': 0,
                            'frame_drop_rate': 0,
                            'rebuffer_count': 0,
                            'total_buffering_time': 0,
                            'rebuffer_ratio': 0,
                            'avg_bitrate': 0,
                            'effective_bitrate': 0,
                            'bytes_received': 0,
                            'events': [],
                            'server_timestamp': datetime.now().isoformat(),
                            'status': 'waiting_for_stream'
                        }
                        await self.send_metrics(placeholder)
                
                # Wait before next check
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"[ERROR] Metrics monitor error: {e}")
                await asyncio.sleep(1)
    
    async def start_server(self):
        """Start WebSocket server"""
        self.running = True
        
        print(f"\n[DASHBOARD SERVER] Starting WebSocket server...")
        print(f"[DASHBOARD SERVER] ws://{self.host}:{self.port}")
        print(f"[DASHBOARD SERVER] Open dashboard at: http://localhost:{self.port}/dashboard.html\n")
        
        # Start WebSocket server
        async with websockets.serve(self.handle_client, self.host, self.port):
            # Start metrics monitor
            monitor_task = asyncio.create_task(self.monitor_metrics())
            
            print("[DASHBOARD SERVER] Server is running!")
            print("[DASHBOARD SERVER] Press Ctrl+C to stop\n")
            
            # Run forever
            try:
                await asyncio.Future()  # Run forever
            except KeyboardInterrupt:
                print("\n[DASHBOARD SERVER] Shutting down...")
                self.running = False
                monitor_task.cancel()
    
    async def simulate_stream(self):
        """Simulate streaming data for testing (demo mode)"""
        print("[DEMO MODE] Generating simulated streaming data...")
        
        frames = 0
        dropped = 0
        rebuffers = 0
        start_time = time.time()
        
        while self.running:
            # Generate realistic metrics
            frames += int(30 + (5 * (0.5 - asyncio.get_event_loop().time() % 1)))
            dropped += int(frames * 0.02)  # 2% drop rate
            
            if asyncio.get_event_loop().time() % 10 < 0.1:
                rebuffers += 1
            
            elapsed = time.time() - start_time
            
            metrics = {
                'protocol': 'rtp',
                'duration_seconds': round(elapsed, 2),
                'frames_received': frames,
                'frames_dropped': dropped,
                'frame_drop_rate': round((dropped / max(frames, 1)) * 100, 2),
                'rebuffer_count': rebuffers,
                'total_buffering_time': rebuffers * 1.5,
                'rebuffer_ratio': round((rebuffers * 1.5 / max(elapsed, 1)) * 100, 2),
                'avg_bitrate': round(1800 + (200 * (0.5 - asyncio.get_event_loop().time() % 1)), 2),
                'effective_bitrate': round(1750 + (150 * (0.5 - asyncio.get_event_loop().time() % 1)), 2),
                'bytes_received': int(frames * 8000),
                'events': [
                    {
                        'timestamp': time.time(),
                        'time_str': datetime.now().isoformat(),
                        'type': 'stream_started',
                        'data': {}
                    }
                ],
                'server_timestamp': datetime.now().isoformat(),
                'status': 'streaming'
            }
            
            # Save to file
            with open(self.metrics_file, 'w') as f:
                json.dump(metrics, f, indent=2)
            
            await asyncio.sleep(1)

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='WebSocket Server for Video Streaming Dashboard',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start dashboard server:
  python dashboard_server.py
  
  # Custom port:
  python dashboard_server.py --port 9000
  
  # Demo mode (simulated data):
  python dashboard_server.py --demo
  
  # Monitor specific metrics file:
  python dashboard_server.py --metrics-file /path/to/metrics.json

Then open http://localhost:8765/dashboard.html in your browser
        """
    )
    
    parser.add_argument('--host', default='localhost',
                       help='Server host (default: localhost)')
    parser.add_argument('--port', type=int, default=8765,
                       help='Server port (default: 8765)')
    parser.add_argument('--metrics-file', default='metrics.json',
                       help='Metrics file to monitor (default: metrics.json)')
    parser.add_argument('--demo', action='store_true',
                       help='Run in demo mode with simulated data')
    
    args = parser.parse_args()
    
    # Create server
    server = DashboardServer(
        host=args.host,
        port=args.port,
        metrics_file=args.metrics_file
    )
    
    try:
        # Run server
        if args.demo:
            print("\n" + "="*60)
            print("DEMO MODE - Simulating streaming data")
            print("="*60 + "\n")
            
            async def run_demo():
                server_task = asyncio.create_task(server.start_server())
                demo_task = asyncio.create_task(server.simulate_stream())
                await asyncio.gather(server_task, demo_task)
            
            asyncio.run(run_demo())
        else:
            asyncio.run(server.start_server())
    
    except KeyboardInterrupt:
        print("\n[DASHBOARD SERVER] Stopped by user")
    except Exception as e:
        print(f"[ERROR] Server error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
