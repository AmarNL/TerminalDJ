import tempfile
import unittest
import wave
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import main as terminaldj  # noqa: E402


class TestTerminalDJ(unittest.TestCase):
    def test_all_presets_synthesize_and_write_wav(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for preset in terminaldj.PRESETS:
                out_wav = Path(tmp) / f"{preset}.wav"
                rc = terminaldj.main(["--preset", preset, "--seconds", "0.25", "--out", str(out_wav), "--no-play"])
                self.assertEqual(rc, 0)
                self.assertTrue(out_wav.exists())
                with wave.open(str(out_wav), "rb") as wf:
                    self.assertEqual(wf.getnchannels(), 1)
                    self.assertEqual(wf.getsampwidth(), 2)
                    self.assertGreater(wf.getnframes(), 1000)


if __name__ == "__main__":
    unittest.main()
