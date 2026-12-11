import csv
import random
import runpy
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
GENERATOR = REPOSITORY_ROOT / "scripts" / "generate_data.py"
GENERATED_FILES = (
    "supplier_data.csv",
    "customer_reviews.csv",
    "country_risk.csv",
)


class _Array(list):
    def round(self, digits: int):
        return _Array(round(value, digits) for value in self)


class _NumpyRandom:
    def __init__(self):
        self._random = random.Random()

    def seed(self, seed: int):
        self._random.seed(seed)

    def randint(self, low: int, high: int, size: int):
        return [self._random.randrange(low, high) for _ in range(size)]

    def choice(self, values, size: int):
        return [self._random.choice(values) for _ in range(size)]

    def uniform(self, low: float, high: float, size: int):
        return _Array(self._random.uniform(low, high) for _ in range(size))


class _DataFrame:
    def __init__(self, columns):
        self.columns = columns

    def to_csv(self, path: str, index: bool = False):
        names = list(self.columns)
        with open(path, "w", newline="", encoding="utf-8") as output:
            writer = csv.DictWriter(output, fieldnames=names)
            writer.writeheader()
            for values in zip(*(self.columns[name] for name in names)):
                writer.writerow(dict(zip(names, values)))


class GenerateDataTests(unittest.TestCase):
    def _generate(self, directory: Path) -> dict[str, bytes]:
        (directory / "data").mkdir()
        fake_numpy = types.ModuleType("numpy")
        fake_numpy.random = _NumpyRandom()
        fake_pandas = types.ModuleType("pandas")
        fake_pandas.DataFrame = _DataFrame
        with patch.dict(sys.modules, {"numpy": fake_numpy, "pandas": fake_pandas}):
            previous_directory = Path.cwd()
            try:
                import os
                os.chdir(directory)
                runpy.run_path(str(GENERATOR), run_name="__main__")
            finally:
                os.chdir(previous_directory)
        return {
            name: (directory / "data" / name).read_bytes()
            for name in GENERATED_FILES
        }

    def test_same_seed_produces_identical_csv_files(self) -> None:
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            self.assertEqual(self._generate(Path(first)), self._generate(Path(second)))

    def test_generated_datasets_have_expected_row_counts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            outputs = self._generate(Path(directory))
        counts = {
            name: len(list(csv.DictReader(content.decode().splitlines())))
            for name, content in outputs.items()
        }
        self.assertEqual(counts, {
            "supplier_data.csv": 50,
            "customer_reviews.csv": 200,
            "country_risk.csv": 5,
        })


if __name__ == "__main__":
    unittest.main()
