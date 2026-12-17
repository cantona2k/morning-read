import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "skills/morning-read"
sys.path.insert(0, str(ROOT / "scripts"))
import delivery as d  # noqa: E402
import morning as m  # noqa: E402


class Modes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.h = Path(tmp.name)
        self.c = m.defaults()
        self.c["time"] = "00:00"
        self.day = m.today(self.c).isoformat()
        self.c["feeds"] = self.c["feeds"][:1]
        self.row = {
            "title": "Demo article",
            "author": "Editor",
            "url": "https://example.org/a",
            "tag": "Space",
            "published": self.day,
            "text": "Example.",
        }
        self.pick = {
            "episode": "https://share.snipd.com/episode/00000000-0000-0000-0000-000000000001",
            "published": self.day,
            "show": "Example",
            "title": "Episode",
            "text": "One point.",
        }

    def test_entirely_local(self):
        with (
            patch.object(
                m, "collect", return_value={"rows": [self.row], "date": self.day}
            ),
            patch.object(d, "github", side_effect=AssertionError),
            patch.object(d, "bot", side_effect=AssertionError),
        ):
            args = SimpleNamespace(command="daily")
            d.command(args, self.h, self.c, m)
            self.assertEqual(m.load(self.h / "daily.json")["day"], self.day)
            self.assertIsNone(d.command(args, self.h, self.c, m))

    def test_automatic(self):
        cfg = {"repository": "sample-user/news", "telegram": False, "automatic": True}
        m.dump(self.h / "delivery.json", cfg)
        with patch.object(
            m, "collect", return_value={"rows": [self.row], "date": self.day}
        ):
            with self.assertRaises(ValueError):
                d.command(SimpleNamespace(command="daily"), self.h, self.c, m)
            m.build(self.h, self.c)
            key = m.digest(self.h)
            m.dump(
                self.h / "published.json",
                dict(day=self.day, url=d.site(cfg), digest=key),
            )
            d.command(
                SimpleNamespace(
                    command="allow-auto", repository=cfg["repository"], confirm=key[:16]
                ),
                self.h,
                self.c,
                m,
            )
            self.assertEqual(d.allowed(self.h, self.c, cfg, None, m)[2], key)
            with self.assertRaises(ValueError):
                d.allowed(self.h, dict(self.c, topics=["Other"]), cfg, None, m)
            m.build(self.h, self.c, {"date": self.day, "rows": [self.row]}, True)
            with self.assertRaises(ValueError):
                d.allowed(self.h, self.c, cfg, None, m)

    def test_aside_adapter(self):
        social = dict(self.c, feeds=[], social=["x"])
        original = dict(
            self.row, url="https://x.com/Example/status/1234567890123456789"
        )
        payload = {
            "outcome": "completed",
            "answer": json.dumps({"rows": [original, self.row]}),
        }
        result = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        with patch.object(m.subprocess, "run", return_value=result) as runner:
            x = m.build(self.h, social)
            self.assertEqual([r["source"] for r in x[0]["rows"]], ["X"])
            self.assertIn("X Following", runner.call_args.args[0][-1])
            self.assertNotIn("LinkedIn Home", runner.call_args.args[0][-1])
            self.assertNotIn("full-access", runner.call_args.args[0])
            self.assertTrue(
                set(runner.call_args.kwargs["env"])
                <= {
                    "HOME",
                    "PATH",
                    "USER",
                    "LANG",
                    "TMPDIR",
                    "LOGNAME",
                    "SHELL",
                    "XDG_CONFIG_HOME",
                    "XDG_STATE_HOME",
                    "XDG_DATA_HOME",
                }
            )

    def test_browser_never_enumerates_process_environment(self):
        import inspect

        self.assertNotIn("environ.items()", inspect.getsource(m.aside))

    def test_add_pick(self):
        m.build(self.h, self.c, {"date": self.day, "rows": [self.row]})
        self.assertTrue(hasattr(m, "add_pick"))
        m.add_pick(self.h, self.c, self.pick)
        s = m.load(self.h / "history.json")[0]
        self.assertEqual(s["rows"][0]["title"], self.row["title"])
        self.assertEqual(s["pick"]["episode"], self.pick["episode"])
        self.assertEqual(m.load(self.h / "feed-history.json"), {})
        with self.assertRaises(ValueError):
            m.add_pick(self.h, self.c, self.pick)

    def test_future_and_expired(self):
        for days in [-7, 1]:
            pick = dict(
                self.pick,
                published=(m.today(self.c) + days * dt.timedelta(days=1)).isoformat(),
            )
            result = m.build(
                self.h,
                self.c,
                {"date": self.day, "rows": [self.row], "pick": pick},
                True,
            )
            self.assertNotIn("pick", result[0])

    def test_tampered_history(self):
        m.build(self.h, self.c, {"date": self.day, "rows": [self.row]})
        data = m.load(self.h / "history.json")
        data[0]["rows"][0]["url"] = "javascript:alert(1)"
        data[0]["date"] = (m.today(self.c) - dt.timedelta(days=1)).isoformat()
        m.dump(self.h / "history.json", data)
        with self.assertRaises(ValueError):
            m.build(self.h, self.c, {"date": self.day, "rows": []})


if __name__ == "__main__":
    unittest.main()
