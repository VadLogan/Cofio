# Stage: a finished feature, ready to test next to the stable version

Status: agreed with the owner on 2027-01-01, in conversation. Size: medium. One new script with a test, and changes to the process text.

## Intent

When the agents have finished the whole loop, the owner finds the product running and ready to test: the changed part from the feature, everything else from `main`. The stable version stays as it was. The owner only tests and answers "merge" or what is wrong.

**Goals**

- No extra action from the owner for a normal feature or fix.
- The code stays in its pull request until the owner is happy with it.
- Parts the feature doesn't touch come from `main`, unchanged.

**Not goals:** online staging or production, hosting, merging without the owner. `/env` and the environment guide stay as they are.

**It has failed if** the owner has to run a command to test, unmerged code opens the stable version's data, or a branch is merged while a problem found on the stage is open.

## Approaches

1. **A separate stage (chosen).** One permanent second copy per project, with its own data and ports. Costs a small one-time change in projects where two copies would share data.
2. **Swap in place.** The finished build replaces the app in use, as today. Dropped: no stable version during the test, and unmerged code opens real data.
3. **A virtual machine or second macOS user.** Dropped: sign-ins and permissions all over again, which is the opposite of no extra actions.

## The flow

```
code review + QA pass ──► PR opens ──► stage loads by itself ──► "Ready, please test"
          ▲                                                          │
          │                                            problem ◄─────┴─────► "merge"
          └──── fixed on the same branch, in the same PR ◄──┘                   │
                                              stable updated from main, stage closed
```

- **A problem the owner finds** is logged in the feature's `bugs.md` (`Found: <date> · stage`), fixed on the same branch and checked again by code review and QA. Then the stage reloads by itself. The PR stays open all the time.
- **A merge** still needs the owner's word. If a problem from the stage is open, the agent names it first and doesn't merge.
- **After the merge** the agent updates the stable version from `main` with the existing rebuild script or `local` section, and closes the stage.
- **Bug fixes** (`fix/` branches) use the stage the same way, on their light path: no code review or QA agent.
- **One feature on the stage at a time.** The next finished one loads after the merge, or when the owner says "show 013".

## The tool

`scripts/stage.py`, the same in every project, Python 3.9 or newer without packages:

| Command | What it does |
| --- | --- |
| `stage.py up 012` | Takes the branch of 012 in each repo that has one and `main` in the others, builds all parts, then starts and checks them |
| `stage.py down` | Stops what it started and reopens the stable app if it had closed it |
| `stage.py status` | Says what is on the stage, from which branch and commit, and if each part answers |

- Each repo gets one checkout for the stage, `.worktrees/stage-<tag>`. It stays between features, so later builds are quick. It never uses the folder the owner or an agent works in.
- It builds everything before it closes the stable app. If a build fails, the stable app stays open and the agent gets the step and the error. Loading the same feature again closes its old version first, because both are built in the same checkout: a second one would need a second build of everything, and would change the extension's ID and lose its data.
- It stops only processes it started. It asks an app to quit and never kills it.

`scripts/stage.json` says how this project's parts are built, started and checked. Agents write it from the project's own files the first time work is ready. The owner doesn't.

```json
{
  "parts": [
    { "name": "Mac app", "repo": "app",
      "build": "make build",
      "app": "build/My App.app", "args": "-data \"$STAGE_DATA/app\" -port 47900",
      "check": "nc -z 127.0.0.1 47900",
      "replaces": "My App" },
    { "name": "Extension", "repo": "ext",
      "build": "npm ci && TEST_PORT=47900 npm run build",
      "extension": "dist" }
  ]
}
```

All keys are in "Stage" in `template/docs/orchestration.md`, their only home. `replaces` names a stable app that has to be closed during the test, because two copies would react to the same key or text field. `down` opens it again.

## No extra actions: how

| What needed the owner | On the stage |
| --- | --- |
| Loading an extension | A separate browser with its own profile opens with the extension already in it |
| Pairing two parts | The stage has its own port and code, given to both parts when they are built or started |
| macOS permissions | If the stable app is closed during the test, the stage build keeps its ID and certificate, so the permissions still hold. An app that runs beside it has its own ID and asks once |
| Settings files that git ignores | Copied from the main checkout by the script, never printed |
| Test data and sign-in | The stage keeps its own data between features, so a sign-in lasts |

**What can't be automated, once per project:** typing a password in the stage, answering a macOS permission question for a new app ID, and allowing `scripts/stage.py` in Claude Code ("always allow" at the first question). The agent asks for these together, the first time. Agents don't change Claude Code's permissions themselves.

## When a project isn't ready for it

If two copies would share data, the agent doesn't start the stage on the owner's real data. It prepares one small change in the product (a data folder and port that can be set at start) as its own PR, and until that is merged uses today's way and says so.

"Safety" in Project facts wins over the stage, as it does today. Online staging and production commands never go into `stage.json`.

## What changes

- New: `template/scripts/stage.py`, `tests/test_stage.py`.
- `template/docs/orchestration.md`: a "Stage" section, and "When it is ready" uses it.
- `template/.claude/skills/feature/SKILL.md`: `review` opens the PR, loads the stage, handles a problem the owner finds, and updates stable after the merge.
- `template/.claude/skills/bug/SKILL.md`: the same for fixes. `template/CLAUDE.md`: the rule about finished work.
- `new-project.py`: the script reaches new and updated projects. README and `guide.html`. Version 1.7.0.

## Calls made by the builder

- One script for all projects and a small file per project, instead of a script written anew in each: stopping, checking and choosing branches are easy to get wrong and can be tested once.
- "Stage" is the copy on this machine, "staging" stays the online environment.
- The stage never copies sign-ins or data from the stable version.

## Proven

A browser opens with the extension already loaded, and the extension keeps its ID and data. Ordinary Chrome no longer allows it from a command, so the stage uses Playwright's Chromium. It runs with a mock keychain, so macOS asks for no password; sign-ins in it are only as safe as the stage's data folder, which only the owner's user can read.
