"""Optional transports. No action when installed. Never send local content in a notification."""

import base64
import datetime as dt
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import time
from urllib.request import HTTPRedirectHandler, Request, build_opener

MARK = "<!-- Morning Read · generated reader v1 -->"


def configured(obj):
    if (
        set(obj) != {"repository", "automatic", "telegram"}
        or not isinstance(obj["automatic"], bool)
        or not isinstance(obj["telegram"], bool)
    ):
        raise ValueError("Check delivery.json keys and boolean values")
    repo = obj["repository"]
    if not isinstance(repo, str) or (
        repo
        and not re.fullmatch(
            r"[a-z0-9][a-z0-9-]{0,38}/[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", repo
        )
    ):
        raise ValueError(
            "Expected a dedicated GitHub project: lowercase-owner/repository"
        )
    if not repo and (obj["automatic"] or obj["telegram"]):
        raise ValueError("Link delivery requires a configured Pages project")
    return obj


def config(home):
    f = home / "delivery.json"
    return configured(
        json.loads(f.read_text())
        if f.exists()
        else {"repository": "", "automatic": False, "telegram": False}
    )


def site(cfg):
    owner, name = cfg["repository"].split("/")
    return f"https://{owner}.github.io/{name}/"


def github(path, payload=None):
    argv = ["gh", "api", "--hostname", "github.com", path]
    if payload:
        argv += ["--method", "PUT", "--input", "-"]
    r = subprocess.run(
        argv,
        input=json.dumps(payload) if payload else None,
        capture_output=True,
        text=True,
        timeout=35,
    )
    if r.returncode:
        raise RuntimeError(
            "GitHub request failed. Check gh auth status and Pages settings."
        )
    return json.loads(r.stdout)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def visible(url, raw):
    try:
        with build_opener(NoRedirect()).open(
            Request(
                url + "?check=" + str(time.time_ns()),
                headers={"Cache-Control": "no-cache"},
            ),
            timeout=10,
        ) as r:
            return r.status == 200 and r.read(len(raw) + 1) == raw
    except OSError:
        return False


def snapshot(home, c, m):
    data = m.load(home / "history.json")
    day = m.today(c).isoformat()
    raw = (home / "index.html").read_bytes()
    if (
        not data
        or data[0]["date"] != day
        or raw != m.render(c, data).encode()
        or len(raw) > 950000
    ):
        raise ValueError(
            "No matching current edition under 950 KB. Build and review again."
        )
    return data, raw, hashlib.sha256(raw).hexdigest()


def allowed(home, c, cfg, confirm, m):
    configured(cfg)
    if not cfg["repository"]:
        raise ValueError("Configure a separate Pages project first")
    data, raw, key = snapshot(home, c, m)
    if confirm is not None:
        if confirm != key[:16]:
            raise ValueError("Wrong review ID. Inspect the new page first.")
    else:
        grant = home / "automatic.json"
        if (
            not cfg["automatic"]
            or not grant.exists()
            or m.load(grant) != policy(c, cfg)
        ):
            raise ValueError("Automatic delivery not approved for these settings")
        # A manually supplied file or signed-in selection must never enter unattended publishing.
        if (
            c["social"]
            or not c["feeds"]
            or not (home / "feed-history.json").exists()
            or m.load(home / "feed-history.json")
            != {"digest": key, "settings": policy(c, cfg)}
        ):
            raise ValueError(
                "Automatic publishing is restricted to public feed runs with approved settings"
            )
    return data, raw, key


def policy(c, cfg):
    return {
        "repository": cfg["repository"],
        "consent": hashlib.sha256(
            json.dumps([c, cfg], sort_keys=True).encode()
        ).hexdigest(),
    }


def release(home, c, cfg, confirm, m):
    data, raw, key = allowed(home, c, cfg, confirm, m)
    day = data[0]["date"]
    url = site(cfg)
    project = "repos/" + cfg["repository"]
    meta = github(project)
    if (
        meta["full_name"] != cfg["repository"]
        or meta["private"]
        or meta["default_branch"] != "main"
    ):
        raise ValueError("Use a dedicated public project on main")
    pages = github(project + "/pages")
    if pages.get("html_url") != url or pages.get("source") != {
        "branch": "main",
        "path": "/",
    }:
        raise ValueError("Enable Pages from main / (root), without a custom domain")
    names = {t["name"] for t in github(project + "/contents")}
    if names - {"index.html", "README.md", ".nojekyll", "LICENSE", ".gitignore"}:
        raise ValueError("Use a dedicated empty project with a README")
    path = project + "/contents/index.html"
    before = None
    body = {
        "branch": "main",
        "content": base64.b64encode(raw).decode(),
        "message": "Morning Read " + day,
    }
    if "index.html" in names:
        prev = github(path)
        before = base64.b64decode(prev["content"])
        if MARK.encode() not in before[:180]:
            raise ValueError("Refused to replace an unrelated website")
        body["sha"] = prev["sha"]
        last = home / "published.json"
        if before != raw and (
            not last.exists()
            or m.load(last).get("digest") != hashlib.sha256(before).hexdigest()
        ):
            raise ValueError("Remote site changed independently; check before updating")
    if before != raw:
        response = github(path, body)
        check = github(path)
        if (
            response["content"]["sha"] != check["sha"]
            or base64.b64decode(check["content"]) != raw
        ):
            raise RuntimeError("Remote verification failed")
    for i in range(10):
        if i:
            time.sleep(5)
        if visible(url, raw):
            break
    else:
        raise RuntimeError(
            "Pages not yet verified. Run publish with the same review ID again. No message sent."
        )
    m.dump(home / "published.json", {"day": day, "url": url, "digest": key})
    print("Verified:", url)


