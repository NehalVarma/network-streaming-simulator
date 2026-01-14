#!/usr/bin/env python3
"""
FFmpeg-based Video Streaming Server
Supports both RTP (UDP) and HLS (HTTP) streaming protocols
"""

import argparse
import subprocess
import signal
import sys
import os
import time
from pathlib import Path
import threading
import http.server
import socketserver
import json

class StreamServer:
    def __init__(self, input_file, protocol='rtp', port=5004, hls_port=8080):
        self.input_file = input_file
        self.protocol = protocol.lower()
        self.port = port
        self.hls_port = hls_port
        self.process = None
        self.http_server = None
        self.http_thread = None
        
        # Validate input file
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        print(f"[STREAM SERVER] Initialized with:")
        print(f"  - Input: {input_file}")
        print(f"  - Protocol: {protocol.upper()}")
        print(f"  - Port: {port}")
        
    def start_rtp_stream(self):
        """Stream video using RTP over UDP"""
        print(f"\n[RTP SERVER] Starting RTP stream on port {self.port}...")
        print(f"[RTP SERVER] Stream URL: rtp://127.0.0.1:{self.port}")
        
        # FFmpeg command for RTP streaming
        cmd = [
            'ffmpeg',
            '-re',  # Read input at native frame rate
            '-i', self.input_file,
            '-c:v', 'libx264',  # H.264 codec
            '-preset', 'ultrafast',
            '-tune', 'zerolatency',
            '-b:v', '2M',  # 2 Mbps bitrate
            '-maxrate', '2M',
            '-bufsize', '4M',
            '-pix_fmt', 'yuv420p',
            '-g', '50',  # GOP size
            '-c:a', 'aac',
            '-b:a', '128k',
            '-ar', '44100',
            '-f', 'rtp',
            f'rtp://127.0.0.1:{self.port}'
        ]
        
        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            # Monitor stderr in a separate thread
            def log_output():
                for line in self.process.stderr:
                    if 'frame=' in line or 'bitrate=' in line:
                        print(f"[RTP SERVER] {line.strip()}")
            
            thread = threading.Thread(target=log_output, daemon=True)
            thread.start()
            
            print("[RTP SERVER] Stream started successfully!")
            print("[RTP SERVER] Waiting for client connections...")
            
            self.process.wait()
            
        except FileNotFoundError:
            print("[ERROR] FFmpeg not found. Please install FFmpeg:")
            print("  Windows: choco install ffmpeg")
            print("  Linux: sudo apt-get install ffmpeg")
            sys.exit(1)
        except Exception as e:
            print(f"[ERROR] Failed to start RTP stream: {e}")
            sys.exit(1)
    
    def start_hls_stream(self):
        """Stream video using HLS over HTTP"""
        print(f"\n[HLS SERVER] Starting HLS stream...")
        
        # Create HLS output directory
        hls_dir = Path('hls_output')
        hls_dir.mkdir(exist_ok=True)
        
        # Clean old HLS files
        for f in hls_dir.glob('*.ts'):
            f.unlink()
        for f in hls_dir.glob('*.m3u8'):
            f.unlink()
        
        print(f"[HLS SERVER] HLS segments will be stored in: {hls_dir.absolute()}")
        
        # FFmpeg command for HLS streaming
        cmd = [
            'ffmpeg',
            '-re',
            '-i', self.input_file,
            '-c:v', 'libx264',
            '-preset', 'veryfast',
            '-b:v', '2M',
            '-maxrate', '2M',
            '-bufsize', '4M',
            '-pix_fmt', 'yuv420p',
            '-g', '50',
            '-c:a', 'aac',
            '-b:a', '128k',
            '-ar', '44100',
            '-f', 'hls',
            '-hls_time', '2',  # 2-second segments
            '-hls_list_size', '10',
            '-hls_flags', 'delete_segments',
            '-hls_segment_filename', str(hls_dir / 'segment%03d.ts'),
            str(hls_dir / 'playlist.m3u8')
        ]
        
        try:
            # Start FFmpeg process
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            # Monitor stderr
            def log_output():
                for line in self.process.stderr:
                    if 'frame=' in line or 'Opening' in line:
                        print(f"[HLS SERVER] {line.strip()}")
            
            thread = threading.Thread(target=log_output, daemon=True)
            thread.start()
            
            # Wait for first segment
            time.sleep(3)
            
            # Start HTTP server for HLS delivery
            self.start_http_server(hls_dir)
            
            print(f"[HLS SERVER] Stream URL: http://127.0.0.1:{self.hls_port}/playlist.m3u8")
            print("[HLS SERVER] Stream started successfully!")
            
            self.process.wait()
            
        except FileNotFoundError:
            print("[ERROR] FFmpeg not found. Please install FFmpeg.")
            sys.exit(1)
        except Exception as e:
            print(f"[ERROR] Failed to start HLS stream: {e}")
            sys.exit(1)
    
    def start_http_server(self, directory):
        """Start HTTP server to serve HLS files"""
        os.chdir(directory)
        
        class CORSHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
            def end_headers(self):
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Cache-Control', 'no-cache')
                super().end_headers()
            
            def log_message(self, format, *args):
                # Suppress HTTP logs
                pass
        
        def run_server():
            with socketserver.TCPServer(("", self.hls_port), CORSHTTPRequestHandler) as httpd:
                self.http_server = httpd
                print(f"[HTTP SERVER] Serving HLS on http://127.0.0.1:{self.hls_port}/")
                httpd.serve_forever()
        
        self.http_thread = threading.Thread(target=run_server, daemon=True)
        self.http_thread.start()
    
    def start(self):
        """Start streaming based on selected protocol"""
        if self.protocol == 'rtp':
            self.start_rtp_stream()
        elif self.protocol == 'hls':
            self.start_hls_stream()
        else:
            print(f"[ERROR] Unsupported protocol: {self.protocol}")
            print("Supported protocols: rtp, hls")
            sys.exit(1)
    
    def stop(self):
        """Stop streaming server"""
        print("\n[STREAM SERVER] Shutting down...")
        if self.process:
            self.process.terminate()
            self.process.wait()
        if self.http_server:
            self.http_server.shutdown()
        print("[STREAM SERVER] Stopped.")

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print('\n\n[SIGNAL] Interrupt received, shutting down...')
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(
        description='FFmpeg-based Video Streaming Server',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Stream using RTP (UDP):
  python stream_server.py --input sample.mp4 --protocol rtp
  
  # Stream using HLS (HTTP):
  python stream_server.py --input sample.mp4 --protocol hls
  
  # Custom port:
  python stream_server.py --input sample.mp4 --protocol rtp --port 6000
        """
    )
    
    parser.add_argument('--input', required=True, help='Input video file path')
    parser.add_argument('--protocol', choices=['rtp', 'hls'], default='rtp',
                       help='Streaming protocol (default: rtp)')
    parser.add_argument('--port', type=int, default=5004,
                       help='RTP port (default: 5004)')
    parser.add_argument('--hls-port', type=int, default=8080,
                       help='HLS HTTP port (default: 8080)')
    
    args = parser.parse_args()
    
    # Register signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    # Create and start server
    server = StreamServer(
        input_file=args.input,
        protocol=args.protocol,
        port=args.port,
        hls_port=args.hls_port
    )
    
    try:
        server.start()
    except KeyboardInterrupt:
        server.stop()
    except Exception as e:
        print(f"[ERROR] {e}")
        server.stop()
        sys.exit(1)

if __name__ == '__main__':
    main()
