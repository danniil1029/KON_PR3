"""Коды и ограничения команд из спецификации варианта 10."""

COMMAND_BYTES = 4
OPCODE_BITS = 4
CONSTANT_BITS = 20
ADDRESS_BITS = 23
WORD_BITS = 32
WORD_MASK = (1 << WORD_BITS) - 1
ADDRESS_SPACE = 1 << ADDRESS_BITS
DEFAULT_MEMORY_SIZE = 4096
OPCODES = {
    "LOAD_CONST": 4,
    "READ": 8,
    "WRITE": 5,
    "ROL": 3,
}
COMMAND_NAMES = {code: name for name, code in OPCODES.items()}


def validate_fields(instruction):
    """Проверить поля A и B одной команды."""
    if not isinstance(instruction, dict):
        raise ValueError("Команда должна быть объектом.")
    if set(instruction) != {"A", "B"}:
        raise ValueError("Внутренняя команда должна содержать поля A и B.")
    opcode = instruction["A"]
    operand = instruction["B"]
    if type(opcode) is not int or opcode not in COMMAND_NAMES:
        raise ValueError(f"Неизвестный код операции: {opcode}.")
    bits = CONSTANT_BITS if opcode == OPCODES["LOAD_CONST"] else ADDRESS_BITS
    limit = 1 << bits
    if type(operand) is not int or not 0 <= operand < limit:
        raise ValueError(f"Поле B: нужно целое число от 0 до {limit - 1}.")
