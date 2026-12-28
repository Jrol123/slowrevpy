import soundfile as sf

from slowrevpy.__main__ import parser
from tests.support import AudioTestCase


class ArgumentTests(AudioTestCase):
    def test_defaults(self):
        args = parser.parse_args(["in.wav"])
        self.assertEqual(args.audio, "in.wav")
        self.assertEqual(args.speed_coefficient, 0.65)
        self.assertEqual(args.file_format, "mp3")
        self.assertEqual(args.output_dir, ".")
        self.assertIsNone(args.output_filename)

    def test_help_without_input(self):
        result = self.cli("--help")
        self.assert_success(result)
        for option in ("--speed", "--format", "--new_filename", "--output_dir"):
            with self.subTest(option=option):
                self.assertIn(option, result.stdout)

    def test_invalid_syntax_reports_usage_without_traceback(self):
        self.make_wav("in.wav")
        for args in (
            (),
            ("in.wav", "--unknown"),
            ("in.wav", "-s", "fast"),
            ("in.wav", "-s"),
            ("in.wav", "-o"),
            ("in.wav", "-f"),
            ("in.wav", "-n"),
        ):
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("slowrevpy", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.files_in("."), {"in.wav"})

    def test_invalid_speeds_do_not_produce_audio(self):
        self.make_wav("in.wav")
        for speed in ("0", "-0.5", "nan", "inf"):
            with self.subTest(speed=speed):
                result = self.cli("in.wav", "-s", speed, "-f", "wav")
                self.assertIn(result.returncode, (1, 2), result.stdout + result.stderr)
                self.assertEqual(self.files_in("."), {"in.wav"})

    def test_long_options_and_relative_output_directory(self):
        self.make_wav("Мой трек.01.wav")
        result = self.cli(
            "Мой трек.01.wav",
            "--speed", "0.8",
            "--format", ".flac",
            "--output_dir", "new folder/exports",
        )
        self.assert_success(result)
        track = self.work / "new folder/exports/Мой трек.01_slowedreverb_0.8.flac"
        self.assertEqual(sf.info(track).format, "FLAC")

    def test_single_filename_extension_overrides_format(self):
        self.make_wav("in.wav")
        result = self.cli("in.wav", "-n", "custom.wav", "-f", "flac")
        self.assert_success(result)
        self.assertEqual(self.files_in("."), {"in.wav", "custom.wav"})
        self.assertEqual(sf.info(self.work / "custom.wav").format, "WAV")
