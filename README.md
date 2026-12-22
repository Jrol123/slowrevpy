# (Slowed + Reverb)

Create slowed and reverb songs with python.

<picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/pypi/slowrevpy.svg?variant=ghost&amp;theme=blue&amp;mode=dark"><img alt="badge" src="https://shieldcn.dev/pypi/slowrevpy.svg?variant=ghost&amp;theme=blue&amp;mode=light"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/pypi/dm/slowrevpy.svg?variant=outline&amp;mode=dark"><img alt="badge" src="https://shieldcn.dev/pypi/dm/slowrevpy.svg?variant=outline&amp;mode=light"></picture>

Fork of a now [unsupported project](https://github.com/JustCoww/slowedreverb)

## **Installation**

```shell
pip install slowrevpy
```

## **Dependencies**

### FFmpeg
For the conversions to formats, other that `.wav`, you would want to install ffmpeg

#### Auto install

You can use autoinstaller from the module, which whill automatically install ffmpeg for your OS.
When you will start to transform your audio, the module will automatically check if the ffmpeg is installed, and if not, then it will try to autoinstall it.

#### Manual install

For windows:

```powershell
winget install ffmpeg
```

For Linux:

```shell
sudo apt-get install ffmpeg
```

## Usage

It's possible to use this package as a standalone module on files and folders.
Also you can import this package and use it as a module for your projects.

## Examples

### Standalone use

Use for converting files/folders from CLI:

```shell
slowrevpy -f <file-format | default: mp3>  -s <speed-coefficient | default: 0.65> -n <new-filename | Name for a slowed file. works only if you select a single file> -o <output-dir | where to put processed files. Can be global or relative path> -t <temporary-folder | name of a temporary folder to be used during work> <path to audiofile>
```

#### Usage example:

```shell
slowrevpy music.mp3 -s 0.8
```

A new file will be created in the same directory as the original file:
```shell
music_slowederverbed_0.8.mp3
```

### Module use

You can also use this as a python module.

Call `main_processing` function.

```python:slowrevpy/__main__.py:s:MainProcessingFucntion
def main_processing(
    audio_path: str,
    speed_coefficient: float = DEFAULT_SPEED_COEFFICIENT,
    output_filename: Optional[str] = None,
    output_dir: str = DEFAULT_POSE,
    file_format: str = DEFAULT_FILE_FORMAT,
    temporary_folder_name: str = DEFAULT_TEMPORARY_FOLDER_NAME
) -> None:
    """
    Обработчик объектов.

    Обрабатывает музыкальные объекты и папки с этими объектами находящиеся внутри них файлы.

    Args:
        audio_path (str): Путь к файлу или папке.
        speed_coefficient (float, optional): Коэффициент выходной скорости от исходной. Defaults to 0.65.
        output_filename (str, optional): Выходное имя файла. Не работает для папок. Defaults to None.
        output_dir (str, optional): Выходное положение файлов. Может быть задано глобальное или локальное. Defaults to '.'
        file_format (str, optional): Формат выходного файла. Defaults to 'wav'.
        temporary_folder_name (str, optional): Название временной папки. Defaults to 'tmp_slowedreverbed'.

    Returns:
        None: Сохраняет замедленные аудиофайлы в папке `output_dir`.

    Raises:
        OSError: Временная папка уже существует.
    """
```

## Known problem

- Impossible to convert to `.flac` format [#4](https://github.com/Jrol123/slowrevpy/issues/4)

