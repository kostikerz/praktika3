"""Интерпретатор с 32 регистрами и общей памятью команд и данных."""

from .codec import decode_instruction, instruction_spec
from .isa import REGISTER_COUNT
from .memory import Memory


class VirtualMachine:
    """Последовательно выполнять команды до конца исходного файла."""

    def __init__(self, binary):
        """Загрузить байты в общую память; обнулить регистры и PC."""
        self.memory = Memory()
        self.memory.load(binary)
        self.registers = [0] * REGISTER_COUNT
        self.code_size = len(binary)
        self.pc = 0
        self.executed = 0
        self.handlers = {
            "LOAD_CONST": self.load_const,
            "READ_MEM": self.read_mem,
            "WRITE_MEM": self.write_mem,
            "SHL": self.shift_left,
        }

    def fetch(self):
        """Декодировать следующую команду из текущей общей памяти."""
        first = self.memory.read_bytes(self.pc, 1)[0]
        _, spec = instruction_spec(first)
        if self.pc + spec.size > self.code_size:
            raise ValueError(f"Оборванная команда по адресу {self.pc}")
        data = self.memory.read_bytes(self.pc, spec.size)
        command, _ = decode_instruction(data)
        return command, spec.size

    def step(self):
        """Выполнить одну команду и продвинуть счетчик команд."""
        command, size = self.fetch()
        handler = self.handlers.get(command.mnemonic)
        if handler is None:
            raise ValueError(f"Команда еще не реализована: {command.mnemonic}")
        handler(*command.operands)
        self.pc += size
        self.executed += 1

    def run(self):
        """Выполнить программу, возвращая число выполненных команд."""
        while self.pc < self.code_size:
            try:
                self.step()
            except ValueError as error:
                raise ValueError(f"PC={self.pc}: {error}") from error
        return self.executed

    def load_const(self, target, constant):
        """LOAD_CONST B,C: R[B] = C."""
        self.registers[target] = constant

    def read_mem(self, pointer, target):
        """READ_MEM B,C: R[C] = M[R[B]]."""
        self.registers[target] = self.memory.read(self.registers[pointer])

    def write_mem(self, offset, source, base):
        """WRITE_MEM B,C,D: M[R[D] + B] = R[C]."""
        address = self.registers[base] + offset
        self.memory.write(address, self.registers[source])

    def shift_left(self, target, source, shift_address):
        """SHL B,C,D: M[B] = R[C] << M[D], оба операнда беззнаковые."""
        shift = self.memory.read(shift_address)
        result = self.registers[source] << shift
        self.memory.write(target, result)
