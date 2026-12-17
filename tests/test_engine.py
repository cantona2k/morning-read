"""Offline regression tests. Never use a default home or credentials."""

import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "skills/morning-read"
sys.path.insert(0, str(ROOT / "scripts"))


class Reader(unittest.TestCase):
    def setUp(self):
        self.assertTrue((ROOT / "scripts/morning.py").exists(), "No portable reader")
        import morning as m

        self.m = m
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)

    def test_no_accounts(self):
        m = self.m
        with (
            patch.object(m, "fetch", side_effect=AssertionError),
            patch.object(m.subprocess, "run", side_effect=AssertionError),
        ):
            path = m.demo(self.home)
            h = path.read_text()
            self.assertIn("Morning Read", h)
            self.assertIn("application/json", h)
            self.assertIn('data-tone="dark"', h)
            self.assertIn("noindex", h)
            self.assertFalse((self.home / "settings.json").exists())

    def test_rank_and_dedup(self):
        m = self.m
        c = m.defaults()
        c.update(
            sections=["News"],
            companies=["GNOME"],
            topics=["Python"],
            avoid=["blockchain"],
            voices=["Ada"],
        )
        d = m.today(c)
        r = {
            "title": "Unrelated",
            "text": "Brief",
            "author": "Source",
            "tag": "News",
            "url": "https://example.org/a",
        }
        x = m.select(
            [
                r,
                dict(
                    r, title="GNOME event", url="https://example.org/b?utm_source=xyz"
                ),
                dict(r, title="GNOME event", url="https://example.org/c"),
                dict(r, title="blockchain GNOME", url="https://example.org/d"),
            ],
            c,
            [],
        )
        self.assertEqual(len(x), 2)
        self.assertEqual(x[0]["title"], "GNOME event")
        self.assertEqual(x[0]["url"], "https://example.org/b")
        self.assertEqual(m.select([r], c, [dict(date=d.isoformat(), rows=x)]), [])

    def test_injection_and_privacy(self):
        m = self.m
        c = m.defaults()
        c["topics"] = ["DO_NOT_COPY_THIS"]
        raw = {
            "title": "One",
            "text": "Read",
            "author": "Name",
            "tag": "News",
            "url": "https://example.org/1",
            "private": "MARKER",
        }
        for u in [
            "javascript:alert(1)",
            "file:///etc/hosts",
            "https://user:pw@example.org/a",
            "https://localhost/a",
            "https://192.168.1.1/c",
            "https://example.org/b?access_token=secret",
            "https://evil.test/\nboom",
        ]:
            with self.assertRaises(ValueError):
                m.safe_url(u)
        r = m.story(raw)
        self.assertNotIn("private", r)
        with self.assertRaises(ValueError):
            m.story(dict(raw, text="</script><img src=x>"))
        h = m.render(c, [dict(date=m.today(c).isoformat(), rows=[r], notice="")])
        self.assertNotIn("DO_NOT_COPY_THIS", h)
        self.assertNotIn("MARKER", h)

    def test_due(self):
        c = self.m.defaults()
        c["time"] = "06:30"
        c["timezone"] = "Europe/Berlin"
        m = self.m
        for d, t in [("2026-07-14", 4), ("2026-12-14", 5)]:
            point = dt.datetime.fromisoformat(d + "T00:00:00+00:00").replace(
                hour=t, minute=30
            )
            self.assertTrue(m.due(c, point))
            self.assertFalse(m.due(c, point - dt.timedelta(minutes=1)))

    def test_history(self):
        m = self.m
        c = m.defaults()
        day = m.today(c)
        a = [
            {"date": (day - dt.timedelta(days=i)).isoformat(), "rows": []}
            for i in range(-1, 34)
        ]
        self.assertEqual(len(m.window(a, day)), 30)

    def test_no_unsafe_links(self):
        m = self.m
        with self.assertRaises(ValueError):
            m.safe_url("https://example.org/../../bad?token=test")
        with self.assertRaises(ValueError):
            m.parse_feed(
                b'<!DOCTYPE foo [<!ENTITY x "y">]><rss/>',
                "feed",
                "News",
                dt.date.today(),
                2,
            )


if __name__ == "__main__":
    unittest.main()
