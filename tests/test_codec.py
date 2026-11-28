"""Побайтовое сравнение с PDF и граничные случаи кодирования."""

import unittest

from src.isa import OPCODES
from src.codec import decode_instruction, encode_instruction, encode_program

SPEC = [
    ({"A": 4, "B": 665}, bytes.fromhex("94 29 00 00")),
    ({"A": 8, "B": 813}, bytes.fromhex("d8 32 00 00")),
    ({"A": 5, "B": 859}, bytes.fromhex("b5 35 00 00")),
    ({"A": 3, "B": 72}, bytes.fromhex("83 04 00 00")),
]


class CodecTests(unittest.TestCase):
    """Проверить правильность расположения полей в байтах."""

    def test_all_spec_bytes(self):
        """Каждая команда точно совпадает с соответствующим тестом PDF."""
        for fields, expected in SPEC:
            with self.subTest(fields=fields):
                self.assertEqual(encode_instruction(fields), expected)
                self.assertEqual(decode_instruction(expected), fields)

    def test_whole_program(self):
        """Полная программа состоит из 16 ожидаемых байтов."""
        actual = encode_program([fields for fields, _ in SPEC])
        expected = bytes.fromhex(
            "94 29 00 00 d8 32 00 00 b5 35 00 00 83 04 00 00"
        )
        self.assertEqual(actual, expected)

    def test_roundtrip_boundaries(self):
        """Минимальные и максимальные поля проходят прямой и обратный путь."""
        for opcode in [4, 8, 5, 3]:
            bits = 20 if opcode == OPCODES["LOAD_CONST"] else 23
            for operand in [0, (1 << bits) - 1]:
                fields = {"A": opcode, "B": operand}
                self.assertEqual(
                    decode_instruction(encode_instruction(fields)), fields
                )

    def test_invalid_machine_code(self):
        """Короткие команды, неизвестные коды и лишние биты отклоняются."""
        for data in [b"", b"\x04", bytes(4), bytes.fromhex("04 00 00 80")]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                decode_instruction(data)


if __name__ == "__main__":
    unittest.main()
