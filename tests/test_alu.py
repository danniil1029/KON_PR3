"""Проверка циклического сдвига, переноса старшего бита и команды ROL."""

import random
import unittest
from pathlib import Path

from src.alu import rol32
from src.codec import encode_program
from src.parser import read_source
from src.vm import Machine

ROOT = Path(__file__).resolve().parents[1]


class AluTests(unittest.TestCase):
    """Независимая проверка АЛУ через перестановку двоичной строки."""

    def test_wrap_high_bit(self):
        """Старший бит возвращается в младший вместо потери."""
        self.assertEqual(rol32(0x80000000, 1), 1)
        self.assertEqual(rol32(0x80000001, 1), 3)
        self.assertEqual(rol32(0xFFFFFFFF, 17), 0xFFFFFFFF)

    def test_shift_modulo_32(self):
        """Нулевой сдвиг и полные обороты сохраняют слово."""
        for shift in [0, 32, 64, 96]:
            self.assertEqual(rol32(0x12345678, shift), 0x12345678)
        self.assertEqual(rol32(5, 33), 10)

    def test_against_binary_string(self):
        """Случайные значения сравниваются с независимой строковой моделью."""
        generator = random.Random(10)
        for _ in range(300):
            value = generator.getrandbits(32)
            shift = generator.randrange(1 << 20)
            bits = f"{value:032b}"
            count = shift % 32
            expected = int(bits[count:] + bits[:count], 2)
            self.assertEqual(rol32(value, shift), expected)

    def test_rol_program(self):
        """Отдельная программа сохраняет проверяемые результаты 1 и 20."""
        program = encode_program(read_source(ROOT / "examples/rol.json"))
        machine = Machine(program).run()
        self.assertEqual(machine.memory[256:258], [1, 20])

    def test_operand_order_and_accumulator(self):
        """Сдвигается память, величина сдвига берется из аккумулятора."""
        program = encode_program([
            {"A": 4, "B": 5}, {"A": 5, "B": 256},
            {"A": 4, "B": 3}, {"A": 3, "B": 256},
        ])
        machine = Machine(program).run()
        self.assertEqual(machine.memory[256], 40)
        self.assertEqual(machine.accumulator, 3)


if __name__ == "__main__":
    unittest.main()
