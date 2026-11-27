"""Виртуальная машина с аккумулятором и общей памятью команд и данных."""

from .alu import rol32
from .codec import decode_instruction
from .isa import (
    ADDRESS_SPACE,
    COMMAND_BYTES,
    COMMAND_NAMES,
    DEFAULT_MEMORY_SIZE,
    OPCODES,
)


class Machine:
    """Исполнять команды, загруженные в начало единого массива памяти."""

    def __init__(self, program, memory_size=DEFAULT_MEMORY_SIZE):
        """Создать общую память и загрузить команды как 32-битные слова."""
        valid_size = type(memory_size) is int
        if not valid_size or not 0 < memory_size <= ADDRESS_SPACE:
            raise ValueError(f"Размер памяти: от 1 до {ADDRESS_SPACE} слов.")
        if len(program) % COMMAND_BYTES:
            raise ValueError("Размер программы должен быть кратен 4 байтам.")
        self.program_size = len(program) // COMMAND_BYTES
        if self.program_size > memory_size:
            raise ValueError("Программа не помещается в память.")
        self.memory = [0] * memory_size
        for index in range(self.program_size):
            offset = index * COMMAND_BYTES
            data = program[offset:offset + COMMAND_BYTES]
            self.memory[index] = int.from_bytes(data, byteorder="little")
        self.accumulator = 0
        self.pc = 0

    def check_address(self, address):
        """Проверить, что адрес относится к выделенной памяти."""
        if type(address) is not int or not 0 <= address < len(self.memory):
            raise ValueError(f"Адрес {address} находится за пределами памяти.")

    def execute(self, instruction):
        """Выполнить команду с аккумулятором или ячейкой памяти."""
        opcode = instruction["A"]
        operand = instruction["B"]
        if opcode == OPCODES["LOAD_CONST"]:
            self.accumulator = operand
            return
        self.check_address(operand)
        if opcode == OPCODES["READ"]:
            self.accumulator = self.memory[operand]
        elif opcode == OPCODES["WRITE"]:
            self.memory[operand] = self.accumulator
        elif opcode == OPCODES["ROL"]:
            self.memory[operand] = rol32(
                self.memory[operand], self.accumulator
            )

    def run(self, trace=False):
        """Читать и декодировать очередную команду прямо из общей памяти."""
        while self.pc < self.program_size:
            try:
                data = self.memory[self.pc].to_bytes(COMMAND_BYTES, "little")
                instruction = decode_instruction(data)
                self.execute(instruction)
            except ValueError as error:
                raise ValueError(f"Адрес команды {self.pc}: {error}") from error
            if trace:
                name = COMMAND_NAMES[instruction["A"]]
                print(
                    f"{self.pc:04d}: {name:<10} B={instruction['B']:<8} "
                    f"ACC={self.accumulator}"
                )
            self.pc += 1
        return self
