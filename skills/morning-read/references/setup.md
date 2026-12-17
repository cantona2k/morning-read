# First run

Run commands from the directory containing SKILL.md. The reader needs Python 3.11+ on macOS or Linux. No Python packages to install. If `zoneinfo` cannot locate a city, install the operating system’s time zone data. The reader never needs a vault or a server.

1. `python3 -B scripts/morning.py doctor` checks the local assets and lists optional tools.
2. `python3 -B scripts/morning.py demo` writes a standalone sample to `~/.morning-read/demo.html`. Open it in a browser. The sample never enters the real archive.
3. Run `python3 -B scripts/morning.py setup` to answer the terminal wizard. Or run `python3 -B scripts/morning.py setup --from examples/technology.json` for a working starter. These are alternatives; setup never replaces existing settings.
4. Review `~/.morning-read/settings.json`, then `python3 -B scripts/morning.py build`. Open `~/.morning-read/index.html`. Inspect the actual output with `python3 -B scripts/morning.py review`.

## If an agent is helping

Ask the user for their preferences in conversation. Read a starter and write the agreed JSON to a private file outside the repository. Run `setup --from` with that file. Do not copy their profile from another agent. Never ask for secrets. Topic names train no model; they influence ranking on each run.

## How to tune

- `title` is visible; use a short masthead, e.g. “The Build Log”. `timezone` is an IANA name. `time` is the earliest local time `daily` may start, not a scheduled job by itself.
- `topics`, `companies`, `voices`, `avoid`: comma-separated choices in the wizard become arrays. Use “Apple Watch” rather than “Apple” for precision. A company match adds 6, a preferred voice adds 4 and a topic adds 3. Excluded phrases veto items. Matches are case-insensitive whole phrases across headline, source name and text. This is a boost, not a subscription to a topic. For narrower coverage, change the feeds or ask your agent to curate the input.
- `sections`: choose one to five names, each up to 22 characters. Each feed uses one. For example, “Science”, “Teams”, “Policy”. `max_stories` is 1–25. The highest-ranked item leads; the remainder group into sections. The reader skips repeated links and exact normalised headlines, not all similar events.
- `feeds`: up to 20 public HTTPS RSS or Atom URLs. `lookback_days`: 1–14 calendar dates including the issue date. Avoid feeds with secret tokens, tracking links, redirects to sign-in pages or material you cannot republish. Fetched excerpts are not original reporting. For considered summaries use the agent workflow instead.
- `social`: empty by default. See `sources.md` before enabling. `~/.morning-read/history.json` is private state, not a sharing package. Keep it outside synced or public folders. Logs or backups can retain data beyond the reader’s 30-day window.

**A second build on the same day is silent.** To revise the issue after a settings change use `build --replace`. This replaces the entire day. To keep independent personal and public editions use `--home "$HOME/.morning-read-public"` before the command on every invocation of the public one. To start over, move the private directory aside. Never run two schedulers for one directory.
