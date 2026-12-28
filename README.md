# Slowed + Reverb

Create slowed and reverb songs with python.

[<picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/pypi/slowrevpy.svg?variant=ghost&amp;theme=blue&amp;mode=dark"><img alt="badge" src="https://shieldcn.dev/pypi/slowrevpy.svg?variant=ghost&amp;theme=blue&amp;mode=light"></picture>](https://pypi.org/project/slowrevpy)
[<picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/pypi/dm/slowrevpy.svg?variant=outline&amp;mode=dark"><img alt="badge" src="https://shieldcn.dev/pypi/dm/slowrevpy.svg?variant=outline&amp;mode=light"></picture>](https://pypi.org/project/slowrevpy)

Fork of a now [unsupported project](https://github.com/JustCoww/slowedreverb)

**Table of Contents:**
- [Slowed + Reverb](#slowed--reverb)
  - [**Dependencies**](#dependencies)
    - [FFmpeg](#ffmpeg)
  - [**Installation**](#installation)
    - [Auto install](#auto-install)
    - [Manual install](#manual-install)
  - [**Usage**](#usage)
  - [**Examples**](#examples)
    - [Standalone use](#standalone-use)
      - [Usage example](#usage-example)
    - [Module use](#module-use)

## **Dependencies**

### FFmpeg
WAV and FLAC are written directly with SoundFile. Other output formats, including the default MP3, require FFmpeg.

## **Installation**

```shell
pip install slowrevpy
```

### Auto install

When an export requires FFmpeg, slowrevpy checks whether it is installed and offers to install it on Windows or Linux.

### Manual install

For windows:

```powershell
winget install ffmpeg
```

For Linux:

```shell
sudo apt-get install ffmpeg
```

## **Usage**

It's possible to use this package as a standalone module on files and folders.
Also you can import this package and use it as a module for your projects.

The project keeps the initial folder structure when processing folders.

**Example:**

Initial structure:
```
music/
├── album1/
│   ├── track.wav
│   └── intro.wav
└── album2/
    ├── track.wav
    └── bonus/
        └── intro.wav
```

Processing result:
```
output/
├── album1/
│   ├── track_slowedreverb_0.65.mp3
│   └── intro_slowedreverb_0.65.mp3
└── album2/
    ├── track_slowedreverb_0.65.mp3
    └── bonus/
        └── intro_slowedreverb_0.65.mp3
```

## **Examples**

### Standalone use

Use for converting files/folders from CLI:

```shell
slowrevpy [-h] [-s [SPEED_COEFFICIENT]] [-n [OUTPUT_FILENAME]] [-o [OUTPUT_DIR]] [-f [FILE_FORMAT]] audio
```

List of options:
| Option | Description | Default value|
|------|---------| ----- |
| `-h, --help` | Help message | |
| `-s, --speed` | Coefficient on how much slowed you want the track to get. Accepts values in range $0 < \text{SPEED\_COEFFICIENT} \le 1$ | 0.65 |
| `-n, --new_filename` | Name of the output file. Doesn't work for dir processing. | As a default value the name of the processed file builds like that: `{original_name}_slowedreverb_{speed_coefficient}.{format}`|
| `-o, --output_dir` | Path to the folders where the files should be stored. Can be global or relative. | Outputs in current folder |
| `-f, --format` | Output format (e.g. mp3, wav, flac). Ignored when a filename is given. | mp3 |
| `audio` | Path to a music file or a folder, containing such. Can be global or relative. | |



#### Usage example

```shell
slowrevpy music.mp3 -s 0.8
```

A new file will be created in the current directory:
```shell
music_slowedreverb_0.8.mp3
```

### Module use

You can also use this as a python module.

Pass the output format to `main_processing`.

```python
from slowrevpy import main_processing

main_processing("music.mp3", file_format="flac")
```

```python:slowrevpy/__main__.py:s:MainProcessingFucntion
def main_processing(
    audio_path: str,
    speed_coefficient: float = DEFAULT_SPEED_COEFFICIENT,
    output_filename: Optional[str] = None,
    output_dir: str = DEFAULT_POSE,
    file_format: str = DEFAULT_FILE_FORMAT,
) -> None:
    """
    Обработчик объектов.

    Обрабатывает музыкальные объекты и папки с этими объектами находящиеся внутри них файлы.

    Args:
        audio_path (str): Путь к файлу или папке.
        speed_coefficient (float, optional): Коэффициент выходной скорости от исходной. Defaults to 0.65.
        output_filename (str, optional): Выходное имя файла. Не работает для папок. Defaults to None.
        output_dir (str, optional): Выходное положение файлов. Может быть задано глобальное или локальное. Defaults to '.'
        file_format (str, optional): Формат выходного файла. Defaults to 'mp3'.

    Returns:
        None: Сохраняет замедленные аудиофайлы в папке `output_dir`.
    """
```

