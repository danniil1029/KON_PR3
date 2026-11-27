"""Разбор программы на языке JSON в список полей A и B."""

import json
from pathlib import Path

from .isa import OPCODES, validate_fields


def parse_command(command):
    """Преобразовать одну запись JSON во внутреннюю команду."""
    if not isinstance(command, dict):
        raise ValueError("Команда должна быть объектом JSON.")
    if set(command) != {"command", "operand"}:
        raise ValueError("Нужны ровно два поля: command и operand.")
    name = command["command"]
    if not isinstance(name, str) or name not in OPCODES:
        raise ValueError(f"Неизвестная команда: {name}.")
    instruction = {"A": OPCODES[name], "B": command["operand"]}
    validate_fields(instruction)
    return instruction


def parse_program(text):
    """Преобразовать текст JSON в список команд с проверкой ошибок."""
    try:
        records = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"Ошибка JSON: {error.msg}.") from error
    if not isinstance(records, list):
        raise ValueError("Программа должна быть массивом JSON.")
    instructions = []
    for number, record in enumerate(records, start=1):
        try:
            instructions.append(parse_command(record))
        except ValueError as error:
            raise ValueError(f"Команда {number}: {error}") from error
    return instructions


def read_source(path):
    """Прочитать программу в UTF-8, включая файлы с BOM из Windows."""
    return parse_program(Path(path).read_text(encoding="utf-8-sig"))
