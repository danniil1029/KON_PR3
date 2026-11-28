"""Выполнение трех обязательных программ над векторами длины девять."""

import unittest

from src.isa import OPCODES
from src.codec import encode_program
from src.demo import ROOT, load_cases
from src.parser import read_source
from src.vm import Machine


class VectorTests(unittest.TestCase):
    """Сравнить результат УВМ с независимой моделью и эталонными данными."""

    def test_three_vector_programs(self):
        """Первый вектор сохраняется, второй заменяется правильным итогом."""
        cases = load_cases()
        self.assertEqual(len(cases), 3)
        for case in cases:
            with self.subTest(program=case["file"]):
                self.check_vector_case(case)

    def check_vector_case(self, case):
        """Собрать JSON, исполнить машинный код и сверить девять элементов."""
        self.assertEqual(len(case["first"]), 9)
        self.assertEqual(len(case["second"]), 9)
        source = ROOT / "examples" / f"{case['file']}.json"
        instructions = read_source(source)
        machine = Machine(encode_program(instructions)).run()
        expected = []
        for value, shift in zip(case["first"], case["second"]):
            bits = f"{value:032b}"
            count = shift % 32
            expected.append(int(bits[count:] + bits[:count], 2))
        self.assertEqual(case["expected"], expected)
        self.assertEqual(machine.memory[256:265], case["first"])
        self.assertEqual(machine.memory[300:309], expected)
        self.assertEqual(sum(item["A"] ==
                             OPCODES["ROL"] for item in
                             instructions), 9)


if __name__ == "__main__":
    unittest.main()
