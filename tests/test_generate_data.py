import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
GENERATOR = REPOSITORY_ROOT / "scripts" / "generate_data.py"
GENERATED_FILES = (
    "supplier_data.csv",
    "customer_reviews.csv",
    "country_risk.csv",
)


class GenerateDataTests(unittest.TestCase):
    def _generate(self, directory: Path) -> dict[str, bytes]:
        (directory / "data").mkdir()
        subprocess.run(
            [sys.executable, str(GENERATOR)],
            cwd=directory,
            check=True,
            capture_output=True,
            text=True,
        )
        return {
            name: (directory / "data" / name).read_bytes()
            for name in GENERATED_FILES
        }

    def test_same_seed_produces_identical_csv_files(self) -> None:
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            first_outputs = self._generate(Path(first))
            second_outputs = self._generate(Path(second))

        self.assertEqual(first_outputs, second_outputs)

    def test_generated_datasets_have_expected_row_counts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            outputs = self._generate(Path(directory))

        supplier_rows = list(csv.DictReader(outputs["supplier_data.csv"].decode().splitlines()))
        review_rows = list(csv.DictReader(outputs["customer_reviews.csv"].decode().splitlines()))
        country_rows = list(csv.DictReader(outputs["country_risk.csv"].decode().splitlines()))
        self.assertEqual(len(supplier_rows), 50)
        self.assertEqual(len(review_rows), 200)
        self.assertEqual(len(country_rows), 5)


if __name__ == "__main__":
    unittest.main()
