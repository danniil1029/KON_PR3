"""CLI интерпретатора и сохранение диапазона памяти в CSV."""

import argparse
import csv
import sys
from pathlib import Path

from .isa import DEFAULT_MEMORY_SIZE
from .vm import Machine


def check_range(machine, start, end):
    """Проверить включительные границы диапазона дампа."""
    machine.check_address(start)
    machine.check_address(end)
    if start > end:
        raise ValueError("Начало диапазона не должно быть больше конца.")


def write_dump(machine, output, start, end):
    """Сохранить адрес и десятичное значение каждой ячейки в CSV."""
    check_range(machine, start, end)
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["address", "value"])
        for address in range(start, end + 1):
            writer.writerow([address, machine.memory[address]])


def run_file(program, output, start, end, memory_size=DEFAULT_MEMORY_SIZE,
             trace=False):
    """Прочитать бинарный файл, выполнить команды и сохранить дамп."""
    machine = Machine(Path(program).read_bytes(), memory_size)
    check_range(machine, start, end)
    machine.run(trace=trace)
    write_dump(machine, output, start, end)
    return machine


def add_arguments(parser):
    """Добавить параметры интерпретатора в CLI."""
    parser.add_argument("program", help="Двоичный файл программы")
    parser.add_argument("output", help="Выходной дамп CSV")
    parser.add_argument("--start", type=int, required=True, help="Первый адрес")
    parser.add_argument("--end", type=int, required=True, help="Последний адрес")
    parser.add_argument("--memory-size", type=int, default=DEFAULT_MEMORY_SIZE)
    parser.add_argument("--trace", action="store_true", help="Показать команды")


def execute(args):
    """Исполнить параметры CLI и сообщить о сохранении результата."""
    machine = run_file(
        args.program, args.output, args.start, args.end,
        args.memory_size, args.trace,
    )
    print(f"Выполнено команд: {machine.pc}. Дамп: {args.output}")


def main(argv=None):
    """Запустить отдельный CLI интерпретатора."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_arguments(parser)
    try:
        execute(parser.parse_args(argv))
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
