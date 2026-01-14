#!/usr/bin/env python3
"""
Metrics Collection and Analysis for Video Streaming
Tracks quality metrics: buffering, frame drops, bitrate, latency
"""

import time
import json
from datetime import datetime
from collections import deque
import statistics

class MetricsCollector:
    """Collect and analyze video streaming metrics"""
    
    def __init__(self, protocol='rtp'):
        self.protocol = protocol
        self.start_time = None
        self.end_time = None
        
        # Video metrics
        self.frames_received = 0
        self.frames_dropped = 0
        self.last_frame_num = 0
        
        # Buffering metrics
        self.buffering_start_time = None
        self.total_buffering_time = 0
        self.rebuffer_count = 0
        self.initial_buffering_time = None
        
        # Bitrate tracking
        self.bitrate_samples = deque(maxlen=100)  # Last 100 samples
        self.bytes_received = 0
        
        # Latency tracking
        self.latency_samples = deque(maxlen=50)
        
        # Event log
        self.events = []
        
        print("[METRICS] Metrics collector initialized")
    
    def start(self):
        """Start metrics collection"""
        self.start_time = time.time()
        self.log_event("stream_started", {"protocol": self.protocol})
        print(f"[METRICS] Collection started at {datetime.now().strftime('%H:%M:%S')}")
    
    def stop(self):
        """Stop metrics collection"""
        self.end_time = time.time()
        self.log_event("stream_stopped")
        print(f"[METRICS] Collection stopped at {datetime.now().strftime('%H:%M:%S')}")
    
    def log_event(self, event_type, data=None):
        """Log an event with timestamp"""
        event = {
            'timestamp': time.time(),
            'time_str': datetime.now().isoformat(),
            'type': event_type,
            'data': data or {}
        }
        self.events.append(event)
    
    def record_frame(self, frame_number):
        """Record received frame"""
        self.frames_received += 1
        
        # Detect dropped frames
        if self.last_frame_num > 0:
            expected_frame = self.last_frame_num + 1
            if frame_number > expected_frame:
                dropped = frame_number - expected_frame
                self.frames_dropped += dropped
                self.log_event("frames_dropped", {"count": dropped})
        
        self.last_frame_num = frame_number
    
    def record_bitrate(self, bitrate_kbps):
        """Record bitrate sample"""
        self.bitrate_samples.append(bitrate_kbps)
    
    def record_bytes(self, bytes_count):
        """Record received bytes"""
        self.bytes_received += bytes_count
    
    def record_rebuffer(self):
        """Record a rebuffering event"""
        if self.buffering_start_time is None:
            self.buffering_start_time = time.time()
            self.rebuffer_count += 1
            self.log_event("rebuffer_start", {"count": self.rebuffer_count})
    
    def record_buffer_end(self):
        """Record end of buffering"""
        if self.buffering_start_time:
            duration = time.time() - self.buffering_start_time
            self.total_buffering_time += duration
            self.log_event("rebuffer_end", {"duration": duration})
            self.buffering_start_time = None
    
    def record_initial_buffer(self, duration):
        """Record initial buffering time"""
        self.initial_buffering_time = duration
        self.log_event("initial_buffering", {"duration": duration})
    
    def record_latency(self, latency_ms):
        """Record latency sample"""
        self.latency_samples.append(latency_ms)
    
    def get_stats(self):
        """Calculate and return current statistics"""
        elapsed = 0
        if self.start_time:
            end = self.end_time or time.time()
            elapsed = end - self.start_time
        
        # Calculate averages
        avg_bitrate = 0
        if self.bitrate_samples:
            avg_bitrate = statistics.mean(self.bitrate_samples)
        
        avg_latency = 0
        if self.latency_samples:
            avg_latency = statistics.mean(self.latency_samples)
        
        # Calculate frame drop rate
        total_frames = self.frames_received + self.frames_dropped
        drop_rate = 0
        if total_frames > 0:
            drop_rate = (self.frames_dropped / total_frames) * 100
        
        # Calculate rebuffer ratio
        rebuffer_ratio = 0
        if elapsed > 0:
            rebuffer_ratio = (self.total_buffering_time / elapsed) * 100
        
        # Effective bitrate from bytes
        effective_bitrate = 0
        if elapsed > 0 and self.bytes_received > 0:
            effective_bitrate = (self.bytes_received * 8) / elapsed / 1000  # kbps
        
        return {
            'protocol': self.protocol,
            'duration_seconds': round(elapsed, 2),
            'frames_received': self.frames_received,
            'frames_dropped': self.frames_dropped,
            'frame_drop_rate': round(drop_rate, 2),
            'initial_buffering_time': self.initial_buffering_time or 0,
            'rebuffer_count': self.rebuffer_count,
            'total_buffering_time': round(self.total_buffering_time, 2),
            'rebuffer_ratio': round(rebuffer_ratio, 2),
            'avg_bitrate': round(avg_bitrate, 2),
            'effective_bitrate': round(effective_bitrate, 2),
            'avg_latency_ms': round(avg_latency, 2),
            'bytes_received': self.bytes_received,
            'events': self.events
        }
    
    def print_summary(self):
        """Print formatted summary of metrics"""
        stats = self.get_stats()
        
        print("\n" + "="*70)
        print("VIDEO STREAMING QUALITY REPORT")
        print("="*70)
        
        print(f"\n📊 GENERAL")
        print(f"  Protocol:          {stats['protocol'].upper()}")
        print(f"  Duration:          {stats['duration_seconds']:.2f} seconds")
        print(f"  Bytes Received:    {stats['bytes_received']:,} bytes")
        
        print(f"\n🎬 FRAME STATISTICS")
        print(f"  Frames Received:   {stats['frames_received']:,}")
        print(f"  Frames Dropped:    {stats['frames_dropped']:,}")
        print(f"  Drop Rate:         {stats['frame_drop_rate']:.2f}%")
        
        # Quality assessment
        if stats['frame_drop_rate'] < 1:
            quality = "🟢 EXCELLENT"
        elif stats['frame_drop_rate'] < 5:
            quality = "🟡 GOOD"
        elif stats['frame_drop_rate'] < 10:
            quality = "🟠 FAIR"
        else:
            quality = "🔴 POOR"
        print(f"  Quality:           {quality}")
        
        print(f"\n⏸️  BUFFERING ANALYSIS")
        if stats['initial_buffering_time']:
            print(f"  Initial Buffering: {stats['initial_buffering_time']:.2f} seconds")
        print(f"  Rebuffer Events:   {stats['rebuffer_count']}")
        print(f"  Total Rebuffering: {stats['total_buffering_time']:.2f} seconds")
        print(f"  Rebuffer Ratio:    {stats['rebuffer_ratio']:.2f}%")
        
        # Buffering quality assessment
        if stats['rebuffer_count'] == 0:
            buffer_quality = "🟢 NO REBUFFERING"
        elif stats['rebuffer_count'] <= 2:
            buffer_quality = "🟡 OCCASIONAL"
        elif stats['rebuffer_count'] <= 5:
            buffer_quality = "🟠 FREQUENT"
        else:
            buffer_quality = "🔴 EXCESSIVE"
        print(f"  Status:            {buffer_quality}")
        
        print(f"\n📡 BITRATE")
        print(f"  Average:           {stats['avg_bitrate']:.2f} kbps")
        print(f"  Effective:         {stats['effective_bitrate']:.2f} kbps")
        
        if stats['avg_latency_ms'] > 0:
            print(f"\n⏱️  LATENCY")
            print(f"  Average:           {stats['avg_latency_ms']:.2f} ms")
        
        # Overall experience score
        score = 100
        score -= stats['frame_drop_rate'] * 2  # Frame drops hurt
        score -= stats['rebuffer_count'] * 5   # Rebuffering really hurts
        score -= stats['rebuffer_ratio']       # Time spent rebuffering
        score = max(0, min(100, score))
        
        print(f"\n⭐ OVERALL EXPERIENCE SCORE")
        print(f"  Score: {score:.1f}/100")
        
        if score >= 90:
            experience = "🟢 EXCELLENT - Smooth streaming experience"
        elif score >= 70:
            experience = "🟡 GOOD - Minor quality issues"
        elif score >= 50:
            experience = "🟠 FAIR - Noticeable quality degradation"
        else:
            experience = "🔴 POOR - Significant streaming issues"
        print(f"  {experience}")
        
        print("\n" + "="*70)
        
        # Technical insights
        print("\n💡 TECHNICAL INSIGHTS:")
        
        if stats['frame_drop_rate'] > 5:
            print("  ⚠️  High frame drop rate detected!")
            print("     → Likely causes: Insufficient bandwidth or high packet loss")
            print("     → Impact: Choppy playback, visual artifacts")
        
        if stats['rebuffer_count'] > 3:
            print("  ⚠️  Frequent rebuffering detected!")
            print("     → Likely causes: Bandwidth fluctuations, network congestion")
            print("     → Impact: Interrupted playback, poor user experience")
        
        if stats['protocol'] == 'rtp':
            print("  ℹ️  UDP/RTP Protocol Characteristics:")
            print("     → No retransmission of lost packets")
            print("     → Lower latency but potential quality loss")
            print("     → Frame drops indicate packet loss")
        else:
            print("  ℹ️  HLS/TCP Protocol Characteristics:")
            print("     → Reliable delivery with retransmissions")
            print("     → Higher latency but better quality")
            print("     → Rebuffering indicates bandwidth issues")
        
        print("="*70 + "\n")
    
    def export_json(self, filename='metrics.json'):
        """Export metrics to JSON file"""
        stats = self.get_stats()
        with open(filename, 'w') as f:
            json.dump(stats, f, indent=2)
        print(f"[METRICS] Exported to {filename}")
    
    def export_csv(self, filename='metrics.csv'):
        """Export event log to CSV"""
        import csv
        
        with open(filename, 'w', newline='') as f:
            if not self.events:
                return
            
            writer = csv.DictWriter(f, fieldnames=['timestamp', 'time_str', 'type', 'data'])
            writer.writeheader()
            writer.writerows(self.events)
        
        print(f"[METRICS] Event log exported to {filename}")

