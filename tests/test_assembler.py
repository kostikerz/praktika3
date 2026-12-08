"""Проверки промежуточного представления и ошибок CSV."""

import unittest
from pathlib import Path

from uvm3.assembler import parse_program

ROOT = Path(__file__).resolve().parents[1]


class AssemblerTests(unittest.TestCase):
    """Поля должны точно совпадать с примерами задания."""

    def test_specification_fields(self):
        """Сравнить все поля четырех эталонных команд."""
        text = (ROOT / "examples/specification.csv").read_text("utf-8")
        actual = [item.as_fields() for item in parse_program(text)]
        self.assertEqual(actual, [
            {"A": 9, "B": 20, "C": 850},
            {"A": 0, "B": 1, "C": 4},
            {"A": 73, "B": 680, "C": 27, "D": 14},
            {"A": 66, "B": 651, "C": 0, "D": 97},
        ])

    def test_csv_and_numbers(self):
        """Поддержать BOM, кавычки, пробелы, hex и комментарии."""
        program = parse_program(
            '\ufeff# текст\n\nload_const, "20", 0x352\n'
        )
        self.assertEqual(program[0].operands, (20, 850))

    def test_invalid_source(self):
        """Отклонить ошибки синтаксиса и переполнение полей."""
        invalid = [
            "UNKNOWN,1", "LOAD_CONST,1", "LOAD_CONST,32,1",
            "LOAD_CONST,0,65536", "READ_MEM,-1,0", "READ_MEM,0,32",
            "WRITE_MEM,16384,0,0", "WRITE_MEM,0,32,0",
            "WRITE_MEM,0,0,32", "SHL,134217728,0,0",
            "SHL,0,32,0", "SHL,0,0,134217728",
            '"LOAD_CONST,0,1', "LOAD_CONST,0,text", ",,",
        ]
        for text in invalid:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, "Строка"):
                    parse_program(text)


if __name__ == "__main__":
    unittest.main()
