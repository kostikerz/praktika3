"""Сквозные проверки реального CLI и файлового JSON-дампа."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_vectors import CASES

ROOT = Path(__file__).resolve().parents[1]


def invoke(*arguments):
    """Запустить приложение отдельным процессом с кодировкой UTF-8."""
    environment = dict(os.environ)
    environment["PYTHONPATH"] = str(ROOT / "src")
    environment["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, "-m", "uvm3", *map(str, arguments)],
        cwd=ROOT, env=environment, capture_output=True,
        text=True, encoding="utf-8", check=False,
    )


class CliTests(unittest.TestCase):
    """Проверять путь CSV -> binary -> интерпретатор -> JSON."""

    def test_vector_dumps(self):
        """Все три файла дают нужные адреса и значения через CLI."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "nested/program.bin"
            dump = Path(directory) / "dump.json"
            for number, first, expected in CASES:
                source = ROOT / f"examples/vector_{number}.csv"
                assembled = invoke("assemble", source, binary)
                self.assertEqual(assembled.returncode, 0, assembled.stderr)
                self.assertIn("Ассемблировано команд: 37", assembled.stdout)
                run = invoke("run", binary, dump, "--range", "1024:1044")
                self.assertEqual(run.returncode, 0, run.stderr)
                values = json.loads(dump.read_text("utf-8"))
                with self.subTest(example=number):
                    self.assertEqual(len(values), 21)
                    self.assertEqual(
                        [values[str(i)] for i in range(1024, 1029)], first,
                    )
                    self.assertEqual(
                        [values[str(i)] for i in range(1040, 1045)],
                        expected,
                    )
                    self.assertTrue(all(
                        values[str(i)] == 0 for i in range(1029, 1040)
                    ))

    def test_invalid_cli(self):
        """Ошибочные аргументы и файл возвращают код 2 без traceback."""
        cases = (
            (), ("run", "x", "y", "--range", "5:2"),
            ("run", "x", "y", "--range", "-1:0"),
            ("run", "x", "y", "--range", "text"),
            ("run", "x", "y", "--range", "0:134217728"),
            ("assemble", "__missing_source__.csv", "build/missing.bin"),
        )
        for arguments in cases:
            with self.subTest(arguments=arguments):
                result = invoke(*arguments)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)

    def test_source_is_not_overwritten(self):
        """Одинаковые пути входа/выхода не должны разрушать исходник."""
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.csv"
            text = "LOAD_CONST,0,1\n"
            source.write_text(text, encoding="utf-8")
            result = invoke("assemble", source, source)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(source.read_text("utf-8"), text)


if __name__ == "__main__":
    unittest.main()
