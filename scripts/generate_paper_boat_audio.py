#!/usr/bin/env python3
"""Generate an original, deterministic sound-effects bed for Paper Boat Detour.

Uses only Python's standard library. No external audio, API, paid asset, or licence
dependency. Output is a 24 kHz mono PCM WAV for the Remotion composition.
"""
import math
import random
import struct
import wave
from pathlib import Path

RATE = 24000
DURATION = 48.0
TOTAL = int(RATE * DURATION)
rng = random.Random(240519)
samples = [0.0] * TOTAL


def add_noise(start, end, amplitude, smooth=0.0, modulation=None):
    lo, hi = int(start * RATE), min(TOTAL, int(end * RATE))
    state = 0.0
    for i in range(max(0, lo), hi):
        raw = rng.uniform(-1.0, 1.0)
        state = state * smooth + raw * (1.0 - smooth)
        gain = modulation(i / RATE) if modulation else 1.0
        samples[i] += state * amplitude * gain


def add_tone(start, frequency, duration, amplitude, decay=5.0, slide=0.0):
    lo = int(start * RATE)
    count = min(int(duration * RATE), TOTAL - lo)
    phase = 0.0
    for j in range(max(0, count)):
        t = j / RATE
        freq = frequency + slide * (t / max(duration, 0.001))
        phase += 2.0 * math.pi * freq / RATE
        env = math.exp(-decay * t) * min(1.0, t * 90.0)
        samples[lo + j] += math.sin(phase) * amplitude * env


def add_drop(start, amplitude=0.10):
    add_tone(start, 1250, 0.075, amplitude, decay=30)
    add_tone(start + 0.008, 720, 0.11, amplitude * 0.42, decay=24)


# Continuous soft rainfall, with a subtle filtered texture.
add_noise(0, DURATION, 0.075, smooth=0.72)
# Rainfall droplets and little splashes scattered through the street scene.
for t in [0.6, 1.4, 2.7, 4.1, 5.0, 6.8, 8.1, 11.3, 13.6, 15.2, 17.4, 20.1, 22.7, 25.0, 28.2, 32.8, 34.1]:
    add_drop(t, 0.07 + rng.random() * 0.045)

# Gutter stream gradually becomes more prominent as the boat moves.
def stream_gain(t):
    return max(0.0, min(1.0, (t - 2.0) / 5.0)) * (0.68 if t < 24 else 0.25)
add_noise(2, 25, 0.14, smooth=0.28, modulation=stream_gain)

# Boat movement: light paper creak and two distinct contacts with the obstruction.
add_noise(7.8, 13.5, 0.075, smooth=0.78)
# Short, unmistakable paper flicks and wet contact splashes around the impact.
add_noise(11.9, 12.2, 0.12, smooth=0.18)
add_noise(12.35, 12.8, 0.16, smooth=0.22)
add_noise(13.0, 13.35, 0.09, smooth=0.35)
add_tone(12.35, 145, 0.30, 0.23, decay=11, slide=-48)
add_tone(12.58, 480, 0.16, 0.14, decay=18)
# Water spilling over the curb and travelling along the pavement seam.
add_noise(20, 36, 0.15, smooth=0.28,
          modulation=lambda t: min(1.0, max(0.0, (t - 20) / 2)) * (0.85 if t < 34 else 0.35))
add_tone(24.05, 155, 0.28, 0.11, decay=9, slide=35)
# Drops arriving at the dry soil and a small, close splash.
add_noise(34.0, 40.5, 0.095, smooth=0.35)
add_noise(34.5, 35.2, 0.13, smooth=0.12)
add_noise(37.3, 38.0, 0.11, smooth=0.16)
for t in [34.5, 34.85, 35.6, 36.5, 37.7]:
    add_drop(t, 0.10)
# Gentle original chime as the flower opens; no recognisable existing melody.
for offset, freq, amp in [(0, 784, .10), (.12, 988, .085), (.25, 1175, .075), (.42, 1568, .055)]:
    add_tone(43.0 + offset, freq, 1.5, amp, decay=2.4)

# Fade the complete mix at the head and tail; keep peaks safely below clipping.
fade_in = int(0.35 * RATE)
fade_out = int(1.0 * RATE)
peak = max(abs(x) for x in samples) or 1.0
normalise = min(1.0, 0.88 / peak)
pcm = bytearray()
for i, value in enumerate(samples):
    env = min(1.0, i / max(1, fade_in), (TOTAL - 1 - i) / max(1, fade_out))
    value = max(-1.0, min(1.0, value * normalise * max(0.0, env)))
    pcm.extend(struct.pack("<h", int(value * 32767)))

out = Path(__file__).resolve().parents[1] / "video" / "public" / "paper-boat-soundscape.wav"
out.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(out), "wb") as wav:
    wav.setnchannels(1)
    wav.setsampwidth(2)
    wav.setframerate(RATE)
    wav.writeframes(pcm)
print(f"Generated {out} ({DURATION:.1f}s, {RATE} Hz, mono PCM)")
