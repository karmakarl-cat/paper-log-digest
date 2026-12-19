import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from paper_log_digest import summarize


class DigestTest(unittest.TestCase):
    def test_digest_does_not_repeat_log_content(self):
        report = summarize([
            "[00:00:00] [Server thread/INFO]: Done (1.42s)! For help, type help",
            "[00:01:00] [Server thread/INFO]: SampleMiner joined the game",
            "[00:02:00] [Server thread/INFO]: <SampleMiner> example.invalid",
            "[00:02:01] [Server thread/WARN]: Can't keep up! Server tick behind",
            "[00:02:02] [Server thread/ERROR]: secret payload",
            "  at synthetic.stack.Trace",
            "[00:03:00] [Server thread/INFO]: SampleMiner left the game",
            "[00:04:00] [Server thread/INFO]: Stopping server",
        ])
        self.assertEqual(report["levels"], {"INFO": 5, "WARN": 1, "ERROR": 1})
        self.assertEqual(set(report["events"].values()), {1})
        self.assertEqual(report["unparsed_lines"], 1)
        encoded = json.dumps(report)
        for value in ("SampleMiner", "example.invalid", "secret payload", "00:02:00"):
            self.assertNotIn(value, encoded)

    def test_gzip_cli(self):
        with tempfile.TemporaryDirectory() as location:
            archive = Path(location) / "old.log.gz"
            with gzip.open(archive, "wt", encoding="utf-8") as file:
                file.write("[00:01:00] [Server thread/INFO]: SampleMiner joined the game\n")
            result = subprocess.run(
                [sys.executable, "-m", "paper_log_digest", str(archive)],
                text=True, capture_output=True, check=True,
            )
        self.assertEqual(json.loads(result.stdout)["events"]["joins"], 1)

    def test_missing_file_hides_path(self):
        result = subprocess.run(
            [sys.executable, "-m", "paper_log_digest", "synthetic-missing.log"],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("synthetic-missing", result.stderr)
