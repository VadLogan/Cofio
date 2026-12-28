---
name: app-workflow
description: Show the installed version of the app workflow framework (/feature, /bug, the four agents) and update it to the newest version from its repository. Use when the user types /app-workflow or /app-workflow update, or asks which version of the workflow or framework they have, whether there is a newer one, or to update the framework itself.
---

# /app-workflow

Run it from the current folder, so it also finds the version of this project:

- `/app-workflow` → `python3 {{SOURCE}}/workflow.py`. Report installed, newest and project version, and what is new in one line each. Changes nothing.
- `/app-workflow update` → `python3 {{SOURCE}}/workflow.py update`. It only moves forward to the repository's version and stops on uncommitted changes or when both sides have new commits. If it stops, explain why and propose the fix; don't discard, stash or force anything without the user's yes.

After either one: if this project's version is older than the installed one, offer to update the project, as "Update a project" in the `new-project` skill says. Other projects are updated from their own folder.

If commands changed, tell the user to open a new session: they load at the start. If no repository is connected, ask for its address and connect it after their yes; pushing needs their yes too.
