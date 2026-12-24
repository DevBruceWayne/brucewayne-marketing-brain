import tempfile
import unittest
from pathlib import Path

from brain import (
    add_idea,
    create_draft,
    format_report,
    init_vault,
    lint_post,
    log_post,
    search_brain,
    update_metrics,
)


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
            self.assertEqual(rows[0]["bookmark_rate"], 1.5)

    def test_idea_draft_and_search(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init_vault(root)
            idea_id = add_idea(root, "16 GB Mac ile bulut derleme", "saha-notu", "https://x.com/example")
            self.assertEqual(idea_id, 1)
            self.assertTrue((root / "02-formatlar" / "fikir-havuzu.md").exists())

            draft = create_draft(root, "saha-notu", "Grok Build Testi", "16 GB Mac RAM dolunca...")
            self.assertTrue(draft.exists())
            text = draft.read_text(encoding="utf-8")
            self.assertIn("fmt: saha-notu", text)
            self.assertIn("16 GB Mac RAM dolunca...", text)

            log_post(root, "https://x.com/DevBruceWayne/status/3", "saha-notu", "Grok Build Testi")
            res = search_brain(root, "Grok")
            self.assertEqual(len(res["posts"]), 1)
            self.assertEqual(len(res["ideas"]), 0)

            res_mac = search_brain(root, "Mac")
            self.assertEqual(len(res_mac["ideas"]), 1)

    def test_lint_post_rules(self) -> None:
        clean = "Bugun kendi X buyumemiz icin sifir bagimlilikli bir CLI yazdim."
        self.assertEqual(lint_post(clean), [])

        dirty = "Hype yok — guzel arac https://example.com\n1. Birinci\n2. Ikinci\nâ"
        issues = lint_post(dirty)
        self.assertEqual(len(issues), 5)


if __name__ == "__main__":
    unittest.main()
