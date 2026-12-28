import shutil
import subprocess
import unittest
from pathlib import Path

import soundfile as sf

from tests.support import AudioTestCase


class BatchTests(AudioTestCase):
    def test_preserves_tree_and_ignores_single_file_name(self):
        tracks = {
            "intro": 4410,
            "disc 1/track": 8820,
            "disc 2/track": 13230,
            "disc 2/bonus/intro": 17640,
        }
        for name, frames in tracks.items():
            self.make_wav(f"album/{name}.wav", frames=frames)

        result = self.cli("album", "-n", "ignored.wav", "-o", "out", "-f", "flac")
        self.assert_success(result)
        expected = {
            f"{name}_slowedreverb_0.65.flac": frames for name, frames in tracks.items()
        }
        self.assertEqual(self.files_in("out"), set(expected), result.stdout)
        for name, frames in expected.items():
            with self.subTest(name=name):
                info = sf.info(self.work / "out" / name)
                self.assertEqual(info.format, "FLAC")
                self.assertEqual(info.frames, frames)

    def test_skips_nested_output_including_previous_exports(self):
        self.make_wav("album/in.wav")
        previous = self.make_wav("album/sub/exports/old.wav")
        original = previous.read_bytes()
        result = self.cli("album", "-o", str(previous.parent), "-f", "wav")
        self.assert_success(result)
        self.assertEqual(
            self.files_in(previous.parent),
            {"old.wav", "in_slowedreverb_0.65.wav"},
        )
        self.assertEqual(previous.read_bytes(), original)

    def test_corrupt_files_are_reported_by_relative_path_and_batch_continues(self):
        bad = [Path("bad.wav"), Path("disc/bad.wav")]
        for name in bad:
            path = self.work / "album" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"invalid audio")
        self.make_wav("album/disc/good.wav")

        result = self.cli("album", "-o", "out", "-f", "wav")
        self.assert_success(result)
        self.assertEqual(self.files_in("out"), {"disc/good_slowedreverb_0.65.wav"})
        # The summary lists individual paths, even for identically named failures.
        lines = result.stdout.splitlines()
        for name in bad:
            self.assertIn(str(name), lines)
        self.assertNotIn(str(Path("disc/good.wav")), lines)

    def test_unwritable_subdirectory_does_not_block_other_albums(self):
        self.make_wav("album/blocked/a.wav")
        self.make_wav("album/ok/b.wav")
        # A file in place of a directory fails consistently, even as root.
        output = self.work / "out"
        output.mkdir()
        (output / "blocked").write_bytes(b"keep")
        result = self.cli("album", "-o", "out", "-f", "wav")
        self.assert_success(result)
        self.assertEqual(
            self.files_in("out"), {"blocked", "ok/b_slowedreverb_0.65.wav"}
        )
        self.assertEqual((output / "blocked").read_bytes(), b"keep")
        self.assertIn(str(output.resolve() / "blocked"), result.stdout.splitlines())

    @unittest.skipUnless(shutil.which("ffmpeg"), "MP3 export requires FFmpeg")
    def test_default_mp3_export_processes_every_file(self):
        names = ("a", "b", "sub/c")
        for name in names:
            self.make_wav(f"album/{name}.wav")
        result = self.cli("album", "-o", "out")
        self.assert_success(result)
        expected = {f"{name}_slowedreverb_0.65.mp3" for name in names}
        self.assertEqual(self.files_in("out"), expected, result.stdout)
        for name in expected:
            with self.subTest(name=name):
                # Decode with FFmpeg even if libsndfile lacks MP3 support.
                decoded = subprocess.run(
                    [
                        "ffmpeg", "-nostdin", "-v", "error", "-xerror",
                        "-f", "mp3", "-i", str(self.work / "out" / name),
                        "-f", "s16le", "pipe:1",
                    ],
                    capture_output=True,
                    timeout=15,
                )
                self.assertEqual(decoded.returncode, 0, decoded.stderr)
                self.assertTrue(decoded.stdout, "Decoded audio is empty")
