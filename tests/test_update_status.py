"""Tests for the interactive status updater."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import update_status


class UpdateStatusTests(unittest.TestCase):
    def test_main_updates_stats_and_escapes_status_text(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            script_path = root / "script.js"
            index_path = root / "index.html"
            script_path.write_text(
                'const STATS = [\n  ["Spirit", 80],\n  ["Eros", 1],\n];\n',
                encoding="utf-8",
            )
            index_path.write_text(
                '<p class="status">Existing<span class="cursor">_</span></p>\n',
                encoding="utf-8",
            )
            answers = iter(("95", "0", "A <new> & clear status"))

            with (
                patch.object(update_status, "SCRIPT", script_path),
                patch.object(update_status, "INDEX", index_path),
                patch("builtins.input", side_effect=lambda _prompt: next(answers)),
            ):
                result = update_status.main()

            self.assertEqual(result, 0)
            self.assertIn('["Spirit", 95]', script_path.read_text(encoding="utf-8"))
            self.assertIn('["Eros", 0]', script_path.read_text(encoding="utf-8"))
            self.assertIn("A &lt;new&gt; &amp; clear status", index_path.read_text(encoding="utf-8"))
            updated_page = index_path.read_text(encoding="utf-8")
            self.assertIn(
                '<p class="status">A &lt;new&gt; &amp; clear status'
                '<span class="cursor" aria-hidden="true">_</span></p>',
                updated_page,
            )
            self.assertNotIn("Existing", updated_page)
            self.assertNotIn("status-history", updated_page)

    def test_blank_answers_keep_values(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            script_path = root / "script.js"
            index_path = root / "index.html"
            original_script = 'const STATS = [\n  ["Spirit", 80],\n];\n'
            original_page = '<p class="status">Existing<span class="cursor">_</span></p>\n'
            script_path.write_text(original_script, encoding="utf-8")
            index_path.write_text(original_page, encoding="utf-8")
            answers = iter(("", ""))

            with (
                patch.object(update_status, "SCRIPT", script_path),
                patch.object(update_status, "INDEX", index_path),
                patch("builtins.input", side_effect=lambda _prompt: next(answers)),
            ):
                result = update_status.main()

            self.assertEqual(result, 0)
            self.assertEqual(script_path.read_text(encoding="utf-8"), original_script)
            self.assertEqual(index_path.read_text(encoding="utf-8"), original_page)


if __name__ == "__main__":
    unittest.main()
