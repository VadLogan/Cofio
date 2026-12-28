---
name: app-workflow
description: Show the installed version of the app workflow framework (/feature, /bug, the four agents) update it to the newest version from its repository, or send an agent or command improved in this project to that repository as a pull request, so other projects get it. Use when the user types /app-workflow, /app-workflow update or /app-workflow share, wants to use an improved agent in another project, or asks which version of the workflow or framework they have, whether there is a newer one, or to update the framework itself.
---

# /app-workflow

Run it from the current folder, so it also finds the version of this project:

- `/app-workflow` → `python3 {{SOURCE}}/workflow.py`. Report installed, newest and project version, and what is new in one line each. Changes nothing.
- `/app-workflow update` → `python3 {{SOURCE}}/workflow.py update`. It only moves forward to the repository's version and stops on uncommitted changes or when both sides have new commits. If it stops, explain why and propose the fix; don't discard, stash or force anything without the user's yes.

## `/app-workflow share`

Sends what this project improved in the agents, `/feature`, `/bug` or the process document. Run it in the project's root.

1. `python3 {{SOURCE}}/workflow.py share` shows the difference and sends nothing.
2. Read it as someone with another product, in another language. These files are shared, so product names, paths, customer data, secrets and rules for one language don't belong in them. Such a fact goes into this project's "Project facts" or, for a language or platform, to `/improve-agents`. Fix that in the project first.
3. Show the user the files, the change in a few lines, anything you moved out, and a short title. Wait for their yes: it pushes a branch and opens a pull request.
4. `python3 {{SOURCE}}/workflow.py share "<title>" [file …]`, with files to send only some. Without `gh` it prints a link where the user opens the pull request.

The user merges it. Then in each other project: `/app-workflow update`, and yes to updating the project. If it says that the framework changed the same lines, update this project first and combine the two.

## After version or update

If this project's version is older than the installed one, offer to update the project, as "Update a project" in the `new-project` skill says. Other projects are updated from their own folder.

If commands changed, tell the user to open a new session: they load at the start. If no repository is connected, ask for its address and connect it after their yes; pushing needs their yes too.
