"""Общая точка входа: ассемблер, интерпретатор, демонстрация и тесты."""

import argparse
import sys
import unittest

from . import assembler, interpreter
from .demo import ROOT, run_demo


def build_parser():
    """Создать четыре подкоманды программы."""
    parser = argparse.ArgumentParser(description="УВМ, вариант 10")
    commands = parser.add_subparsers(dest="action")
    assemble = commands.add_parser("assemble", help="Собрать JSON в байты")
    assembler.add_arguments(assemble)
    run = commands.add_parser("run", help="Выполнить бинарную программу")
    interpreter.add_arguments(run)
    demo = commands.add_parser("demo", help="Показать все примеры")
    demo.add_argument("--output-dir", help="Папка для результатов")
    commands.add_parser("test", help="Запустить все автоматические тесты")
    return parser


def run_tests():
    """Выполнить unittest и вернуть код завершения для командной строки."""
    tests = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    return 0 if result.wasSuccessful() else 1


def main(argv=None):
    """Выбрать действие; без аргументов запустить демонстрацию."""
    args = build_parser().parse_args(argv)
    try:
        if args.action == "assemble":
            assembler.execute(args)
        elif args.action == "run":
            interpreter.execute(args)
        elif args.action == "test":
            return run_tests()
        else:
            run_demo(getattr(args, "output_dir", None))
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0
