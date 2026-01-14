#!/usr/bin/env python3
"""
Video Stream Client with Quality Metrics
Receives and plays video stream while measuring performance
"""

import argparse
import sys
import os
import time
import socket
import subprocess
import threading
import json
from datetime import datetime
from pathlib import Path

# Add utils to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils.metrics import MetricsCollector

class StreamClient:
    def __init__(self, protocol='rtp', host='127.0.0.1', port=5004,
                 bandwidth=None, loss=0, latency=0, output_file='metrics.json'):
        self.protocol = protocol.lower()
        self.host = host
        self.port = port
        self.bandwidth = bandwidth
        self.loss = loss
        self.latency = latency
        self.output_file = output_file
        
        # Initialize metrics collector
        self.metrics = MetricsCollector(protocol=protocol)
        
        # Network simulation (for non-Linux systems)
        self.simulate_network = (bandwidth is not None or loss > 0 or latency > 0)
        
        self.process = None
        self.running = False
        
        print(f"\n[STREAM CLIENT] Initialized")
        print(f"  - Protocol: {protocol.upper()}")
        print(f"  - Server: {host}:{port}")
        if self.simulate_network:
            print(f"  - Network Simulation: ON")
            print(f"    * Bandwidth: {bandwidth or 'unlimited'}")
            print(f"    * Packet Loss: {loss}%")
            print(f"    * Latency: {latency}ms")
    
    def start(self):
        """Start receiving and playing stream"""
        print(f"\n[STREAM CLIENT] Starting {self.protocol.upper()} client...")
        
        self.metrics.start()
        
        if self.protocol == 'rtp':
            self._start_rtp_client()
        elif self.protocol == 'hls':
            self._start_hls_client()
        else:
            print(f"[ERROR] Unsupported protocol: {self.protocol}")
            sys.exit(1)
    
    def _start_rtp_client(self):
        """Receive RTP stream"""
        print(f"[RTP CLIENT] Connecting to RTP stream at rtp://{self.host}:{self.port}")
        
        # Create SDP file for RTP stream
        sdp_content = f"""v=0
o=- 0 0 IN IP4 {self.host}
s=Stream
c=IN IP4 {self.host}
t=0 0
m=video {self.port} RTP/AVP 96
a=rtpmap:96 H264/90000
"""
        
        sdp_file = Path('stream.sdp')
        sdp_file.write_text(sdp_content)
        
        print(f"[RTP CLIENT] Created SDP file: {sdp_file.absolute()}")
        
        # FFplay command to receive and play RTP stream
        cmd = [
            'ffplay',
            '-protocol_whitelist', 'file,rtp,udp',
            '-i', str(sdp_file),
            '-fflags', 'nobuffer',
            '-flags', 'low_delay',
            '-framedrop',
            '-sync', 'ext',
            '-vf', 'setpts=N/30/TB'  # Force 30fps display
        ]
        
        self._run_player(cmd)
    
    def _start_hls_client(self):
        """Receive HLS stream"""
        url = f"http://{self.host}:{self.port}/playlist.m3u8"
        print(f"[HLS CLIENT] Connecting to HLS stream at {url}")
        
        # FFplay command for HLS
        cmd = [
            'ffplay',
            '-i', url,
            '-fflags', 'nobuffer',
            '-flags', 'low_delay',
            '-framedrop'
        ]
        
        self._run_player(cmd)
    
    def _run_player(self, cmd):
        """Run video player and collect metrics"""
        try:
            self.running = True
            
            # Start metrics collection thread
            metrics_thread = threading.Thread(target=self._collect_metrics, daemon=True)
            metrics_thread.start()
            
            print(f"[STREAM CLIENT] Starting video player...")
            print(f"[STREAM CLIENT] Press 'q' in the player window to stop\n")
            
            # Run ffplay
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            # Monitor stderr for stats
            def log_output():
                buffer_events = 0
                for line in self.process.stderr:
                    # Parse FFmpeg output for metrics
                    if 'frame=' in line:
                        # Extract frame info
                        parts = line.split()
                        for i, part in enumerate(parts):
                            if part == 'frame=' and i + 1 < len(parts):
                                try:
                                    frame_num = int(parts[i + 1])
                                    self.metrics.record_frame(frame_num)
                                except ValueError:
                                    pass
                            elif 'kb/s' in part or 'kbits/s' in part:
                                try:
                                    bitrate = float(part.replace('kb/s', '').replace('kbits/s', ''))
                                    self.metrics.record_bitrate(bitrate)
                                except ValueError:
                                    pass
                    
                    # Detect buffering
                    if 'speed=' in line and 'speed=N/A' in line:
                        buffer_events += 1
                        if buffer_events > 3:  # Threshold for rebuffering
                            self.metrics.record_rebuffer()
                            buffer_events = 0
                            print("[METRICS] Rebuffering detected!")
            
            thread = threading.Thread(target=log_output, daemon=True)
            thread.start()
            
            # Wait for completion
            self.process.wait()
            
        except FileNotFoundError:
            print("[ERROR] FFplay not found. Please install FFmpeg:")
            print("  Windows: choco install ffmpeg")
            print("  Linux: sudo apt-get install ffmpeg")
            sys.exit(1)
        except Exception as e:
            print(f"[ERROR] Playback failed: {e}")
            sys.exit(1)
        finally:
            self.running = False
            self._save_metrics()
    
    def _collect_metrics(self):
        """Collect metrics periodically"""
        while self.running:
            time.sleep(1)
            
            # Get current metrics
            stats = self.metrics.get_stats()
            
            # Print live stats
            if stats['frames_received'] > 0:
                print(f"\r[METRICS] Frames: {stats['frames_received']} | "
                      f"Dropped: {stats['frames_dropped']} | "
                      f"Bitrate: {stats['avg_bitrate']:.2f} kbps | "
                      f"Rebuffers: {stats['rebuffer_count']}", end='')
    
    def _save_metrics(self):
        """Save metrics to file and print summary"""
        print("\n\n[STREAM CLIENT] Stream ended. Generating report...")
        
        # Stop metrics collection
        self.metrics.stop()
        
        # Get final statistics
        stats = self.metrics.get_stats()
        
        # Print summary
        self.metrics.print_summary()
        
        # Save to JSON
        output_path = Path(self.output_file)
        with open(output_path, 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"\n[METRICS] Detailed metrics saved to: {output_path.absolute()}")
    
    def stop(self):
        """Stop client"""
        print("\n[STREAM CLIENT] Stopping...")
        self.running = False
        if self.process:
            self.process.terminate()
            self.process.wait()

