---
name: env
description: Show how to load, reload, check and undo a part of this project (app, extension, frontend, backend) locally, on staging or on production, from the project's environment guide, and answer how to set something up for the first time (a first iPhone build, an account, signing, a device) from its how-to articles. Use when the user says "/env", "/env staging", "/env backend production", or asks how to launch, rebuild, restart, deploy or roll back a part of the product, or "how do I set up / install / connect …" in this project. Not for environment variables.
---

# /env

Shows what is written in `docs/environment.md`, in the root folder. It reads and shows: it runs none of the commands in the guide, and writes only a how-to article that is missing. If "Documents" in Project facts (root `CLAUDE.md`) names another file for the environment guide, use that one.

Each part and environment is one section, `## <Part>: <environment>`:

```bash
grep -nE '^## .+: ' docs/environment.md
```

**"How do I…", or words that fit an article** in `docs/how-to/`: look there first, also for other words with the same meaning.

```bash
grep -rilE '<word>|<other word>' docs/how-to docs/environment.md 2>/dev/null
```

- **One fits:** show it as it is written, with its path. It says `Worked on`: the one-time steps are done, so say that and show what is left, unless they want all of it.
- **Nothing answers it:** work it out, answer, and save the article in the same turn, as "How-to articles" in `docs/orchestration.md` says: the article, the link in the guide, and the question with its path in your memory. Don't ask whether to save it.

Otherwise it is about loading a part:

1. **No file, or no section:** say that nothing is created yet, then explain in your own words:
   - Nobody has to write it. Agents create it the next time a feature passes review or a bug is fixed, from the project's own build, deploy and CI files, and ask only what those don't say.
   - It will hold the exact commands for each part and environment, with where to run each and why, and for a native app also a script that rebuilds and opens it, `scripts/rebuild-<tag>.sh`.
   - To have it now, they can say "create the environment guide". Only then follow "Environment guide" in `docs/orchestration.md`.
2. **One section:** show it at once.
3. **Several:** words after `/env` narrow the list (`/env staging`, `/env backend production`); `/env all` shows everything. One left: show it. Several left: let the user pick, with the question tool if you have it, else a numbered list. More than four: ask for the part first, then the environment. Show the section they picked and ask nothing else.
   No section matches their words: say so and offer the ones that exist.

**Show** the section as it is written, commands in their own `bash` blocks, with its warning and its "Not tried yet" line. Don't shorten it or add commands. It links a "First time" article that doesn't say `Worked on` yet: show that article before the section. End with the path of the file.

If they say a command worked or failed, that is a correction to the guide or the article: follow "Environment guide" in `docs/orchestration.md`, and write `Worked on <date>` if it worked.
