import argparse as prs
import os.path
import re
import tempfile
from pathlib import Path
from typing import Optional

from .slowrevpy import slowrevpy

DEFAULT_SPEED_COEFFICIENT = 0.65
DEFAULT_FILE_FORMAT = "mp3"
DEFAULT_POSE = "."

# region Parser
parser = prs.ArgumentParser(
    prog="slowrevpy",
    description="Python module that helps creating slowed and reverbed audio",
    epilog="For the examples of how to use it check the repository: https://github.com/Jrol123/slowedreverb_main",
)
parser.add_argument(
    "audio",
    type=str,
    help="destination",
)
parser.add_argument(
    "-s",
    "--speed",
    dest="speed_coefficient",
    type=float,
    default=DEFAULT_SPEED_COEFFICIENT,
    help="Speed coefficient",
)
parser.add_argument(
    "-n",
    "--new_filename",
    dest="output_filename",
    type=str,
    default=None,
    help="Name of the output file. Doesn't work for dir processing",
)
parser.add_argument(
    "-o",
    "--output_dir",
    dest="output_dir",
    type=str,
    default=DEFAULT_POSE,
    help="Relative/Global path to the output dir",
)
parser.add_argument(
    "-f",
    "--format",
    dest="file_format",
    type=str,
    default=DEFAULT_FILE_FORMAT,
    help="Output format (e.g. mp3, wav, flac). Ignored when a filename is given",
)
# parser.add_argument('-s', dest='silent_mode', help='NoAdditionalInfo')
# endregion Parser


def __file_processing(
    filename: str,
    speed_coefficient: float,
    output_filename: Optional[str],
    output_dir: str,
    ext_global: str,
    temporary_folder_path: str,
):
    """
    Обработка файлов.

    Args:
        filename (str): Название файла.
        speed_coefficient (float): Коэффициент выходной скорости от исходной.
        output_filename (str | None): Выходное имя файла.
        output_dir (str): Выходное положение файла. Задаётся локальное или глобальное положение.
        ext_global (str): Формат файла.
        temporary_folder_path (str): Путь к временной папке.
    """
    print(f"Now processing {filename}")

    if output_filename is None:
        ext = ext_global.lstrip(".")
        stem = os.path.splitext(os.path.basename(filename))[0]
        output_filename = f"{stem}_slowedreverb_{speed_coefficient}.{ext}"
    else:
        ext = output_filename.split(".")[-1]
    print(
        f"Трэк будет сохранён в формате {ext} в файл {output_filename} в папку {output_dir}"
    )

    slowrevpy(
        filename,
        ext,
        output_filename,
        output_dir,
        speed_coefficient,
        temporary_folder_path,
    )


def __dir_processing(
    audio_path: str,
    speed_coefficient: float,
    output_dir: str,
    file_format: str,
    temporary_folder_path: str,
) -> list[str]:
    """
    Обработка папки.

    Сохраняет структуру подпапок при пакетном экспорте.
    """
    source = Path(audio_path).resolve()
    output = Path(output_dir).resolve()
    bad_items: list[str] = []

    def report_error(error: OSError) -> None:
        print(error)
        bad_items.append(str(error.filename or error))

    for current, dirs, files in os.walk(source, onerror=report_error):
        folder = Path(current)
        # Не обрабатываем результаты, если вывод находится внутри исходной папки.
        dirs[:] = [d for d in dirs if (folder / d).resolve() != output]
        if not files:
            continue

        target = output / folder.relative_to(source)
        try:
            target.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            report_error(error)
            continue

        for name in files:
            path = folder / name
            try:
                __file_processing(
                    str(path),
                    speed_coefficient,
                    None,
                    str(target),
                    file_format,
                    temporary_folder_path,
                )
            except Exception as error:
                print(f"Error happened while processing file {path}: {error}")
                bad_items.append(str(path.relative_to(source)))

    return bad_items


def __check_args(
    audio_path: str,
    speed_coefficient: float,
    output_filename: Optional[str],
    output_dir: str,
    file_format: str,
):
    if audio_path == "":
        raise ValueError("Неправильно выбран объект для обработки!")
    if not isinstance(speed_coefficient, float):
        raise ValueError("Скорость должна быть выражена числами!")
    if speed_coefficient == 0:
        raise ValueError("Скорость не может быть нулевой!")
    # TODO: Добавить обработку плохих названий выходных файлов/папок


# code_embedder:MainProcessingFucntion start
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
    # code_embedder:MainProcessingFucntion end
    if not os.path.isabs(output_dir):
        output_dir = os.path.realpath(output_dir)

    os.makedirs(output_dir, exist_ok=True)

    with tempfile.TemporaryDirectory() as temp_dir:
        if os.path.isdir(audio_path):
            bad_items = __dir_processing(
                audio_path,
                speed_coefficient,
                output_dir,
                file_format,
                temp_dir,
            )
            if bad_items:
                print("Во время обработки возникли проблемы со следующими файлами: ")
                for item in bad_items:
                    print(item)
        else:
            __file_processing(
                audio_path,
                speed_coefficient,
                output_filename,
                output_dir,
                file_format,
                temp_dir,
            )
    print("Все файлы были обработаны!")


def cli():
    args = parser.parse_args()
    __check_args(
        args.audio,
        args.speed_coefficient,
        args.output_filename,
        args.output_dir,
        args.file_format,
    )
    main_processing(
        args.audio,
        args.speed_coefficient,
        args.output_filename,
        args.output_dir,
        args.file_format,
    )


# TODO: Добавить возможность кастомизировать реверберации
if __name__ == "__main__":
    cli()
