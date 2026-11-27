"""Проверки первого этапа и полей из учебной спецификации."""

import json
import unittest
from pathlib import Path

from src.parser import parse_program, read_source

ROOT = Path(__file__).resolve().parents[1]


class ParserTests(unittest.TestCase):
    """Правильные программы и ошибки исходного текста."""

    def test_spec_fields(self):
        """Поля всех четырех команд совпадают со спецификацией."""
        self.assertEqual(read_source(ROOT / "examples/spec.json"), [
            {"A": 4, "B": 665}, {"A": 8, "B": 813},
            {"A": 5, "B": 859}, {"A": 3, "B": 72},
        ])

    def test_invalid_structure(self):
        """Неверный JSON и неизвестные поля отклоняются."""
        samples = ["{", "{}", "[null]", '[{"command":"UNKNOWN"}]']
        for text in samples:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_program(text)

    def test_invalid_operands(self):
        """Булевы, дробные и выходящие за разрядность числа запрещены."""
        for value in [-1, 1 << 20, True, 1.5, "5"]:
            text = json.dumps([{"command": "LOAD_CONST", "operand": value}])
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_program(text)

    def test_boundary_operands(self):
        """Максимальные разрешенные операнды принимаются."""
        for name, value in [("LOAD_CONST", (1 << 20) - 1),
                            ("READ", (1 << 23) - 1)]:
            text = json.dumps([{"command": name, "operand": value}])
            self.assertEqual(parse_program(text)[0]["B"], value)


if __name__ == "__main__":
    unittest.main()
