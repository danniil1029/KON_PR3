"""Демонстрация всех этапов и трех векторных программ варианта 10."""

import json
from pathlib import Path

from .assembler import assemble_file
from .interpreter import run_file
from .isa import COMMAND_BYTES

ROOT = Path(__file__).resolve().parents[1]
VECTOR_START = 256
RESULT_START = 300
VECTOR_LENGTH = 9


def load_cases():
    """Прочитать входные данные и эталонные результаты трех примеров."""
    path = ROOT / "examples/cases.json"
    return json.loads(path.read_text(encoding="utf-8"))


def check_case(machine, case):
    """Проверить итог второго вектора и сохранность первого."""
    first = machine.memory[VECTOR_START:VECTOR_START + VECTOR_LENGTH]
    result = machine.memory[RESULT_START:RESULT_START + VECTOR_LENGTH]
    if first != case["first"]:
        raise ValueError("Первый вектор изменился при вычислении.")
    if result != case["expected"]:
        raise ValueError("Результат УВМ не совпадает с эталоном.")
    return result


def show_case(case, result):
    """Вывести поэлементную таблицу вычислений и итоговый вектор."""
    print(f"\n{case['title']}")
    print(f"{'i':>3} {'Значение':>12} {'Сдвиг':>9} {'Результат':>12}  HEX")
    for index, (value, shift, actual) in enumerate(zip(
        case["first"], case["second"], result
    )):
        print(f"{index:>3} {value:>12} {shift:>9} {actual:>12}  {actual:08X}")
    print(f"Первый вектор сохранен. Второй вектор: {result}")
    print("Проверка результата: ОК")


def run_example(case, output):
    """Собрать и выполнить один векторный JSON-файл на УВМ."""
    name = case["file"]
    binary = output / f"{name}.bin"
    dump = output / f"{name}.csv"
    assemble_file(ROOT / "examples" / f"{name}.json", binary)
    machine = run_file(
        binary, dump, VECTOR_START, RESULT_START + VECTOR_LENGTH - 1
    )
    result = check_case(machine, case)
    show_case(case, result)
    print(f"Дамп памяти: {dump}")


def run_basic_example(name, output, start, end):
    """Собрать и запустить программу отдельного этапа."""
    binary = output / f"{name}.bin"
    assemble_file(ROOT / "examples" / f"{name}.json", binary)
    machine = run_file(binary, output / f"{name}.csv", start, end)
    print(f"{name}: {machine.memory[start:end + 1]}")


def run_demo(output=None):
    """Показать байты из PDF, базовые операции и три векторные задачи."""
    output = Path(output) if output is not None else ROOT / "build"
    print("УЧЕБНАЯ ВИРТУАЛЬНАЯ МАШИНА | ВАРИАНТ 10")
    print("JSON → машинный код → исполнение → дамп CSV")
    _, data = assemble_file(ROOT / "examples/spec.json", output / "spec.bin")
    print("\nТестовые байты из спецификации:")
    for offset in range(0, len(data), COMMAND_BYTES):
        chunk = data[offset:offset + COMMAND_BYTES]
        print(", ".join(f"0x{byte:02X}" for byte in chunk))
    print(f"Размер двоичного файла: {len(data)} байт")
    print("\nПроверка копирования и циклического сдвига:")
    run_basic_example("copy", output, 300, 304)
    run_basic_example("rol", output, 256, 257)
    for case in load_cases():
        run_example(case, output)
    print("\nВсе три векторные программы успешно выполнены.")
