# App workflow for Claude Code

Four agents (analyst, developer, code reviewer, QA) and the commands `/feature` and `/bug`, for any app in any language.

## Install

Needs Claude Code, git and Python 3.9 or newer. Once per computer:

```bash
git clone <address of this repo> ~/app-workflow
python3 ~/app-workflow/install.py
```

Then open a new Claude Code session:

| Project | Type |
| --- | --- |
| From scratch | `/new-project` |
| Already has code | `/new-project ~/my-app` |

Claude looks at an existing project first and changes nothing before your yes. Files that exist are never overwritten.

Without Claude: `python3 ~/app-workflow/new-project.py ~/my-app --name "My App" --repo app:.`, then replace every `TODO` in `CLAUDE.md`. `--check` shows what a project lacks.

## Update

```bash
git -C ~/app-workflow pull
python3 ~/app-workflow/install.py
python3 ~/app-workflow/new-project.py ~/my-app --update
```

The last line is needed once per project. Your `CLAUDE.md`, specs, bugs and knowledge packs are kept.

## What is where

| Path | Holds |
| --- | --- |
| `guide.html` | the full guide, open it in a browser |
| `template/` | what every project gets. Change agents and commands here |
| `skills/` | `/new-project` and `/improve-agents` |
| `knowledge/` | starter packs. Yours grow in `~/.claude/agent-knowledge/` |
| `example-project-facts.md` | well-filled Project facts |