def main():
    parser = argparse.ArgumentParser(
        description='Video Stream Client with Quality Metrics',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Receive RTP stream:
  python stream_client.py --protocol rtp
  
  # Receive HLS stream:
  python stream_client.py --protocol hls --port 8080
  
  # Simulate network conditions:
  python stream_client.py --protocol rtp --loss 5 --latency 100
  
  # Custom server:
  python stream_client.py --protocol hls --host 192.168.1.100 --port 8080
        """
    )
    
    parser.add_argument('--protocol', choices=['rtp', 'hls'], default='rtp',
                       help='Streaming protocol (default: rtp)')
    parser.add_argument('--host', default='127.0.0.1',
                       help='Server host (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=5004,
                       help='Server port (default: 5004 for RTP, 8080 for HLS)')
    parser.add_argument('--bandwidth', help='Simulate bandwidth limit (e.g., 1mbit)')
    parser.add_argument('--loss', type=float, default=0,
                       help='Simulate packet loss percentage (0-100)')
    parser.add_argument('--latency', type=int, default=0,
                       help='Simulate latency in milliseconds')
    parser.add_argument('--output', default='metrics.json',
                       help='Output file for metrics (default: metrics.json)')
    
    args = parser.parse_args()
    
    # Auto-adjust port for HLS if not specified
    if args.protocol == 'hls' and args.port == 5004:
        args.port = 8080
    
    # Create client
    client = StreamClient(
        protocol=args.protocol,
        host=args.host,
        port=args.port,
        bandwidth=args.bandwidth,
        loss=args.loss,
        latency=args.latency,
        output_file=args.output
    )
    
    try:
        client.start()
    except KeyboardInterrupt:
        client.stop()
    except Exception as e:
        print(f"\n[ERROR] {e}")
        client.stop()
        sys.exit(1)

if __name__ == '__main__':
    main()
