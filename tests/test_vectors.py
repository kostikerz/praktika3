"""Три независимых примера итоговой векторной задачи варианта 3."""

import unittest
from pathlib import Path

from test_vm import execute

ROOT = Path(__file__).resolve().parents[1]
CASES = (
    (1, [1, 2, 3, 4, 5], [2, 8, 24, 4, 80]),
    (2, [0, 7, 15, 1, 255], [0, 7, 60, 256, 510]),
    (3, [16, 31, 255, 1024, 65535],
     [256, 992, 65280, 4096, 68718428160]),
)


class VectorTests(unittest.TestCase):
    """Второй вектор заменяется результатом, первый сохраняется."""

    def test_three_vector_programs(self):
        """Сопоставить результаты с заранее вычисленными значениями."""
        for number, first, expected in CASES:
            path = ROOT / f"examples/vector_{number}.csv"
            machine = execute(path.read_text("utf-8"))
            with self.subTest(example=number):
                original = list(machine.memory.dump(1024, 1028).values())
                result = list(machine.memory.dump(1040, 1044).values())
                self.assertEqual(original, first)
                self.assertEqual(result, expected)
                self.assertEqual(machine.executed, 37)


if __name__ == "__main__":
    unittest.main()