class NetworkMetrics:
    """Track network-level metrics"""
    
    def __init__(self):
        self.packets_sent = 0
        self.packets_received = 0
        self.packets_lost = 0
        self.bytes_sent = 0
        self.bytes_received = 0
        self.rtt_samples = deque(maxlen=100)
        self.start_time = time.time()
    
    def record_packet_sent(self, size):
        self.packets_sent += 1
        self.bytes_sent += size
    
    def record_packet_received(self, size):
        self.packets_received += 1
        self.bytes_received += size
    
    def record_packet_lost(self):
        self.packets_lost += 1
    
    def record_rtt(self, rtt_ms):
        self.rtt_samples.append(rtt_ms)
    
    def get_loss_rate(self):
        if self.packets_sent == 0:
            return 0
        return (self.packets_lost / self.packets_sent) * 100
    
    def get_throughput_mbps(self):
        elapsed = time.time() - self.start_time
        if elapsed == 0:
            return 0
        return (self.bytes_received * 8) / elapsed / 1000000
    
    def get_avg_rtt(self):
        if not self.rtt_samples:
            return 0
        return statistics.mean(self.rtt_samples)
    
    def print_stats(self):
        print("\n" + "="*60)
        print("NETWORK METRICS")
        print("="*60)
        print(f"Packets Sent:     {self.packets_sent:,}")
        print(f"Packets Received: {self.packets_received:,}")
        print(f"Packets Lost:     {self.packets_lost:,}")
        print(f"Loss Rate:        {self.get_loss_rate():.2f}%")
        print(f"Throughput:       {self.get_throughput_mbps():.2f} Mbps")
        print(f"Avg RTT:          {self.get_avg_rtt():.2f} ms")
        print("="*60)

if __name__ == '__main__':
    # Test metrics collector
    print("Testing MetricsCollector...")
    
    metrics = MetricsCollector(protocol='rtp')
    metrics.start()
    
    # Simulate some activity
    time.sleep(1)
    for i in range(100):
        metrics.record_frame(i)
        if i % 20 == 0:
            metrics.record_bitrate(2000 + (i * 10))
    
    # Simulate some drops
    metrics.frames_dropped = 5
    
    # Simulate rebuffering
    metrics.record_rebuffer()
    time.sleep(0.5)
    metrics.record_buffer_end()
    
    time.sleep(1)
    metrics.stop()
    
    # Print summary
    metrics.print_summary()
    
    # Export
    metrics.export_json('test_metrics.json')
    print("\n✓ Metrics collector test complete!")
