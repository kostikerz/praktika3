"""Проверки SHL: порядок операндов, запись и отсутствие усечения."""

import unittest
from pathlib import Path

from test_vm import execute

ROOT = Path(__file__).resolve().parents[1]


class AluTests(unittest.TestCase):
    """Сдвиг использует значение регистра и число из ячейки памяти."""

    def test_demonstration(self):
        """Демонстрационная программа сохраняет 3 << 4 = 48."""
        text = (ROOT / "examples/shift_demo.csv").read_text("utf-8")
        machine = execute(text)
        self.assertEqual(machine.memory.read(1024), 4)
        self.assertEqual(machine.memory.read(1040), 48)
        self.assertEqual(machine.registers[2], 3)

    def test_shift_cases(self):
        """Нулевой сдвиг, нулевой операнд и результат шире 64 бит."""
        cases = ((7, 0, 7), (0, 5, 0), (1, 80, 1 << 80))
        for value, shift, expected in cases:
            with self.subTest(value=value, shift=shift):
                machine = execute(
                    f"LOAD_CONST,0,1024\nLOAD_CONST,1,{shift}\n"
                    f"WRITE_MEM,0,1,0\nLOAD_CONST,2,{value}\n"
                    "SHL,1040,2,1024"
                )
                self.assertEqual(machine.memory.read(1040), expected)

    def test_shift_overwrites_its_second_operand(self):
        """Сначала прочитать оба операнда, затем записать на тот же адрес."""
        machine = execute(
            "LOAD_CONST,0,1024\nLOAD_CONST,1,2\nWRITE_MEM,0,1,0\n"
            "LOAD_CONST,2,5\nSHL,1024,2,1024"
        )
        self.assertEqual(machine.memory.read(1024), 20)


if __name__ == "__main__":
    unittest.main()
