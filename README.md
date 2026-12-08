# TerminalDJ

> **Guide & Preview:** [amarnl.github.io/guides/terminaldj.html](https://amarnl.github.io/guides/terminaldj.html) · **Hub:** [amarnl.github.io](https://amarnl.github.io/)

> **Status:** Working CLI (`v0.1.0`) — Pure Python 3 standard library

Zero-cloud terminal ambient sound & retro mechanical-key soundboard generator. Synthesizes `rain`, `hum`, `lofi`, `click`, and `crt` 16-bit WAV audio procedurally.

## Usage

```bash
# Play a 5-second lo-fi arpeggio loop
python src/main.py --preset lofi --seconds 5

# Export procedural rain audio to WAV without playing
python src/main.py --preset rain --seconds 10 --out rain.wav --no-play
```

## Tests

```bash
python -m unittest discover -s tests
```
