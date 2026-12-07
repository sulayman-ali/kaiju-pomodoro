"""
assets.py: builds the 8-bit art and chiptune sounds using only the standard library.

Nothing here is downloaded. The sprites are drawn as text grids below, and the
sounds are generated as square waves (the classic NES/Game Boy sound).
Run `python3 assets.py` to rebuild everything in ./assets.
"""

import math
import os
import random
import struct
import wave
import zlib

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# ICON_WORK = os.path.join(ASSET_DIR, "kaiju_work.png")
# ICON_BREAK = os.path.join(ASSET_DIR, "kaiju_break.png")

ICON_WORK = os.path.join(ASSET_DIR, "goji_work.png")
ICON_BREAK = os.path.join(ASSET_DIR, "goji_break.png")

# SOUND_ROAR = os.path.join(ASSET_DIR, "roar.wav")
SOUND_ROAR = os.path.join(ASSET_DIR, "goji-roar.wav")
# SOUND_JINGLE = os.path.join(ASSET_DIR, "jingle.wav")
SOUND_JINGLE = os.path.join(ASSET_DIR, "godzilla-horns.mp3")

# ---------------------------------------------------------------------------
# Pixel art
# ---------------------------------------------------------------------------
# Each character is one pixel. "." means transparent.
PALETTE = {
    ".": (0, 0, 0, 0),
    "K": (27, 27, 47, 255),     # outline
    "P": (123, 79, 214, 255),   # purple body
    "O": (255, 159, 28, 255),   # orange horns
    "W": (255, 255, 255, 255),  # eyes and teeth
    "R": (215, 38, 61, 255),    # mouth
}

# Chomp, our kaiju, mid-roar (shown while you work)
SPRITE_WORK = [
    "...O........O...",
    "..OO........OO..",
    "...KKKKKKKKKK...",
    "..KPPPPPPPPPPK..",
    ".KPPWWWPPWWWPPK.",
    ".KPPWKWPPWKWPPK.",
    ".KPPWWWPPWWWPPK.",
    ".KPPPPPPPPPPPPK.",
    ".KPKKKKKKKKKKPK.",
    ".KPKWRWRWRWRKPK.",
    ".KPKRRRRRRRRKPK.",
    ".KPKKKKKKKKKKPK.",
    ".KPPPPPPPPPPPPK.",
    "..KPPPPPPPPPPK..",
    "..KPPK....KPPK..",
    "..KKKK....KKKK..",
]

# Chomp napping (shown during breaks)
SPRITE_BREAK = [
    "...O........O...",
    "..OO........OO..",
    "...KKKKKKKKKK...",
    "..KPPPPPPPPPPK..",
    ".KPPPPPPPPPPPPK.",
    ".KPPKKKPPKKKPPK.",
    ".KPPPPPPPPPPPPK.",
    ".KPPPPPPPPPPPPK.",
    ".KPPPPPPPPPPPPK.",
    ".KPPPPKKKKPPPPK.",
    ".KPPPPPPPPPPPPK.",
    ".KPPPPPPPPPPPPK.",
    ".KPPPPPPPPPPPPK.",
    "..KPPPPPPPPPPK..",
    "..KPPK....KPPK..",
    "..KKKK....KKKK..",
]


def write_png(path, sprite, scale=2, pad=2):
    """Turn a text-grid sprite into a PNG file.

    The menu bar shows icons at 20x20 points, which is 40x40 real pixels on a
    Retina screen. A 16x16 sprite + 2px padding = 20, times scale 2 = 40, so
    every sprite pixel maps to a crisp 2x2 block with no blurring.
    """
    grid = ["." * (len(sprite[0]) + 2 * pad)] * pad
    grid += ["." * pad + row + "." * pad for row in sprite]
    grid += ["." * (len(sprite[0]) + 2 * pad)] * pad

    width, height = len(grid[0]) * scale, len(grid) * scale
    raw = bytearray()
    for row in grid:
        line = bytearray([0])  # PNG filter byte: 0 = none
        for ch in row:
            line += bytes(PALETTE[ch]) * scale
        raw += bytes(line) * scale

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------------------
# Chiptune sounds
# ---------------------------------------------------------------------------
RATE = 22050  # samples per second, plenty for 8-bit audio


def square(freq, seconds, volume=0.4):
    """A square wave: the signal is either fully up or fully down."""
    samples = []
    for i in range(int(RATE * seconds)):
        t = i / RATE
        up = (t * freq) % 1.0 < 0.5
        samples.append(volume if up else -volume)
    return samples


def write_wav(path, samples):
    """Save samples (floats between -1 and 1) as an 8-bit mono WAV."""
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(1)  # 1 byte per sample = 8-bit
        w.setframerate(RATE)
        w.writeframes(bytes(int(128 + 127 * max(-1, min(1, s))) for s in samples))


def make_roar():
    """Work session done: a falling square-wave growl mixed with noise."""
    rng = random.Random(7)
    seconds = 1.0
    out = []
    phase = 0.0
    for i in range(int(RATE * seconds)):
        progress = i / (RATE * seconds)
        freq = 320 * (1 - progress) + 60 * progress  # slide from 320Hz down to 60Hz
        phase += freq / RATE
        tone = 0.35 if phase % 1.0 < 0.5 else -0.35
        noise = rng.uniform(-0.25, 0.25)
        fade = min(1.0, (1 - progress) * 4)  # quick fade at the end
        out.append((tone + noise) * fade)
    return out


def make_jingle():
    """Break over: a cheerful rising arpeggio (C, E, G, high C)."""
    notes = [523.25, 659.25, 783.99, 1046.5]
    out = []
    for n in notes:
        out += square(n, 0.11)
        out += [0.0] * int(RATE * 0.02)  # tiny gap between notes
    out += square(1046.5, 0.25, volume=0.3)
    return out


def ensure_assets(force=False):
    """Create any missing asset files. Called by app.py on startup."""
    os.makedirs(ASSET_DIR, exist_ok=True)
    jobs = [
        (ICON_WORK, lambda p: write_png(p, SPRITE_WORK)),
        (ICON_BREAK, lambda p: write_png(p, SPRITE_BREAK)),
        (SOUND_ROAR, lambda p: write_wav(p, make_roar())),
        (SOUND_JINGLE, lambda p: write_wav(p, make_jingle())),
    ]
    for path, build in jobs:
        if force or not os.path.exists(path):
            build(path)


if __name__ == "__main__":
    ensure_assets(force=True)
    print(f"Assets written to {ASSET_DIR}")
