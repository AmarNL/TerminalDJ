#!/usr/bin/env python3
"""TerminalDJ v0.1.0 — Zero-cloud procedural WAV ambient & retro soundboard."""

from __future__ import annotations

import argparse
import math
import random
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

SAMPLE_RATE = 22050
PRESETS = ("rain", "hum", "lofi", "click", "crt")


def synthesize_samples(preset: str, seconds: float, seed: int = 42) -> list[int]:
    """Synthesize 16-bit mono PCM samples for a given ambient or retro preset."""
    if preset not in PRESETS:
        raise ValueError(f"Unknown preset '{preset}'. Choose from: {', '.join(PRESETS)}")
    total = max(1, int(SAMPLE_RATE * seconds))
    rng = random.Random(seed)
    out: list[int] = []

    if preset == "rain":
        lp = 0.0
        for i in range(total):
            white = rng.uniform(-1.0, 1.0)
            lp = lp * 0.86 + white * 0.14
            drop = 0.25 * math.sin(2 * math.pi * 1200 * (i / SAMPLE_RATE)) if rng.random() < 0.002 else 0.0
            val = max(-0.95, min(0.95, lp * 1.8 + drop))
            out.append(int(val * 32767))
    elif preset == "hum":
        for i in range(total):
            t = i / SAMPLE_RATE
            val = 0.35 * math.sin(2 * math.pi * 60 * t) + 0.18 * math.sin(2 * math.pi * 120 * t) + 0.05 * rng.uniform(-1.0, 1.0)
            out.append(int(max(-0.95, min(0.95, val)) * 32767))
    elif preset == "lofi":
        notes = [261.63, 329.63, 392.00, 493.88]  # Cmaj7 arpeggio
        step_len = max(1, SAMPLE_RATE // 3)
        for i in range(total):
            t = i / SAMPLE_RATE
            freq = notes[(i // step_len) % len(notes)]
            env = math.exp(-((i % step_len) / SAMPLE_RATE) * 4.5)
            val = 0.45 * math.sin(2 * math.pi * freq * t) * env + 0.03 * rng.uniform(-1.0, 1.0)
            out.append(int(max(-0.95, min(0.95, val)) * 32767))
    elif preset == "click":
        for i in range(total):
            t = i / SAMPLE_RATE
            burst = (i % (SAMPLE_RATE // 2)) / SAMPLE_RATE
            env = math.exp(-burst * 65.0)
            val = 0.65 * env * (math.sin(2 * math.pi * 1850 * t) + 0.5 * rng.uniform(-1.0, 1.0))
            out.append(int(max(-0.95, min(0.95, val)) * 32767))
    else:  # crt
        for i in range(total):
            t = i / SAMPLE_RATE
            env = math.exp(-t * 6.0)
            freq = 1500.0 * math.exp(-t * 4.0) + 120.0
            val = 0.55 * env * math.sin(2 * math.pi * freq * t)
            out.append(int(max(-0.95, min(0.95, val)) * 32767))
    return out


def write_wav(path: Path, samples: list[int], sample_rate: int = SAMPLE_RATE) -> Path:
    """Write 16-bit mono PCM samples to a WAV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))
    return path


def play_wav(path: Path) -> bool:
    """Play a WAV file using built-in OS audio tools if available."""
    if sys.platform.startswith("win"):
        import winsound
        winsound.PlaySound(str(path), winsound.SND_FILENAME)
        return True
    for player in ("afplay", "aplay", "paplay"):
        try:
            subprocess.run([player, str(path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except (FileNotFoundError, subprocess.CalledProcessError):
            continue
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="TerminalDJ — Procedural terminal ambient & retro soundboard")
    parser.add_argument("--preset", choices=PRESETS, default="lofi", help="Sound preset")
    parser.add_argument("--seconds", type=float, default=3.0, help="Duration in seconds (default: 3.0)")
    parser.add_argument("--out", "-o", help="Export WAV file path instead of playing temporary file")
    parser.add_argument("--no-play", action="store_true", help="Synthesize/export without playing audio")
    args = parser.parse_args(argv)

    samples = synthesize_samples(args.preset, args.seconds)
    if args.out:
        out_path = write_wav(Path(args.out), samples)
        print(f"TerminalDJ v0.1.0: wrote {len(samples)} samples ({args.preset}) to {out_path}")
        if not args.no_play:
            play_wav(out_path)
        return 0

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp_path = Path(tf.name)
    try:
        write_wav(tmp_path, samples)
        print(f"TerminalDJ v0.1.0: generated {args.preset} ({args.seconds:.1f}s)")
        if not args.no_play:
            play_wav(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
