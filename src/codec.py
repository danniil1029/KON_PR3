"""Кодирование команд в четыре байта и обратное декодирование."""

from .isa import COMMAND_BYTES, OPCODE_BITS, validate_fields


def encode_instruction(instruction):
    """Упаковать A в биты 0–3, B начиная с бита 4, little-endian."""
    validate_fields(instruction)
    word = instruction["A"] | (instruction["B"] << OPCODE_BITS)
    return word.to_bytes(COMMAND_BYTES, byteorder="little")


def encode_program(instructions):
    """Соединить машинные представления всех команд."""
    return b"".join(encode_instruction(item) for item in instructions)


def decode_instruction(data):
    """Распаковать команду и проверить код и неиспользуемые биты."""
    if len(data) != COMMAND_BYTES:
        raise ValueError("Команда должна занимать ровно 4 байта.")
    word = int.from_bytes(data, byteorder="little")
    opcode_mask = (1 << OPCODE_BITS) - 1
    instruction = {"A": word & opcode_mask, "B": word >> OPCODE_BITS}
    validate_fields(instruction)
    return instruction
