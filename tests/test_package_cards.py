import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "package_cards.py"


class PackageCardsTest(unittest.TestCase):
    def test_generates_preview_and_packages_expected_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cards_dir = root / "demo-cards"
            cards_dir.mkdir()
            (cards_dir / "01-cover.png").write_bytes(b"fake-png-1")
            (cards_dir / "02-card.png").write_bytes(b"fake-png-2")
            (cards_dir / "notes.png").write_bytes(b"ignored-non-numbered")
            (cards_dir / "summary.md").write_text("# Summary\n", encoding="utf-8")
            (cards_dir / "structure.md").write_text("# Structure\n", encoding="utf-8")

            out_zip = root / "out" / "bundle.zip"
            result = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--input-dir", str(cards_dir), "--output", str(out_zip)],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("Packaged 2 images", result.stdout)
            self.assertTrue((cards_dir / "index.html").is_file())
            self.assertTrue(out_zip.is_file())

            with zipfile.ZipFile(out_zip) as zf:
                names = zf.namelist()
            self.assertEqual(
                names,
                ["01-cover.png", "02-card.png", "index.html", "summary.md", "structure.md"],
            )

    def test_preserves_existing_preview_unless_overwrite_flag_set(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cards_dir = root / "custom-preview"
            cards_dir.mkdir()
            (cards_dir / "01-cover.png").write_bytes(b"fake-png-1")
            custom_html = "<!doctype html><title>Custom</title>"
            (cards_dir / "index.html").write_text(custom_html, encoding="utf-8")

            out_zip = root / "bundle.zip"
            subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--input-dir", str(cards_dir), "--output", str(out_zip)],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual((cards_dir / "index.html").read_text(encoding="utf-8"), custom_html)

            subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_PATH),
                    "--input-dir",
                    str(cards_dir),
                    "--output",
                    str(out_zip),
                    "--overwrite-preview",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual((cards_dir / "index.html").read_text(encoding="utf-8"), custom_html)


if __name__ == "__main__":
    unittest.main()
