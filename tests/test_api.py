from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import soundfile as sf

from slowrevpy import main_processing
from tests.support import AudioTestCase, SAMPLE_RATE


class ProcessingTests(AudioTestCase):
    def setUp(self):
        super().setUp()
        prompt = patch("builtins.input", side_effect=AssertionError("Unexpected prompt"))
        prompt.start()
        self.addCleanup(prompt.stop)

    def test_wav_and_flac_preserve_channels_and_slow_down_without_ffmpeg(self):
        for fmt, channels in (("wav", 1), ("flac", 2)):
            with self.subTest(fmt=fmt, channels=channels):
                source = self.make_wav(
                    f"{fmt}.wav", frames=SAMPLE_RATE, channels=channels
                )
                original = source.read_bytes()
                output = self.work / "new" / fmt
                with redirect_stdout(StringIO()), patch("subprocess.run") as run:
                    main_processing(
                        str(source),
                        speed_coefficient=0.8,
                        file_format=fmt,
                        output_dir=str(output),
                    )
                run.assert_not_called()
                self.assertTrue(source.read_bytes() == original, "Source was modified")
                target = output / f"{fmt}_slowedreverb_0.8.{fmt}"
                info = sf.info(target)
                self.assertEqual(info.format, fmt.upper())
                self.assertEqual(info.channels, channels)
                self.assertAlmostEqual(info.duration, 1.25, places=3)
                data, rate = sf.read(target)
                # Only the first input frame contains a signal. Reverb adds a tail.
                self.assertGreater(abs(data[rate // 20 :]).max(), 0)

    def test_explicit_filename_uses_its_extension_with_default_format(self):
        source = self.make_wav("in.wav")
        output = self.work / "out"
        with redirect_stdout(StringIO()):
            main_processing(
                str(source), output_filename="mix.flac", output_dir=str(output)
            )

        self.assertEqual(self.files_in("out"), {"mix.flac"})
        info = sf.info(output / "mix.flac")
        self.assertEqual(info.format, "FLAC")
        self.assertAlmostEqual(info.duration, 0.1 / 0.65, places=3)
