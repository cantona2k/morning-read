import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills/morning-read" / "scripts")
)
import morning as m


class Delivery(unittest.TestCase):
    def setUp(self):
        self.assertTrue(
            (m.ROOT / "scripts/delivery.py").exists(), "No opt-in delivery path"
        )
        import delivery as d

        self.d = d
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.h = Path(tmp.name)
        self.c = m.defaults()
        self.c["feeds"] = []
        self.dte = m.today(self.c).isoformat()
        self.payload = {
            "date": self.dte,
            "rows": [
                {
                    "tag": "Space",
                    "title": "Example",
                    "text": "Unit test only",
                    "author": "Editor",
                    "url": "https://example.org/a",
                }
            ],
        }
        m.build(self.h, self.c, self.payload)
        self.cfg = {
            "repository": "sample-user/example-reader",
            "telegram": False,
            "automatic": False,
        }

    def test_no_default(self):
        with patch.object(self.d, "github", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                self.d.release(self.h, self.c, self.cfg, "wrong", m)
            self.assertEqual(self.d.config(self.h)["repository"], "")
            with self.assertRaises(ValueError):
                self.d.configured(dict(self.cfg, repository="evil/org/other"))

    def test_scope_and_integrity(self):
        self.assertEqual(
            self.d.site(self.cfg), "https://sample-user.github.io/example-reader/"
        )
        with patch.object(self.d, "github", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                self.d.release(self.h, self.c, self.cfg, None, m)
            with self.assertRaises(ValueError):
                self.d.release(self.h, self.c, dict(self.cfg, automatic=True), None, m)
            raw = (self.h / "index.html").read_text()
            (self.h / "index.html").write_text(raw + "altered")
            with self.assertRaises(ValueError):
                self.d.release(self.h, self.c, self.cfg, m.digest(self.h)[:16], m)

    def test_publish_isolation(self):
        import base64

        def fake(path, payload=None):
            if "contents/index.html" in path:
                if payload is not None:
                    self.assertEqual(
                        base64.b64decode(payload["content"]),
                        (self.h / "index.html").read_bytes(),
                    )
                    return {"content": {"sha": "new"}}
                return {
                    "sha": "new",
                    "content": base64.b64encode(
                        (self.h / "index.html").read_bytes()
                    ).decode(),
                }
            if path.endswith("/contents"):
                return [{"name": "README.md"}]
            if path.endswith("/pages"):
                return {
                    "html_url": self.d.site(self.cfg),
                    "source": {"branch": "main", "path": "/"},
                }
            return {
                "full_name": self.cfg["repository"],
                "private": False,
                "default_branch": "main",
            }

        with (
            patch.object(self.d, "github", side_effect=fake),
            patch.object(self.d, "visible", return_value=True),
        ):
            self.d.release(self.h, self.c, self.cfg, m.digest(self.h)[:16], m)
            self.assertTrue((self.h / "published.json").exists())

    def test_notifications(self):
        c = dict(self.cfg, telegram=True)
        mid = m.digest(self.h)[:16]
        d = self.d
        with patch.object(d, "bot", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                d.notify(self.h, self.c, c, mid, m)
        with (
            patch.dict(os.environ, {"MORNING_READ_CHAT_ID": "1234"}),
            patch.object(d, "visible", return_value=True),
        ):
            m.dump(
                self.h / "published.json",
                {"url": d.site(c), "digest": m.digest(self.h), "day": self.dte},
            )

            def fake(method, **payload):
                if method == "getChat":
                    return {"id": 1234, "type": "private"}
                self.assertEqual(method, "sendMessage")
                self.assertIn("1 story", payload["text"])
                self.assertNotIn("Example", payload["text"])
                return {"message_id": 17, "chat": {"id": 1234}, "text": payload["text"]}

            with patch.object(d, "bot", side_effect=fake) as b:
                d.notify(self.h, self.c, c, mid, m)
                d.notify(self.h, self.c, c, mid, m)
                self.assertEqual(b.call_count, 2)


if __name__ == "__main__":
    unittest.main()
