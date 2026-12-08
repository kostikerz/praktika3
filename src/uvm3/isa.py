"""Поля команд из спецификации варианта 3, страницы 16-17."""

from dataclasses import dataclass

OPCODE_WIDTH = 7
OPCODE_MASK = (1 << OPCODE_WIDTH) - 1
REGISTER_COUNT = 32


@dataclass(frozen=True)
class Field:
    """Имя, позиция младшего бита и ширина поля команды."""

    name: str
    offset: int
    width: int


@dataclass(frozen=True)
class Specification:
    """Код операции, размер в байтах и упорядоченные операнды."""

    opcode: int
    size: int
    fields: tuple[Field, ...]


SPECS = {
    "LOAD_CONST": Specification(9, 4, (
        Field("B", 7, 5), Field("C", 12, 16),
    )),
    "READ_MEM": Specification(0, 3, (
        Field("B", 7, 5), Field("C", 12, 5),
    )),
    "WRITE_MEM": Specification(73, 4, (
        Field("B", 7, 14), Field("C", 21, 5), Field("D", 26, 5),
    )),
    "SHL": Specification(66, 9, (
        Field("B", 7, 27), Field("C", 34, 5), Field("D", 39, 27),
    )),
}
OPCODES = {spec.opcode: name for name, spec in SPECS.items()}


@dataclass(frozen=True)
class Instruction:
    """Проверенная команда в промежуточном представлении."""

    mnemonic: str
    operands: tuple[int, ...]
    line: int = 0

    def as_fields(self) -> dict[str, int]:
        """Вернуть поля A, B, C, D в порядке спецификации."""
        spec = SPECS[self.mnemonic]
        result = {"A": spec.opcode}
        result.update(zip(
            (field.name for field in spec.fields), self.operands,
        ))
        return result


def make_instruction(name, operands, line=0):
    """Проверить мнемонику, число и диапазоны операндов."""
    name = name.upper()
    if name not in SPECS:
        raise ValueError(f"Неизвестная команда: {name}")
    spec = SPECS[name]
    if len(operands) != len(spec.fields):
        raise ValueError(
            f"{name}: требуется операндов: {len(spec.fields)}"
        )
    for field, value in zip(spec.fields, operands):
        limit = (1 << field.width) - 1
        if type(value) is not int or not 0 <= value <= limit:
            raise ValueError(f"Поле {field.name}: требуется 0..{limit}")
    return Instruction(name, tuple(operands), line)
