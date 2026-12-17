import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills/morning-read" / "scripts")
)
import morning as m


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.h = Path(self.tmp.name)
        self.c = m.defaults()
        self.c["feeds"] = []
        self.d = m.today(self.c)
        self.r = {
            "tag": "Space",
            "title": "Example entry",
            "text": "Unit test only",
            "author": "Editor",
            "url": "https://example.org/a",
        }

    def test_cli_exists(self):
        self.assertTrue(hasattr(m, "build"), "No per-user edition builder")

    def test_freshness(self):
        xml = b"<rss><channel><item><title>A</title><link>https://example.org/a</link><pubDate>Thu, 17 Dec 2026 09:00:00 GMT</pubDate></item></channel></rss>"
        self.assertEqual(
            len(m.parse_feed(xml, "Name", "Space", dt.date(2026, 12, 17), 1)), 1
        )
        self.assertEqual(
            m.parse_feed(xml, "Name", "Space", dt.date(2026, 12, 18), 1), []
        )

    def test_merge_and_rerun(self):
        with (
            patch.object(m, "fetch", side_effect=AssertionError),
            patch.object(m.subprocess, "run", side_effect=AssertionError),
        ):
            x = m.build(self.h, self.c, {"date": str(self.d), "rows": [self.r]}, False)
            self.assertEqual(len(x[0]["rows"]), 1)
            self.assertIsNone(m.build(self.h, self.c, None, False))
            with self.assertRaises(ValueError):
                m.build(self.h, self.c, {"date": "2000-01-01", "rows": []}, True)
            self.assertIn("Example entry", (self.h / "index.html").read_text())
            self.assertNotIn("private", (self.h / "index.html").read_text())

    def test_missing_source(self):
        with patch.object(m, "fetch", side_effect=TimeoutError):
            with self.assertRaises(ValueError):
                m.build(self.h, m.defaults(), None, False)
            self.assertFalse((self.h / "index.html").exists())

    def test_podcast(self):
        p = {
            "show": "Test show",
            "title": "Test episode",
            "text": "Test text",
            "episode": "https://share.snipd.com/episode/00000000-0000-0000-0000-000000000001",
            "published": str(self.d),
            "moments": [{"seconds": 42, "label": "First point"}],
        }
        episode = m.build(
            self.h, self.c, {"date": str(self.d), "rows": [self.r], "pick": p}, False
        )[0]
        self.assertEqual(episode["pick"]["moments"][0]["seconds"], 42)
        with self.assertRaises(ValueError):
            m.podcast(dict(p, episode="https://example.org/a"))

    def test_no_mixed_delivery(self):
        with self.assertRaises(ValueError):
            m.settings(dict(self.c, time="25:00"))
        with self.assertRaises(ValueError):
            m.settings(dict(self.c, token="not-a-real-credential"))
        with self.assertRaises(ValueError):
            m.settings(
                dict(
                    self.c,
                    feeds=[
                        {"url": "file:///abc", "name": "Secret", "section": "Space"}
                    ],
                )
            )


if __name__ == "__main__":
    unittest.main()
