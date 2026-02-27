#!/usr/bin/env python3
"""
AudioScribe: AudioTee capture diagnostic tool.
This will help identify if AudioTee is capturing audio correctly.
"""

import argparse
import subprocess
import sys
import time
import numpy as np

# Parse command line arguments
parser = argparse.ArgumentParser(description="Test audio capture with audiotee")
parser.add_argument("--audiotee-bin", required=True, help="Path to audiotee binary")
parser.add_argument("--duration", type=int, default=5, help="Duration in seconds (default: 5)")
args = parser.parse_args()

AUDIOTEE_BIN = args.audiotee_bin
DURATION = args.duration
SAMPLE_RATE = 16000
CHUNK_DURATION = 0.2
CHUNK_SAMPLES = int(SAMPLE_RATE * CHUNK_DURATION)  # 3200 samples
BYTES_PER_CHUNK = CHUNK_SAMPLES * 2  # int16 = 2 bytes per sample

print("=" * 70)
print("AudioTee Capture Diagnostic Tool")
print("=" * 70)
print()
print(f"This will capture {DURATION} seconds of audio and show you statistics.")
print("IMPORTANT: Play some audio (music, video, etc.) NOW!")
print()
print("Press Enter to start capturing...")
input()

cmd = [
    AUDIOTEE_BIN,
    "--sample-rate",
    str(SAMPLE_RATE),
    "--chunk-duration",
    str(CHUNK_DURATION),
]

print(f"\nStarting AudioTee: {' '.join(cmd)}")
print()

proc = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    bufsize=0,
)

# Read stderr in background
import threading


def read_stderr():
    if proc.stderr:
        for line in iter(proc.stderr.readline, b""):
            print(f"[AudioTee] {line.decode('utf-8', errors='replace').strip()}")


stderr_thread = threading.Thread(target=read_stderr, daemon=True)
stderr_thread.start()

# Give it a moment to start
time.sleep(0.5)

# Capture specified duration worth of chunks
num_chunks = int(DURATION / CHUNK_DURATION)
print(f"Capturing {num_chunks} chunks ({DURATION}s of audio)...\n")

for i in range(num_chunks):
    if not proc.stdout:
        print("ERROR: stdout is None")
        break

    # Read exact chunk
    data = b""
    while len(data) < BYTES_PER_CHUNK:
        chunk = proc.stdout.read(BYTES_PER_CHUNK - len(data))
        if not chunk:
            print(f"ERROR: Unexpected EOF after {len(data)} bytes")
            break
        data += chunk

    if len(data) != BYTES_PER_CHUNK:
        print(f"WARNING: Got {len(data)} bytes, expected {BYTES_PER_CHUNK}")
        continue

    # Convert to float32
    samples = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0

    # Calculate statistics
    min_val = float(samples.min())
    max_val = float(samples.max())
    mean_abs = float(np.mean(np.abs(samples)))
    rms = float(np.sqrt(np.mean(samples**2)))

    # Determine if audio is present
    if rms < 0.001:
        status = "❌ SILENT"
    elif rms < 0.01:
        status = "⚠️  Very Quiet"
    else:
        status = "✓ Audio Detected"

    print(f"Chunk {i+1:2d}: min={min_val:7.4f} max={max_val:7.4f} rms={rms:7.4f} {status}")

print("\n" + "=" * 70)
print("Stopping AudioTee...")
proc.terminate()
try:
    proc.wait(timeout=2.0)
except subprocess.TimeoutExpired:
    proc.kill()
    proc.wait()

print("\nDiagnosis:")
print("-" * 70)
print("If all chunks show 'SILENT' (rms=0.0000):")
print("  → AudioTee is not capturing audio from your system")
print("  → Possible causes:")
print("     1. macOS Screen Recording permission not granted")
print("     2. No audio was playing during capture")
print("     3. AudioTee doesn't have the right permissions")
print()
print("To fix:")
print("  1. Open System Settings → Privacy & Security → Screen Recording")
print("  2. Ensure your Terminal app (or Python) is ENABLED")
print("  3. You may need to restart the terminal/app after granting permission")
print("  4. Make sure audio is actually playing during the test")
print()
print("If chunks show 'Audio Detected':")
print("  → AudioTee is working correctly!")
print("  → The issue is elsewhere in the pipeline")
print("=" * 70)
