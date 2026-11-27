"""Проверки общей памяти, копирования массива и диапазона CSV."""

import csv
import tempfile
import unittest
from pathlib import Path

from src.codec import encode_program
from src.interpreter import run_file, write_dump
from src.parser import read_source
from src.vm import Machine

ROOT = Path(__file__).resolve().parents[1]


class MemoryTests(unittest.TestCase):
    """Проверить базовые команды и модель памяти машины."""

    def test_copy_array(self):
        """Массив из пяти значений копируется с 256 на 300 без изменения."""
        program = encode_program(read_source(ROOT / "examples/copy.json"))
        machine = Machine(program).run()
        expected = [10, 20, 30, 40, 50]
        self.assertEqual(machine.memory[256:261], expected)
        self.assertEqual(machine.memory[300:305], expected)

    def test_self_modifying_code(self):
        """Запись в будущую команду меняет дальнейшее исполнение."""
        instructions = [
            {"A": 4, "B": 21}, {"A": 5, "B": 3},
            {"A": 4, "B": 999}, {"A": 4, "B": 555},
        ]
        machine = Machine(encode_program(instructions)).run()
        self.assertEqual(machine.accumulator, 999)
        self.assertEqual(machine.memory[1], 999)

    def test_dump_includes_both_boundaries(self):
        """Одноэлементный диапазон CSV содержит ровно одну строку данных."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "memory.csv"
            machine = Machine(b"")
            machine.memory[42] = 123
            write_dump(machine, output, 42, 42)
            with output.open(encoding="utf-8", newline="") as stream:
                self.assertEqual(list(csv.reader(stream)), [
                    ["address", "value"], ["42", "123"],
                ])

    def test_invalid_program_and_size(self):
        """Поврежденные программы и неверный размер памяти отклоняются."""
        cases = [(b"a", 32), (bytes(8), 1), (b"", 0), (b"", 1 << 24)]
        for program, size in cases:
            with self.subTest(size=size), self.assertRaises(ValueError):
                Machine(program, size)

    def test_invalid_address(self):
        """Адрес за пределами выделенной памяти вызывает ошибку."""
        for address in [-1, 4096, True]:
            with self.subTest(address=address), self.assertRaises(ValueError):
                Machine(b"").check_address(address)

    def test_unknown_command(self):
        """Нулевое слово не считается допустимой инструкцией."""
        with self.assertRaisesRegex(ValueError, "Адрес команды 0"):
            Machine(bytes(4)).run()

    def test_empty_program(self):
        """Пустая программа завершается сразу."""
        machine = Machine(b"").run()
        self.assertEqual(machine.pc, 0)
        self.assertEqual(machine.accumulator, 0)

    def test_run_file(self):
        """Интерпретатор читает бинарный файл и создает CSV."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "copy.bin"
            output = Path(directory) / "copy.csv"
            instructions = read_source(ROOT / "examples/copy.json")
            binary.write_bytes(encode_program(instructions))
            machine = run_file(binary, output, 300, 304)
            self.assertEqual(machine.memory[300:305], [10, 20, 30, 40, 50])
            self.assertTrue(output.is_file())


if __name__ == "__main__":
    unittest.main()
