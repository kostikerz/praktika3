"""Разбор CSV в последовательность проверенных команд."""

import csv
import io

from .isa import make_instruction


def parse_number(token):
    """Прочитать десятичное число или число с префиксом 0x."""
    token = token.strip()
    base = 16 if token.lower().startswith("0x") else 10
    return int(token, base)


def parse_row(row, line):
    """Пропустить пустую строку/комментарий или разобрать команду."""
    if not row or (len(row) == 1 and not row[0].strip()):
        return None
    if row[0].lstrip().startswith("#"):
        return None
    try:
        name = row[0].strip()
        operands = tuple(parse_number(item) for item in row[1:])
        return make_instruction(name, operands, line)
    except ValueError as error:
        raise ValueError(f"Строка {line}: {error}") from error


def parse_program(text):
    """Преобразовать CSV-текст в список Instruction без выполнения."""
    reader = csv.reader(
        io.StringIO(text.lstrip("\ufeff")),
        skipinitialspace=True,
        strict=True,
    )
    program = []
    try:
        for row in reader:
            instruction = parse_row(row, reader.line_num)
            if instruction is not None:
                program.append(instruction)
    except csv.Error as error:
        raise ValueError(
            f"Строка {reader.line_num}: некорректный CSV: {error}"
        ) from error
    return program
