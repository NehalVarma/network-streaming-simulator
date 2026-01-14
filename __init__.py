#!/usr/bin/env python3
"""
Network-Aware Video Streaming Simulator
Main package initialization
"""

__version__ = '1.0.0'
__author__ = 'Video Engineer'
__description__ = 'Network-aware video streaming simulator for quality analysis'

# Package exports
__all__ = [
    'stream_server',
    'stream_client', 
    'network_emulator',
    'metrics'
]

import sys
import os

# Add package to Python path
package_dir = os.path.dirname(os.path.abspath(__file__))
if package_dir not in sys.path:
    sys.path.insert(0, package_dir)

print(f"""
╔═══════════════════════════════════════════════════════════╗
║  Network-Aware Video Streaming Simulator v{__version__}         ║
║  {__description__}  ║
╚═══════════════════════════════════════════════════════════╝
""")
