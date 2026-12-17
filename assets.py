"""
assets.py: where Goji's art and sounds live.

The menu bar icons (goji_work.png, goji_break.png) and Goji's recorded roar
and horns are bundled in ./assets. This file only points at them, plus it can
synthesize chiptune fallback sounds (square waves, the classic NES/Game Boy
sound) using only the standard library.
Run `python3 assets.py` to rebuild the fallback sounds.
"""

import os
import random
import wave

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

ICON_WORK = os.path.join(ASSET_DIR, "goji_work.png")
ICON_BREAK = os.path.join(ASSET_DIR, "goji_break.png")
ICON_SLEEP = os.path.join(ASSET_DIR, "goji_sleep.png")

# Synthesized chiptune sounds, always rebuildable from code below.
SYNTH_ROAR = os.path.join(ASSET_DIR, "roar.wav")
SYNTH_JINGLE = os.path.join(ASSET_DIR, "jingle.wav")

# Goji's recorded sounds. These are real audio files, never overwritten here;
# if one goes missing the app falls back to the synthesized version.
RECORDED_ROAR = os.path.join(ASSET_DIR, "goji-roar.wav")
RECORDED_JINGLE = os.path.join(ASSET_DIR, "godzilla-horns.mp3")

SOUND_ROAR = RECORDED_ROAR if os.path.exists(RECORDED_ROAR) else SYNTH_ROAR
SOUND_JINGLE = RECORDED_JINGLE if os.path.exists(RECORDED_JINGLE) else SYNTH_JINGLE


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
    """Create any missing fallback sounds. Called by app.py on startup."""
    os.makedirs(ASSET_DIR, exist_ok=True)
    jobs = [
        (SYNTH_ROAR, lambda p: write_wav(p, make_roar())),
        (SYNTH_JINGLE, lambda p: write_wav(p, make_jingle())),
    ]
    for path, build in jobs:
        if force or not os.path.exists(path):
            build(path)


if __name__ == "__main__":
    ensure_assets(force=True)
    print(f"Fallback sounds written to {ASSET_DIR}")
