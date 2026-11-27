"""CLI ассемблера JSON → промежуточные команды → машинный код."""

import argparse
import sys
from pathlib import Path

from .codec import encode_instruction, encode_program
from .parser import read_source


def add_arguments(parser):
    """Добавить пути файлов и режимы ассемблера в CLI."""
    parser.add_argument("source", help="Исходная программа JSON")
    parser.add_argument("output", help="Выходной двоичный файл")
    parser.add_argument("--test", action="store_true", help="Показать команды")
    parser.add_argument(
        "--stage1", action="store_true", help="Только промежуточные поля"
    )


def assemble_file(source, output):
    """Собрать файл и вернуть внутренние команды и готовые байты."""
    instructions = read_source(source)
    data = encode_program(instructions)
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return instructions, data


def execute(args):
    """Выполнить выбранный этап и вывести требуемый результат."""
    if args.stage1:
        instructions = read_source(args.source)
        if args.test:
            for item in instructions:
                print(f"A={item['A']}, B={item['B']}")
        print(f"Разобрано команд: {len(instructions)}")
        return
    instructions, data = assemble_file(args.source, args.output)
    if args.test:
        for item in instructions:
            data_bytes = encode_instruction(item)
            print(", ".join(f"0x{byte:02X}" for byte in data_bytes))
    print(f"Размер двоичного файла: {len(data)} байт")


def main(argv=None):
    """Запустить ассемблер и показать понятное сообщение при ошибке."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    args = parser.parse_args(argv)
    try:
        execute(args)
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
