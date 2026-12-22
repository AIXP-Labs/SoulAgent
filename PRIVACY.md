# SoulAgent Privacy

_Last updated: 2026-12-22 (SoulAgent 1.1.0)_

SoulAgent is a local agent folder with programs of SoulBot's default agent,
packaged as plugins. There is no SoulAgent server, backend or account. The
repository does not include telemetry code, and its own scripts make no network
calls. The bundled AISP and AIAP `SKILL.md` generators ask PyPI for the newest
SoulRun version only when they are run without a version requirement.

## Local Data

SoulAgent's scripts read files from the repository or from paths the user
provides, when the user asks for checks or packaging. Those operations stay on
the local machine unless the user separately chooses to publish, upload, or
share files.

## Running the Programs

The programs run through SoulRun. `soulagent/SKILL.md` has the agent write the
user's message into a file in the user's working folder, and has SoulRun keep
its run records in `.soulrun_cache` in that folder (not in the agent folder):

- A run's records hold the user's words and the answers, and can also hold web
  pages fetched for the run and scripts and drafts the agent wrote.
- SoulRun moves the message file into the run's folder; when a turn starts no
  run, the file stays where the agent wrote it.
- By default SoulRun keeps the newest 100 runs (environment variable
  `CACHE_NUM`) and removes older finished runs only the next time it is used.
- A short log of the doubts and problems noted in the runs, one title each
  (`.execution_cache/_hsaw/` in `.soulrun_cache`), has no limit and stays until
  you delete it.
- SoulRun adds a `.gitignore` when it creates `.soulrun_cache`; it keeps the
  folder out of Git only, not out of backups or synced folders.

The AIAP programs keep their data in their own folders inside the installed
agent folder. For an installed plugin that is the plugin's copy; the
[guide](GUIDE_EN.md#5-where-your-data-goes) says where it is:

- The Yijing program saves each question as asked with a summary of its
  reading and, by default, a memory of recurring topics and recent readings.
  Entries older than 365 days or beyond the newest 100 are removed only when
  the next reading is saved; a log of when readings were saved (without the
  questions) is kept without limit.
- The stock program saves its analyses, claim ledgers, calibration records,
  watchlist, price alerts, feature records and any report the user exports;
  none of it is removed by age. For each symbol and UTC day it keeps only the
  newest 10 analysis records and the newest 10 feature records; the claim
  ledgers of the dropped analyses stay. Exporting the same symbol again on the
  same UTC day replaces that day's report.
- The stock program's signed report export reads, and on first use creates, a
  signing key in the user's home folder, `~/.soulbot/stock_signing_ed25519.key`.
  The key file is an unencrypted private key, protected only by the account's
  file permissions. Every signed report includes that key's public key and key
  ID, so reports signed with the same key can be linked to one another.

The AISP creator writes a skill to the folder you approve. When it evolves a
skill in place, it also keeps complete earlier versions in `.version_history/`
and `.evolution_snapshot/` in that skill's folder. Remove both before you publish
or share the skill, or the old text goes with it.

To remove this data, delete `.soulrun_cache` and any leftover message file in
every working folder you used, the files the programs keep in their folders (listed in
[ARCHITECTURE.md](ARCHITECTURE.md#run-data)) and, if new reports should not be
linked to earlier ones, the signing key; the Yijing program's own history
clearing refuses in this layout. Uninstalling or updating the plugin does not
delete all of this: `.soulrun_cache` and the signing key stay, and the old plugin
copy, with the history in it, can stay on disk for a while (Claude Code 2.1.352
left it there in our test). If the history should be gone, delete that folder
too, and those of earlier versions.

When SoulRun is missing or too old, the agent looks up the current SoulRun
release on PyPI to show the installation plan, and installs it from PyPI only
after the user approves. Some programs ask the host to search or fetch public
web pages, for example market data for a stock analysis. When the user has set
price alerts, the stock program also has the host look up, when the program
starts, the current prices of up to 10 stocks with alerts. Whether and
how that happens is decided by the host and its tools, which may include a shell
command that downloads pages from this machine.

What these requests tell the search service and the visited sites:

- **Stock program:** the symbols involved, including up to 10 from your watchlist
  when you open it, the portfolio overview or the earnings calendar. When it does
  not recognize a stock's name, it searches for the words you typed.
- **Yijing program:** it goes online only for the detailed web explanation of the
  hexagrams, and is told to search for hexagram names, not for your question.
- **AISP creator:** it searches the web only when you allow it, and is told not
  to send private material.

These are instructions that the agent follows, not a technical block.

## Plugin Hosts

When SoulAgent is used through Claude Code or Codex, the host application may
process prompts, files, plugin metadata, and skill contents according to that
host's own privacy policy. SoulAgent does not override or replace the host
privacy model.

## Documentation Website

The website's pages load badge images from `img.shields.io`, and its theme asks
`api.github.com` for the repository's public figures. Both services, and the
site's own host, see a visitor's IP address and browser details. The site sets no
analytics.

## No Runtime Trust Claim

Generated README checks and static validation are local consistency signals.
They are not external trust, provenance, registry approval, or runtime
enforcement proof.

## Contact

For project questions, use the repository at
<https://github.com/AIXP-Labs/SoulAgent>. Changes to this policy are published
in this file.
