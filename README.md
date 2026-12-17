# Morning Read

A morning paper for one person. Pick the topics, companies and writers you follow. Read the result in one column, with links back to every original and a searchable 30-day archive.

**Try it first:** download the ZIP, unzip it and open **[Start Here.html](Start%20Here.html)** in your browser. The sample uses public NASA and ESA stories. No account, payment or software installation needed to read it.

![Morning Read in dark mode, the archive, and light mode](docs/reader.png)

## Build your own

On **macOS or Linux**, use Python 3.11 or newer. No pip dependencies for the reader, wizard or feed collector. Open a terminal in the unzipped folder. Use a short title, a couple of topics and the sources you already trust.

```sh
python3 morning.py doctor
python3 morning.py setup
python3 morning.py build
```

Open the printed `index.html` in a browser. Your settings and history are in `~/.morning-read`, not inside this folder. Run `build --replace` for a new selection on the same day. Otherwise repeat runs stay quiet. Nothing posts online or starts running on a schedule by itself.

**Prefer a ready-made starting point?** Instead of the interactive setup above, run one of these before your first build:

```sh
python3 morning.py setup --from skills/morning-read/examples/technology.json
# OR
python3 morning.py setup --from skills/morning-read/examples/science.json
```

The technology preset follows the GitHub Blog, Simon Willison and Ars Technica. Science follows NASA and ESA. The feed reader sorts and filters short excerpts. It does not pretend a feed description is an editorial analysis. For original writing and research, use an agent.

## Let your agent do the setup

Choose **one** installer. The first command previews the destination. The second copies only the skill and its supporting files. Neither overwrites an existing installation. Run these from the download, not from an unrelated project.

| Agent | Preview | Install |
|---|---|---|
| Hermes Agent | `python3 install.py hermes` | `python3 install.py hermes --confirm` |
| Claude Code | `python3 install.py claude` | `python3 install.py claude --confirm` |
| Codex | `python3 install.py codex` | `python3 install.py codex --confirm` |

Start a fresh session in your agent:

> Set up my morning read. Ask about my interests, who I follow, what I want to skip, and when I want to read. Build a local edition I can review before connecting anything else.

If discovery is off, point the agent to `skills/morning-read/SKILL.md` in the download. Other agents that can read files and run Python can use [the agent brief](AGENTS.md). You do not need all three agents. This is for their **local** versions, not a hosted chat upload.

After the repository is published, Hermes users can also install the skill directory from GitHub:

```sh
hermes skills install OWNER/REPO/skills/morning-read
```

Replace `OWNER/REPO` with the repository you trust. Check the source and scanner report; don’t force an installation. The direct URL of a single Markdown file is not the package.

## Choose what to connect

| Want | How it works |
|---|---|
| A private daily reader | RSS/Atom feeds or your own dated JSON. [Tune the settings](skills/morning-read/references/setup.md). |
| X, LinkedIn, web | Optional [Aside](https://aside.com/) in your own signed-in browser. First run in the foreground. The browser agent may have its own costs. |
| A podcast worth your time | Ask your agent to pick an unplayed episode from the last week with your own read-only [Snipd MCP](https://www.snipd.com/mcp). Add one or two jump points, plus verified YouTube or Spotify links. [How to collect and edit](skills/morning-read/references/sources.md). |
| A permanent phone link | Publish a reviewed copy to a separate GitHub Pages project you control. GitHub Pages is **public**, not a private file transfer. |
| A Telegram notification | Your bot and private chat, only after the published page is verified. One date, story count and link. No duplicated stories. |
| A schedule | `python3 morning.py schedule` prints a plan, not an installed job. The computer must be online and awake. [Scheduling, Pages and Telegram](skills/morning-read/references/delivery.md). |

**Privacy default:** `build` writes locally. No analytics, external fonts or shared server. A public release includes the **entire displayed archive**. Publishing requires review and the specific review ID. Automatic public delivery is opt-in and limited to a separate public-feed-only setup. Signed-in material and agent-edited editions require a fresh review before publication. Keep private feeds, customer names and access tokens out of published content. Even with `noindex`, old versions may live on in Git.

## Read faster

Tap a headline to open or close it. Use the date picker, arrows or a horizontal swipe to change editions. On a keyboard: `J` / `K` move between stories, `Space` opens or closes, `Enter` opens the source, `/` searches and `?` shows the full guide. Light mode is one tap away.

## Checking and removing it

- Run `python3 -B -m unittest discover -s tests` for the offline tests. Delivery tests use local substitutes; they do not publish or message anyone. Optional browser QA: install Playwright separately and run `node tests/reader.cjs "Start Here.html" PATH_TO_EXISTING_SCREENSHOT_FOLDER` from the repository.
- To stop, disable the schedule first. Uninstall a hub installation with `hermes skills uninstall morning-read`; for a manual installation move just the installed `morning-read` folder aside. Your data stays separate. Revoke any grants at the provider. Disable Pages separately if used.
- [MIT](LICENSE) for the code. [Newsreader](skills/morning-read/templates/OFL.txt) is bundled unmodified under the SIL Open Font License. Original posts and feed material belong to their respective authors.
