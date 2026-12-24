import tempfile
import unittest
from pathlib import Path

from brain import format_report, init_vault, log_post, update_metrics


class MarketingBrainTests(unittest.TestCase):
    def test_init_log_metric_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init_vault(root)
            self.assertTrue((root / "01-marka-kurallari" / "ses-tonu.md").exists())
            self.assertTrue((root / "data" / "marketing.db").exists())

            log_post(root, "https://x.com/DevBruceWayne/status/1", "saha-notu", "16 GB Mac + Grok")
            log_post(root, "https://x.com/DevBruceWayne/status/2", "maliyet-karti", "OSS Rehberi")

            self.assertTrue(update_metrics(root, "https://x.com/DevBruceWayne/status/1", 1929, 14, 29))
            self.assertTrue(update_metrics(root, "https://x.com/DevBruceWayne/status/2", 453, 3, 4))

            rows = format_report(root)
            self.assertEqual(rows[0]["fmt"], "saha-notu")
            self.assertEqual(rows[0]["total_bookmarks"], 29)
            self.assertEqual(rows[0]["total_views"], 1929)


if __name__ == "__main__":
    unittest.main()
