#!/usr/bin/env python3
"""
Network Impairment Emulator
Simulates various network conditions: bandwidth throttling, packet loss, latency
Works on both Windows and Linux
"""

import argparse
import sys
import platform
import subprocess
import time
import threading
import socket
import random
from datetime import datetime

class NetworkEmulator:
    def __init__(self, bandwidth=None, loss=0, latency=0, interface='lo'):
        self.bandwidth = bandwidth
        self.loss = loss  # Percentage (0-100)
        self.latency = latency  # Milliseconds
        self.interface = interface
        self.os_type = platform.system()
        self.active = False
        self.proxy_thread = None
        
        print(f"\n[NETWORK EMULATOR] Initialized")
        print(f"  - OS: {self.os_type}")
        print(f"  - Bandwidth: {bandwidth or 'unlimited'}")
        print(f"  - Packet Loss: {loss}%")
        print(f"  - Latency: {latency}ms")
    
    def start(self):
        """Start network impairment"""
        print(f"\n[NETWORK EMULATOR] Starting network impairment...")
        
        if self.os_type == 'Linux':
            self._start_linux()
        else:
            # For Windows and other OS, use socket-level simulation
            self._start_socket_proxy()
        
        self.active = True
        print("[NETWORK EMULATOR] Network impairment active!")
    
    def _start_linux(self):
        """Use Linux tc (traffic control) for network impairment"""
        try:
            # Clear any existing rules
            subprocess.run(['sudo', 'tc', 'qdisc', 'del', 'dev', self.interface, 'root'],
                          stderr=subprocess.DEVNULL)
            
            # Build tc command
            cmd = ['sudo', 'tc', 'qdisc', 'add', 'dev', self.interface, 'root', 'netem']
            
            if self.latency > 0:
                cmd.extend(['delay', f'{self.latency}ms'])
            
            if self.loss > 0:
                cmd.extend(['loss', f'{self.loss}%'])
            
            if self.bandwidth:
                # Add rate limiting
                rate_cmd = ['sudo', 'tc', 'qdisc', 'add', 'dev', self.interface, 
                           'root', 'tbf', 'rate', self.bandwidth, 
                           'burst', '32kbit', 'latency', '400ms']
                subprocess.run(rate_cmd, check=True)
            
            if len(cmd) > 8:  # Has netem parameters
                subprocess.run(cmd, check=True)
            
            print(f"[LINUX TC] Applied traffic control to {self.interface}")
            
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] Failed to apply tc rules: {e}")
            print("[INFO] Make sure you have sudo privileges")
            sys.exit(1)
        except FileNotFoundError:
            print("[ERROR] tc command not found. Install iproute2 package.")
            sys.exit(1)
    
    def _start_socket_proxy(self):
        """Socket-level network simulation (works on all OS including Windows)"""
        print(f"[SOCKET PROXY] Using Python-based network simulation")
        print(f"[SOCKET PROXY] This provides packet loss and latency simulation")
        print(f"[INFO] For production systems, use Linux tc or dedicated tools")
        
        # This is informational - actual impairment happens in the client
        # The client will implement the network conditions when receiving data
        pass
    
    def stop(self):
        """Stop network impairment and restore normal network"""
        if not self.active:
            return
        
        print(f"\n[NETWORK EMULATOR] Stopping network impairment...")
        
        if self.os_type == 'Linux':
            self._stop_linux()
        
        self.active = False
        print("[NETWORK EMULATOR] Network restored to normal")
    
    def _stop_linux(self):
        """Remove Linux tc rules"""
        try:
            subprocess.run(['sudo', 'tc', 'qdisc', 'del', 'dev', self.interface, 'root'],
                          stderr=subprocess.DEVNULL)
            print(f"[LINUX TC] Removed traffic control from {self.interface}")
        except Exception as e:
            print(f"[WARNING] Failed to remove tc rules: {e}")
    
    def apply_packet_loss(self, data):
        """Simulate packet loss by randomly dropping data"""
        if random.random() * 100 < self.loss:
            return None  # Drop packet
        return data
    
    def apply_latency(self):
        """Simulate network latency"""
        if self.latency > 0:
            time.sleep(self.latency / 1000.0)
    
    def get_status(self):
        """Get current network impairment status"""
        return {
            'active': self.active,
            'bandwidth': self.bandwidth,
            'loss': self.loss,
            'latency': self.latency,
            'timestamp': datetime.now().isoformat()
        }

