# Scheduling and delivery

Local by default. No daemon is bundled. `daily` checks the clock, locks one profile and skips completed dates. The computer must be awake and online. A run starts at or after the configured local time and takes as long as collection needs. Failures are printed locally. Do not run both options.

## Local schedule

- **macOS or Linux:** `python3 -B scripts/morning.py schedule` prints a crontab entry with the interpreter and paths resolved. Inspect it. Add just the printed cron line to your user crontab (`crontab -e`) after approving it. It checks every 15 minutes. A 06:30 target starts at 06:30 if the machine is awake. For another time it starts on the next quarter-hour. Set a minimal PATH including any opted-in tools. To stop, remove the line. Never paste secrets into crontab.
- **Hermes, Claude Code or Codex:** ask your agent to schedule the same `daily` command in its supported scheduler, not to copy credentials. With Hermes, a script job needs a wrapper inside the active profile’s `scripts` directory. Put only a call to the installed script there, using an absolute Python 3.11+ executable, absolute path and `daily` argument. Run the wrapper once locally, then ask for approval to create a paused job with `hermes cron create '30 6 * * *' --timezone Europe/Berlin --name morning-read --script morning-read.sh --no-agent --deliver local --paused`. Substitute the chosen time and time zone. Check `hermes cron list`, then `hermes cron resume JOB_ID` only with permission. The script handles optional Telegram delivery; leave the job destination local. The host may not inherit your shell environment. For MCP-assisted editing, use a scheduled **agent** with access to the skill instead of a script-only job; keep it private and follow `sources.md`.

## Optional public GitHub Pages

**Every story, source, full archive and podcast in the reviewed HTML will be readable by anyone.** Search exclusion is a request, not access control. Old commits, caches and copies can persist. Do not use a private feed, paywalled text or a personal selection you would not put on the open web. Publicly accessible content is not necessarily licensed for redistribution. Prefer original summaries. No blanket right to publish is included.

1. Use a separate public profile. For an automated, feed-only site, complete steps 1–3 **before its first build**. Sign into the [GitHub CLI](https://cli.github.com/) yourself. Create a dedicated, public repository with a README on `main`, not a fork of the skill or another site. In Settings → Pages publish from `main` and `/ (root)`. Use the default `https://owner.github.io/repo/` address, not a custom domain. No GitHub token goes into settings.
2. Create `delivery.json` **beside settings.json**. Example for manual use:

```json
{"repository":"your-user/your-reader", "telegram":false, "automatic":false}
```

3. Set `telegram` to true only for the personal notification below. For hands-off **public RSS only**, set `automatic` to true from the start. This is still inert until explicit activation. Keep `social` empty. An agent-curated or signed-in edition always needs per-edition review and confirmation.
4. Run `build`, open the full local `index.html` and check every date in Archive. Run `review` and verify the site address. Then `python3 -B scripts/morning.py publish --confirm REVIEW_ID` writes **only index.html** via `gh`. It refuses an unrelated index, unexpected repo files or a remote edit. Pages may take minutes. If verification times out, repeat that exact command after the build completes. Never confuse a commit with the served page.
5. For unattended RSS delivery only, after verifying the first manual publish run `python3 -B scripts/morning.py allow-auto --repository your-user/your-reader --confirm REVIEW_ID` and schedule `daily`. A settings change invalidates this approval. Start with a new clean public profile if source history is mixed. Disable immediately by removing the schedule and moving `automatic.json` aside. This does not take down existing Pages content: disable Pages and handle the repository separately.

## Optional Telegram

Use your own bot, start a private chat with it, and store `MORNING_READ_BOT_TOKEN` and `MORNING_READ_CHAT_ID` in a local secret manager supplying the process environment. Never type them into an agent conversation. This package does not read other apps’ credentials. Set `telegram` to true before the reviewed publication. After verified Pages delivery, `python3 -B scripts/morning.py notify --confirm REVIEW_ID` sends a **link only** with date and counts, never files or headlines. With approved automatic RSS, `daily` does this after publishing. The chat must be private. The client records a pending attempt before sending, then verifies Telegram’s response and stores its message ID. If an acknowledgement is uncertain, check the actual chat before moving the dated receipt aside; never blindly retry. No recipients are bundled.
