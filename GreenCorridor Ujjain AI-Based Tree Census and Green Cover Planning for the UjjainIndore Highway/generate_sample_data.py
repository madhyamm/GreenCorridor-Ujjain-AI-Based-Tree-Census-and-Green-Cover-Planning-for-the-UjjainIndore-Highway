"""
generate_sample_data.py
-----------------------
Wrapper that executes the real road centerline and curved 500m segment builder
for the Ujjain-Indore SH-59 highway corridor.
"""

import os
import sys

# Add pipeline directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "pipeline"))
from build_real_corridor import build_corridor_and_segments

if __name__ == "__main__":
    build_corridor_and_segments()