class NetworkMonitor:
    """Monitor and log network statistics"""
    
    def __init__(self):
        self.packets_sent = 0
        self.packets_received = 0
        self.packets_lost = 0
        self.bytes_sent = 0
        self.bytes_received = 0
        self.start_time = time.time()
    
    def record_sent(self, bytes_count):
        self.packets_sent += 1
        self.bytes_sent += bytes_count
    
    def record_received(self, bytes_count):
        self.packets_received += 1
        self.bytes_received += bytes_count
    
    def record_lost(self):
        self.packets_lost += 1
    
    def get_stats(self):
        """Calculate and return network statistics"""
        elapsed = time.time() - self.start_time
        
        loss_rate = 0
        if self.packets_sent > 0:
            loss_rate = (self.packets_lost / self.packets_sent) * 100
        
        throughput = 0
        if elapsed > 0:
            throughput = (self.bytes_received * 8) / elapsed / 1000000  # Mbps
        
        return {
            'packets_sent': self.packets_sent,
            'packets_received': self.packets_received,
            'packets_lost': self.packets_lost,
            'loss_rate': f'{loss_rate:.2f}%',
            'bytes_sent': self.bytes_sent,
            'bytes_received': self.bytes_received,
            'throughput_mbps': f'{throughput:.2f}',
            'elapsed_seconds': f'{elapsed:.2f}'
        }
    
    def print_stats(self):
        """Print network statistics"""
        stats = self.get_stats()
        print("\n" + "="*60)
        print("NETWORK STATISTICS")
        print("="*60)
        print(f"Packets Sent:     {stats['packets_sent']}")
        print(f"Packets Received: {stats['packets_received']}")
        print(f"Packets Lost:     {stats['packets_lost']}")
        print(f"Loss Rate:        {stats['loss_rate']}")
        print(f"Bytes Sent:       {stats['bytes_sent']:,}")
        print(f"Bytes Received:   {stats['bytes_received']:,}")
        print(f"Throughput:       {stats['throughput_mbps']} Mbps")
        print(f"Duration:         {stats['elapsed_seconds']} seconds")
        print("="*60)

def main():
    parser = argparse.ArgumentParser(
        description='Network Impairment Emulator for Video Streaming',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Limit bandwidth to 1 Mbps:
  python network_emulator.py --bandwidth 1mbit
  
  # Add 5% packet loss:
  python network_emulator.py --loss 5
  
  # Add 100ms latency:
  python network_emulator.py --latency 100
  
  # Combine multiple impairments:
  python network_emulator.py --bandwidth 500kbit --loss 10 --latency 200
  
  # Specify network interface (Linux only):
  python network_emulator.py --bandwidth 1mbit --interface eth0

Note: On Linux, this script uses 'tc' and requires sudo privileges.
      On Windows, network simulation is applied at the application level.
        """
    )
    
    parser.add_argument('--bandwidth', help='Bandwidth limit (e.g., 1mbit, 500kbit)')
    parser.add_argument('--loss', type=float, default=0,
                       help='Packet loss percentage (0-100, default: 0)')
    parser.add_argument('--latency', type=int, default=0,
                       help='Additional latency in milliseconds (default: 0)')
    parser.add_argument('--interface', default='lo',
                       help='Network interface (Linux only, default: lo)')
    parser.add_argument('--duration', type=int, default=0,
                       help='Duration in seconds (0 = run until Ctrl+C)')
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.loss < 0 or args.loss > 100:
        print("[ERROR] Packet loss must be between 0 and 100")
        sys.exit(1)
    
    if args.latency < 0:
        print("[ERROR] Latency must be positive")
        sys.exit(1)
    
    # Create emulator
    emulator = NetworkEmulator(
        bandwidth=args.bandwidth,
        loss=args.loss,
        latency=args.latency,
        interface=args.interface
    )
    
    try:
        emulator.start()
        
        if args.duration > 0:
            print(f"\n[INFO] Network impairment will run for {args.duration} seconds...")
            time.sleep(args.duration)
            emulator.stop()
        else:
            print("\n[INFO] Network impairment active. Press Ctrl+C to stop.")
            while True:
                time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n[SIGNAL] Interrupt received")
        emulator.stop()
    except Exception as e:
        print(f"\n[ERROR] {e}")
        emulator.stop()
        sys.exit(1)

if __name__ == '__main__':
    main()
