"""Verify media-import-log-router through its installed CLI."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path



def command(*args, expected=0, input=None, cwd=None):
    """Run the installed command and require the expected exit status."""
    result = subprocess.run(["media-import-log-router", *args], input=input, text=True, cwd=cwd,
                            capture_output=True, timeout=12)
    if result.returncode != expected:
        raise AssertionError(f"status {result.returncode}: {result.stderr}")
    return result


class CommandTests(unittest.TestCase):
    """Exercise the external command and its resulting state."""


    def test_each_record_reaches_one_journal(self):
        """Check both named routes and the default destination."""
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            rows = [
                {"import_id": "AC-42", "route": "ingest", "message": "Read image"},
                {"import_id": "AC-42", "route": "catalog", "message": "Added title"},
                {"import_id": "AC-42", "message": "Complete"},
            ]
            incoming = root / "events.ndjson"
            incoming.write_text("".join(json.dumps(row) + "\n" for row in rows))
            output = root / "journals"
            command(incoming, output)
            self.assertEqual(sorted(p.name for p in output.iterdir()),
                             ["catalog.ndjson", "ingest.ndjson", "main.ndjson"])
            for name, row in zip(("ingest", "catalog", "main"), rows):
                self.assertEqual((output / f"{name}.ndjson").read_text().splitlines(), [json.dumps(row)])
        print("AC-42: ingest, catalog, and main each contain one event.")


if __name__ == "__main__":
    unittest.main()
