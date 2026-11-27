"""Первый этап ассемблера: получение промежуточного представления."""

import argparse

from .parser import read_source


def main(argv=None):
    """Разобрать аргументы и показать поля команд в режиме тестирования."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Исходная программа JSON")
    parser.add_argument("output", help="Путь будущего двоичного файла")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args(argv)
    instructions = read_source(args.source)
    if args.test:
        for instruction in instructions:
            print(f"A={instruction['A']}, B={instruction['B']}")
    print(f"Разобрано команд: {len(instructions)}")


if __name__ == "__main__":
    main()