def bot(method, **payload):
    token = os.environ.get("MORNING_READ_BOT_TOKEN", "")
    if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
        raise ValueError("Store the Telegram bot token in the environment first")
    try:
        req = Request(
            "https://api.telegram.org/bot" + token + "/" + method,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        with build_opener(NoRedirect()).open(req, timeout=15) as result:
            x = json.load(result)
        if not x.get("ok"):
            raise RuntimeError("Telegram error")
        return x["result"]
    except Exception:
        raise RuntimeError(
            "Telegram did not confirm the request. Check the chat before retrying."
        ) from None


def notify(home, c, cfg, confirm, m):
    data, raw, key = allowed(home, c, cfg, confirm, m)
    day = data[0]["date"]
    url = site(cfg)
    receipt = home / "published.json"
    if (
        not cfg["telegram"]
        or not receipt.exists()
        or m.load(receipt) != {"day": day, "url": url, "digest": key}
    ):
        raise ValueError("Enable Telegram and verify this publication first")
    dest = os.environ.get("MORNING_READ_CHAT_ID", "")
    sent = home / ("notice-" + day + ".json")
    if not dest.isdecimal() or int(dest) <= 0:
        raise ValueError("Set a private Telegram chat ID")
    if sent.exists():
        if m.load(sent).get("message_id"):
            return
        raise RuntimeError(
            "Uncertain previous delivery. Check the chat; do not resend automatically."
        )
    if not visible(url, raw):
        raise RuntimeError("The public page has not caught up")
    chat = bot("getChat", chat_id=dest)
    if chat.get("type") != "private" or str(chat.get("id")) != dest:
        raise ValueError("Not the configured private destination")
    n = len(data[0]["rows"])
    label = ("1 story" if n == 1 else f"{n} stories") + (
        " · 1 podcast" if data[0].get("pick") else ""
    )
    text = f"{c['title']} · {day}\n{label}\n{url}"
    m.dump(sent, {"status": "attempted", "digest": key})
    result = bot(
        "sendMessage",
        chat_id=dest,
        text=text,
        link_preview_options={"is_disabled": True},
    )
    if (
        str(result["chat"]["id"]) != dest
        or result["text"] != text
        or not result.get("message_id")
    ):
        raise RuntimeError("Telegram receipt mismatch")
    m.dump(
        sent, {"status": "confirmed", "digest": key, "message_id": result["message_id"]}
    )
    print("Telegram receipt:", result["message_id"])


def command(a, home, c, m):
    cfg = config(home)
    if a.command == "schedule":
        cmd = [
            sys.executable,
            "-B",
            str(m.ROOT / "scripts/morning.py"),
            "--home",
            str(home),
            "daily",
        ]
        print(
            "Plan only. Run every 15 minutes. First eligible tick at or after",
            c["time"],
            c["timezone"],
        )
        print("*/15 * * * * " + shlex.join(cmd).replace("%", r"\%"))
        return
    if a.command == "review":
        data, raw, key = snapshot(home, c, m)
        print(home / "index.html")
        print(
            "Includes every displayed edition:",
            len(data),
            "· stories:",
            sum(len(i["rows"]) for i in data),
        )
        print("Review ID:", key[:16])
        print("Destination:", site(cfg) if cfg["repository"] else "local only")
        return
    if a.command == "publish":
        release(home, c, cfg, a.confirm, m)
        return
    if a.command == "notify":
        notify(home, c, cfg, a.confirm, m)
        return
    if a.command == "allow-auto":
        _, _, key = allowed(home, c, cfg, a.confirm, m)
        if (
            not cfg["automatic"]
            or c["social"]
            or not c["feeds"]
            or a.repository != cfg["repository"]
        ):
            raise ValueError("Opt in with a dedicated public-feed-only setup")
        if not (home / "published.json").exists() or m.load(
            home / "published.json"
        ) != {"day": m.today(c).isoformat(), "digest": key, "url": site(cfg)}:
            raise ValueError("First publish and verify a reviewed edition")
        if not (home / "feed-history.json").exists() or m.load(
            home / "feed-history.json"
        ) != {"digest": key, "settings": policy(c, cfg)}:
            raise ValueError(
                "Use a clean home with only public feeds and unchanged settings"
            )
        m.dump(home / "automatic.json", policy(c, cfg))
        print("Approved for future daily runs:", site(cfg))
        return
    if a.command == "daily":
        if not m.due(c, dt.datetime.now(dt.timezone.utc)):
            return
        stamp = home / "daily.json"
        day = m.today(c).isoformat()
        if stamp.exists() and m.load(stamp).get("day") == day:
            return
        if cfg["automatic"] and (
            not (home / "automatic.json").exists()
            or m.load(home / "automatic.json") != policy(c, cfg)
        ):
            raise ValueError(
                "Settings changed or consent missing. Review again before automatic publishing."
            )
        m.build(home, c, None, False)
        if cfg["automatic"]:
            release(home, c, cfg, None, m)
            if cfg["telegram"]:
                notify(home, c, cfg, None, m)
        else:
            print("Local reader:", home / "index.html")
        m.dump(stamp, {"day": day})
