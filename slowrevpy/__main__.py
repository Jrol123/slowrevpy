import argparse as prs
import os.path
from typing import Optional
from .slowrevpy import DEFAULT_TEMPORARY_FOLDER_NAME, slowrevpy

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
    nargs="?",
    dest="speed_coefficient",
    type=float,
    default=DEFAULT_SPEED_COEFFICIENT,
    help="Speed coefficient",
)
parser.add_argument(
    "-n",
    "--new_filename",
    nargs="?",
    dest="output_filename",
    type=str,
    default=None,
    help="Name of the output file. Doesn't work for dir processing",
)
parser.add_argument(
    "-o",
    "--output_dir",
    nargs="?",
    dest="output_dir",
    type=str,
    default=DEFAULT_POSE,
    help="Relative/Global path to the output dir",
)
parser.add_argument(
    "-f",
    "--format",
    nargs="?",
    dest="file_format",
    type=str,
    default=DEFAULT_FILE_FORMAT,
    help="Format of the output file(s). Applies only when name is None",
)
parser.add_argument(
    "-t",
    "--temporary_folder",
    nargs="?",
    dest="temporary_folder",
    type=str,
    default=DEFAULT_TEMPORARY_FOLDER_NAME,
    help="Name of the temporary folder",
)
# parser.add_argument('-s', dest='silent_mode', help='NoAdditionalInfo')
# endregion Parser


def __file_processing(
    filename: str,
    speed_coefficient: float,
    output_filename: Optional[str],
    output_dir: str,
    ext_global: str,
    temporary_folder_name: str,
):
    """
    Обработка файлов.

    Args:
        filename (str): Название файла.
        speed_coefficient (float): Коэффициент выходной скорости от исходной.
        output_filename (str | None): Выходное имя файла.
        output_dir (str): Выходное положение файла. Задаётся локальное или глобальное положение.
        ext_global (str): Формат файла.
        temporary_folder_name (str): Название временной папки
    """
    print(f"Now processing {filename}")

    if output_filename is None:
        ext = ext_global
        output_filename = (
            ".".join(filename.split("\\")[-1].split(".")[:-1])
            + "_slowedreverb_"
            + str(speed_coefficient)
            + "."
            + ext
        )
    else:
        ext = output_filename.split(".")[-1]
    print(f"Трэк будет сохранён в формате {ext} В файл {output_filename}")

    slowrevpy(filename, ext, output_filename, output_dir, speed_coefficient, temporary_folder_name)


def __dir_processing(dir: str, *args):
    """
    Обработка папок.

    Args:
        dir (str): Путь к папке.
    """
    for item in os.listdir(dir):

        if not os.path.isfile(os.path.join(dir, item)):
            __dir_processing(os.path.join(dir, item), *args)

        # При впихивании папки output_filename не работает.
        print("Processing: " + item)
        try:
            # TODO: Обрабатывать только муз файлы
            __file_processing(os.path.join(dir, item), *args)
        except Exception as e:
            print(f"Error happened while processing file {item}: \n" + str(e))
        finally:
            print("Done\n")


# code_embedder:MainProcessingFucntion start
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
    # code_embedder:MainProcessingFucntion end
    try:
        os.makedirs(temporary_folder_name, exist_ok=False)
    except Exception as e:
        raise OSError("Temporary folder already exists!")
    
    if not os.path.isabs(output_dir):
        output_dir = os.path.realpath(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    if os.path.isdir(audio_path):
        __dir_processing(audio_path, speed_coefficient, None, output_dir, file_format, temporary_folder_name)
    else:
        __file_processing(
            audio_path, speed_coefficient, output_filename, output_dir, file_format, temporary_folder_name
        )
    print("Все файлы были обработаны!")
    
    os.removedirs(temporary_folder_name)

def cli():
    args = parser.parse_args()
    main_processing(
        args.audio,
        args.speed_coefficient,
        args.output_filename,
        args.output_dir,
        args.file_format,
        args.temporary_folder
    )


# TODO: Добавить возможность кастомизировать реверберации
if __name__ == "__main__":
    cli()
