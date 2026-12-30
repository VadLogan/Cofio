# Environment guide, `/env` and rebuild scripts: design

Status: agreed with the owner on 2026-12-30, in conversation. Size: a small change.

## Intent

The project owner needs one simple page that says how to load or reload each part of an app (frontend, backend, extension and so on) on staging and production, with the exact bash commands and why and where to run each. When an agent finishes something, the owner should find it already loaded, and be told where it is.

**Not goals:** a deployment tool, deploy scripts for staging or production, setting up hosting or CI.

**It has failed if** a command in the guide is invented, an agent touches staging or production, or a secret ends up in a file.

## Approaches

1. **Agents write the guide as part of the existing steps, `/env` only shows it (chosen by the owner).**
2. **`/env` writes the guide.** Dropped: agents now load finished work themselves, so the same step can write it.
3. **No command at all.** Dropped by the owner: they want to read the current guide directly in Claude Code.
4. **Generated deploy scripts for everything.** Ruled out: the owner wants to see and understand the commands.

## What the owner decided

- The guide is for them, simple, for staging and production.
- `/env`: one section is shown at once, several give a choice, none says nothing is created yet and explains how it will be.
- Native apps get a rebuild script.
- When work is ready, the agent loads it without asking and says that it is ready and where to find it.

## Calls made by the builder

- "Loads it" means on the owner's own machine. Staging and production commands are only ever run by the owner.
- The script builds first, asks the app to quit and never kills it.
- The agent asks first when the change converts or deletes stored data. "Safety" in Project facts wins over the automatic run.
- The guide and scripts live in the root on `main`. The script takes a folder, so it can build a branch's worktree.
- `--check` notes a missing guide but still says `ready`.
- An update no longer overwrites a project's own file when the framework adds one with the same path; it reports it.

The format, the script example and the "Ready" message are in "Environment guide" in `template/docs/orchestration.md`, their only home.
