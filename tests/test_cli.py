"""Проверки реального запуска CLI и файлов, которые он создает."""

import csv
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def call_cli(*arguments):
    """Запустить отдельный процесс из любой рабочей папки."""
    return subprocess.run(
        [sys.executable, str(ROOT / "run.py"), *map(str, arguments)],
        cwd=ROOT.parent, capture_output=True, text=True, encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=20,
    )


class CliTests(unittest.TestCase):
    """Проверки сборки, исполнения и понятных сообщений об ошибках."""

    def test_stage1_has_no_binary(self):
        """Режим этапа 1 показывает поля и не пишет машинный код."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "test.bin"
            result = call_cli(
                "assemble", ROOT / "examples/spec.json", output,
                "--stage1", "--test",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("A=4, B=665", result.stdout)
            self.assertFalse(output.exists())

    def test_assemble_and_run(self):
        """Два отдельных CLI создают бинарный файл и правильный CSV."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "copy.bin"
            dump = Path(directory) / "copy.csv"
            assembled = call_cli(
                "assemble", ROOT / "examples/copy.json", binary, "--test"
            )
            self.assertEqual(assembled.returncode, 0, assembled.stderr)
            self.assertEqual(binary.stat().st_size, 80)
            executed = call_cli(
                "run", binary, dump, "--start", 300, "--end", 304, "--trace"
            )
            self.assertEqual(executed.returncode, 0, executed.stderr)
            self.assertIn("LOAD_CONST", executed.stdout)
            with dump.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([int(row["value"]) for row in rows],
                             [10, 20, 30, 40, 50])

    def test_bad_dump_range(self):
        """Перевернутый диапазон вызывает ошибку без создания дампа."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "empty.bin"
            dump = Path(directory) / "bad.csv"
            binary.write_bytes(b"")
            result = call_cli(
                "run", binary, dump, "--start", 10, "--end", 5
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Ошибка:", result.stderr)
            self.assertFalse(dump.exists())

    def test_missing_input(self):
        """Отсутствующий исходник возвращает ненулевой код без traceback."""
        with tempfile.TemporaryDirectory() as directory:
            result = call_cli(
                "assemble", Path(directory) / "missing.json",
                Path(directory) / "out.bin",
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Ошибка:", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_demo(self):
        """Демонстрация собирает все три примера и создает дампы."""
        with tempfile.TemporaryDirectory() as directory:
            result = call_cli("demo", "--output-dir", directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.count("Проверка результата: ОК"), 3)
            for number in range(1, 4):
                self.assertTrue(
                    (Path(directory) / f"vector_{number}.csv").is_file()
                )


if __name__ == "__main__":
    unittest.main()
