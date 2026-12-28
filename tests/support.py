import os
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_RATE = 44100


class AudioTestCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)

    def make_wav(self, name, *, frames=4410, channels=1):
        """Write a short impulse followed by silence, without external fixtures."""
        path = self.work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as stream:
            stream.setnchannels(channels)
            stream.setsampwidth(2)
            stream.setframerate(SAMPLE_RATE)
            impulse = b"\x00\x40" * channels
            stream.writeframes(impulse + bytes(2 * channels * (frames - 1)))
        return path

    def cli(self, *args):
        # Run the checkout even when a different version is installed globally.
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(
            filter(None, (str(PROJECT_ROOT), env.get("PYTHONPATH")))
        )
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, "-B", "-m", "slowrevpy", *args],
            cwd=self.work,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def files_in(self, directory):
        root = self.work / directory
        return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
