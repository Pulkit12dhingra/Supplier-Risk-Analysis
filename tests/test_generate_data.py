"""The generator has to produce the same CSV files on every run."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "generate_data.py"
OUTPUTS = ("supplier_data.csv", "customer_reviews.csv", "country_risk.csv")


def generate_in(directory):
    """Run the generator with `directory` as its working directory."""
    data = Path(directory) / "data"
    data.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=directory,
        check=True,
        capture_output=True,
        text=True,
    )
    return {name: (data / name).read_bytes() for name in OUTPUTS}


class GenerateDataReproducibilityTest(unittest.TestCase):
    def test_two_runs_write_the_same_files(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            first_run = generate_in(first)
            second_run = generate_in(second)

        for name in OUTPUTS:
            self.assertEqual(
                first_run[name],
                second_run[name],
                f"{name} differs between two runs of the same generator",
            )


if __name__ == "__main__":
    unittest.main()
