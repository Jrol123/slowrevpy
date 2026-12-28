# Running the tests

Run these commands from the repository root with the project dependencies installed.

```shell
python -m unittest discover -v
python -m unittest tests.test_batch -v
```

The first command runs the entire suite. The second runs only the directory
and batch export tests. In a Poetry environment, prefix either command with
`poetry run`.

The suite uses Python's built-in `unittest` so contributors can run it with
the project's existing dependencies. Its `subTest` reports which argument
or audio format failed, `mock` checks that direct exports avoid external
commands, and `skipUnless` isolates the optional FFmpeg integration test.

Each test creates short WAV inputs in a temporary directory. CLI tests run
the local checkout in a subprocess so they can check exit codes, diagnostics
and relative paths. The Python API tests check channel count, duration and
the reverb tail of a single impulse.

The MP3 test needs `ffmpeg` on `PATH` with the `libmp3lame` encoder. It
decodes every exported file to catch incomplete batches. Without FFmpeg,
only this test is skipped. The suite never requests installation.

For a partially successful batch the CLI currently returns zero. The tests
also check the exported files and the relative paths in the error summary.

## GitHub Actions

The [test workflow](../.github/workflows/tests.yml) runs on pull requests
using Python 3.10 and FFmpeg on Ubuntu. When a GitHub release is published,
the [PyPI workflow](../.github/workflows/python-publish.yml) runs the same
suite on the release commit. Both the build and the PyPI upload depend on
the tests passing.
