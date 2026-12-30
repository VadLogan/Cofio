# App workflow for Claude Code

### 📖 [Open the guide](https://vadlogan.github.io/ai-framework/guide.html)

The same guide as a web page, with search and a 3D panel that plays an example feature. Jump to: [Start here](https://vadlogan.github.io/ai-framework/guide.html#start) · [Install](https://vadlogan.github.io/ai-framework/guide.html#installation) · [Set up a project](https://vadlogan.github.io/ai-framework/guide.html#setup) · [Build a feature](https://vadlogan.github.io/ai-framework/guide.html#features) · [Fix a bug](https://vadlogan.github.io/ai-framework/guide.html#bugs) · [The four agents](https://vadlogan.github.io/ai-framework/guide.html#agents) · [Teach the agents](https://vadlogan.github.io/ai-framework/guide.html#teach) · [Problems and fixes](https://vadlogan.github.io/ai-framework/guide.html#problems)

**You decide, four agents do the work.** Describe what you want. An analyst questions it, a developer builds it, a reviewer checks the code and QA tests the result. You answer questions, say when the spec is ready, and merge.

| Step | What happens | What you do | What you get |
| --- | --- | --- | --- |
| [Idea](#feature-new-write-the-spec) | Claude asks why you need it, what done looks like and what is out of scope. Then it writes a draft spec. | Type `/feature new` and answer one question at a time. | `spec.md` with status draft |
| [Analyst](#analyst) | It looks for everything a developer would have to guess: missing states, limits, contradictions, clashes with other features. | Answer its questions, approve its assumptions and say when the spec is complete. | A spec with status ready |
| [Plan](#feature-plan-split-the-work) | Each task belongs to one repo. A change that others depend on goes first. | Read the list once and move out what can wait. | `tasks.md` with the merge order |
| [Developer](#developer) | It works on its own branch, in the language and style of the repo, and writes tests with the code. | Nothing, unless it asks about the spec. | A pushed branch with passing tests |
| [Code review](#code-reviewer) | Architecture, security, correctness, algorithms, screens and tests. Real problems go back to the developer. | Nothing. After the third send-back you decide how to go on. | PASS, or findings with file and line |
| [QA](#qa-engineer) | It plans its tests before it sees the code and tries what users really do. Bugs go back, and the fix is reviewed again. | Say whether it may start the live app. | A result with evidence for each criterion |
| [Merge](#merge-and-finish) | The pull request opens once code review and QA have passed on the same commit. | Try the steps only you can check, then say "merge it". | The feature on main, status done |

Problems found by code review or QA go back to the developer and are checked again.

## Contents

- [Start here](#start-here): [Your first time](#your-first-time) · [What do you want to do?](#what-do-you-want-to-do)
- [Install](#install): [What you need first](#what-you-need-first) · [Install the framework](#install-the-framework) · [Check that it worked](#check-that-it-worked) · [Install on another computer](#install-on-another-computer) · [See the version and update](#see-the-version-and-update) · [Remove it](#remove-it)
- [How it works](#how-it-works): [A framework for any app](#a-framework-for-any-app) · [What only you decide](#what-only-you-decide) · [Where everything lives](#where-everything-lives) · [Three places for information](#three-places-for-information)
- [Files it needs and makes](#files-it-needs-and-makes): [What a project needs before the start](#what-a-project-needs-before-the-start) · [Check if a project is ready](#check-if-a-project-is-ready) · [What setup creates](#what-setup-creates) · [What appears while you work](#what-appears-while-you-work)
- [Set up a project](#set-up-a-project): [A new project from scratch](#a-new-project-from-scratch) · [A project that already has code](#a-project-that-already-has-code) · [When documents are missing](#when-documents-are-missing) · [One repo or several](#one-repo-or-several) · [Fill in Project facts well](#fill-in-project-facts-well) · [Bring a project up to date](#bring-a-project-up-to-date)
- [Build a feature](#build-a-feature): [`/feature`: pick a feature](#feature-pick-a-feature) · [`/feature new`: write the spec](#feature-new-write-the-spec) · [Write criteria QA can check](#write-criteria-qa-can-check) · [Add a design](#add-a-design) · [`/feature plan`: split the work](#feature-plan-split-the-work) · [`/feature dispatch`: start coding](#feature-dispatch-start-coding) · [`/feature review`: code review, then QA](#feature-review-code-review-then-qa) · [When it doesn't pass](#when-it-doesnt-pass) · [Merge and finish](#merge-and-finish) · [`/feature status`: see the board](#feature-status-see-the-board) · [Spend fewer tokens](#spend-fewer-tokens) · [Big features](#big-features) · [Keep ideas in the backlog](#keep-ideas-in-the-backlog) · [Example: one feature from start to finish](#example-one-feature-from-start-to-finish)
- [Fix a bug](#fix-a-bug): [Bug or feature?](#bug-or-feature) · [Report a bug](#report-a-bug) · [Fix it](#fix-it) · [After the merge](#after-the-merge) · [See open bugs](#see-open-bugs)
- [The four agents](#the-four-agents): [Analyst](#analyst) · [Developer](#developer) · [Code reviewer](#code-reviewer) · [QA engineer](#qa-engineer) · [Use one agent on its own](#use-one-agent-on-its-own) · [Change how an agent works](#change-how-an-agent-works) · [Use an improved agent in all projects](#use-an-improved-agent-in-all-projects)
- [Teach the agents](#teach-the-agents): [What the agents know now](#what-the-agents-know-now) · [From an article or best practices](#from-an-article-or-best-practices) · [A whole topic, such as Node.js](#a-whole-topic-such-as-nodejs) · [One rule you already know](#one-rule-you-already-know) · [From your own work](#from-your-own-work) · [Where a lesson belongs](#where-a-lesson-belongs) · [What makes a good lesson](#what-makes-a-good-lesson) · [Correct or remove a lesson](#correct-or-remove-a-lesson) · [Back up the packs](#back-up-the-packs)
- [Reference](#reference): [Names and numbers](#names-and-numbers) · [Read all specs in the browser](#read-all-specs-in-the-browser) · [The setup script](#the-setup-script) · [Problems and fixes](#problems-and-fixes) · [What hasn't been proven yet](#what-hasnt-been-proven-yet)
- [What is where](#what-is-where)

## Start here

You type to Claude in plain words or with five commands. Blocks in this guide go in Claude's message box, unless the line above says **Terminal**.

| Command | What it's for | Where it works |
| --- | --- | --- |
| `/new-project` | Set up this workflow in an app, new or existing | Any folder |
| `/feature` | Plan, build, check and finish a feature | A project that has the workflow |
| `/bug` | Log a problem and get it fixed | A project that has the workflow |
| `/improve-agents` | Teach the agents something new | Any folder |
| `/app-workflow` | Show the framework's version, update it, or share an improved agent | Any folder |

### Your first time

1. **Open Claude Code in the project's root folder.** The `/feature` and `/bug` commands load from there, so they are missing if you open a subfolder.
2. **Look at what exists.** Type `/feature`. You get a numbered list of features, newest first.
3. **Pick a number or describe an idea.** Claude loads that feature and starts its next step, or starts a new spec.

No project has the workflow yet? Begin with [a new project](#a-new-project-from-scratch) or [a project that already has code](#a-project-that-already-has-code).

### What do you want to do?

You don't have to remember exact commands. Saying the same thing in your own words works too.

| I want to | Type this to Claude | Details |
| --- | --- | --- |
| **Projects** |  |  |
| Install the framework | In Terminal: `python3 ~/app-workflow/install.py` | [Install](#install-the-framework) |
| Start an app from scratch | `/new-project` | [New project](#a-new-project-from-scratch) |
| Add the workflow to an app I already have | `/new-project ~/my-app` | [Existing project](#a-project-that-already-has-code) |
| Get the newest agents and commands in another app | `/new-project update ~/my-app` | [Update](#bring-a-project-up-to-date) |
| **Features** |  |  |
| Start a new feature | `/feature new export reports to CSV` | [Write the spec](#feature-new-write-the-spec) |
| Continue a feature | `/feature 012` | [Pick a feature](#feature-pick-a-feature) |
| See what is in progress | `/feature status` | [Status board](#feature-status-see-the-board) |
| Start coding a ready spec | `/feature plan 012, then dispatch it` | [Dispatch](#feature-dispatch-start-coding) |
| Check finished code | `/feature review 012` | [Review](#feature-review-code-review-then-qa) |
| Save an idea for later | `Add to the backlog: dark mode for reports` | [Backlog](#keep-ideas-in-the-backlog) |
| **Bugs** |  |  |
| Report a bug | `/bug the export button stays disabled after an error` | [Report a bug](#report-a-bug) |
| See open bugs | `/bug which bugs are open?` | [Open bugs](#see-open-bugs) |
| Fix a typo quickly | `/bug typo in the header, fix it here` | [Fix a bug](#fix-it) |
| **Agent knowledge** |  |  |
| Teach the agents an article | `/improve-agents https://example.com/article` | [From an article](#from-an-article-or-best-practices) |
| Add or refresh Node.js knowledge | `/improve-agents node` | [A whole topic](#a-whole-topic-such-as-nodejs) |
| Add one rule I know | `/improve-agents node: always set a timeout on fetch` | [One rule](#one-rule-you-already-know) |
| Decide on what the agents learned | `/improve-agents` | [From your work](#from-your-own-work) |

## Install

Install once per computer, then set up each project. It takes one command and a new session.

### What you need first

- **Claude Code**, best in the desktop app. There Claude can start the coding sessions by itself. In a terminal it gives you the command to start each one.
- **Git and Python 3.9 or newer.**
- **A GitHub repo**, if you want pull requests. GitLab and others work too: name the host in Project facts. Without a remote, a feature stops just before the pull request.
- **The GitHub CLI `gh`**, optional. Without it Claude writes the pull request text to a file and gives you a link to open it yourself.

**Terminal:**

```bash
brew install gh
gh auth login
```

### Install the framework

1. **Get the folder.** The framework lives in `~/app-workflow`:

   **Terminal:**

   ```bash
   git clone https://github.com/VadLogan/ai-framework.git ~/app-workflow
   ```
2. **Run the installer:**

   **Terminal:**

   ```bash
   python3 ~/app-workflow/install.py
   ```
3. **Open a new Claude Code session.** Commands load when a session starts.
4. **Set up a project:** [a new one](#a-new-project-from-scratch) or [one that already has code](#a-project-that-already-has-code).

The installer adds `/new-project`, `/improve-agents` and `/app-workflow` to `~/.claude/skills/`, and the knowledge packs to `~/.claude/agent-knowledge/`. It doesn't touch your projects.

### Check that it worked

Type `/new` in a new session. `/new-project` should be in the list. `/feature` and `/bug` appear only inside a project that is set up.

### Install on another computer

The repo is private, so sign in to GitHub there first (`gh auth login`). Then:

**Terminal:**

```bash
git clone https://github.com/VadLogan/ai-framework.git ~/app-workflow
python3 ~/app-workflow/install.py
```

To take along what your agents have learned, copy `~/.claude/agent-knowledge/` too, before you run the installer. It keeps packs that are already there.

### See the version and update

```text
/app-workflow
```

Shows the installed version, the newest one in the repository, the version this project has, and what is new. It changes nothing.

```text
/app-workflow update
```

Gets the newest version and installs it. Then Claude offers to update the project you're in. [Update other projects](#bring-a-project-up-to-date) one by one, and open a new session so changed commands load.

The same from **Terminal:**

```bash
python3 ~/app-workflow/workflow.py
python3 ~/app-workflow/workflow.py update
```

| It says | Do this |
| --- | --- |
| Isn't connected to a repository | Create an empty private repo and connect it once with the two commands it shows |
| Has uncommitted changes | You changed the framework here. Commit the change or undo it, then update again |
| Both sides have new commits | Ask Claude to combine them, or run the command it shows |
| Other skills with these names | Nothing was installed. Look at the files it lists, and use `install.py --force` only if they can be replaced |

To release your own version, raise the number in `template/.claude/workflow-version` and in the menu of `guide.html`, commit and push. If you move the folder, run `install.py` again.

### Remove it

Delete `new-project`, `improve-agents` and `app-workflow` from `~/.claude/skills/`, then the `app-workflow` folder. Projects that are set up keep working, because they have their own copy of the agents and commands. Keep `~/.claude/agent-knowledge/`, their agents read it.

## How it works

The project folder holds the decisions as text files. Agents read those files, so any session can continue where another one stopped.

### A framework for any app

The agents and commands contain only the way of working. They name no language, product or tool, so the same ones build a web shop, an API or a desktop app. What makes them fit your app comes from the app itself:

- **The framework brings** the four agents, the commands, the order of the steps and the format of specs, tasks and bugs.
- **Your project brings** its own documentation, its code and its test commands. Agents read your documents as they are. Nothing is converted or replaced.
- **Project facts connects the two.** It is one section in `CLAUDE.md` that says what the app is, how to test it, and which document to read when.

One feature went through all steps on a small Python app, and setup was tried on five kinds of projects: an empty idea, a Python app on `master`, two GitLab repos with different main branches, a project with its own `CLAUDE.md`, and code without git.

### What only you decide

- **Answers to the analyst.** It asks when different answers would give a different product.
- **When a spec is ready.** Coding starts only after the analyst has no blocking question left and you agree.
- **Whether QA may run the live app.** It can disturb the app you are using, so Claude asks each time.
- **What happens after three failed rounds.** Claude stops and shows you what is still open.
- **Merging.** No code reaches `main` until you say so.
- **What the agents learn.** They propose lessons, you approve them.

### Where everything lives

```text
my-app/
  CLAUDE.md              rules, and "Project facts" about this app
  backlog.md             ideas, not planned yet
  features/
    012-export-report/
      spec.md            what and why, acceptance criteria, status
      design.md          screens and states, only if it needs a design
      tasks.md           who does what, in which order, and check results
      bugs.md            every bug of this feature, open and fixed
  bugs/bugs.md           bugs that belong to no feature
  docs/                  requirements, contract, how the process works
  .claude/agents/        the four agents
  .claude/skills/        /feature and /bug

~/.claude/
  skills/                /new-project, /improve-agents and /app-workflow
  agent-knowledge/       what the agents know about languages and platforms

~/app-workflow/          the framework: installer, this guide
  template/              what every project gets
```

Text files stay on `main`. Only code gets branches.

### Three places for information

| Place | Holds | Shared by |
| --- | --- | --- |
| Agents and commands | How to work: steps, checks, reports. No language, no product | All projects, copied into each one |
| Project facts in `CLAUDE.md` | What is true for this app: repos, test commands, safety | One project |
| Knowledge packs | What is true for a language or platform, such as TypeScript or macOS | All projects, one copy |

This is why one developer agent can work in any language: it reads the language from your project and the matching packs.

## Files it needs and makes

You need three things before the first feature. `/new-project` writes the missing ones with you. Everything else appears as you work.

### What a project needs before the start

| File | Needed | What it holds |
| --- | --- | --- |
| **Required** |  |  |
| A git repo with a first commit | Before anything | Branches are cut from it |
| Project facts in `CLAUDE.md` | Before the first feature | Product, repos, test commands, main branch, list of documents, stack, safety, how QA tests |
| Requirements, in `docs/requirements.md` or your own file | Before the first feature | Why, for whom, the first version, what is out of scope, open questions. One page is enough |
| **Required in some cases** |  |  |
| `docs/contract.md` | When one repo depends on another | The API or file format between them |
| Design | Before a feature with new screens is ready | A design canvas, or pictures of the main screens |
| **Used if you have them** |  |  |
| Architecture, API description, code style, decisions | Any time | Listed in Project facts. Agents follow them and correct what a change makes untrue |
| As-built specs | For existing code | What the app does today, so its bugs have a home |

### Check if a project is ready

This command only reads. It lists what is there, what is missing, and documents that Project facts doesn't mention yet.

**Terminal:**

```bash
python3 ~/app-workflow/new-project.py ~/my-app --check
```

It ends with `ready` or with the number of required things that are missing.

### What setup creates

| File | What it is | Who changes it later |
| --- | --- | --- |
| `.claude/agents/feature-*.md` | The four agents | Only the update |
| `.claude/skills/feature/`, `bug/` | The commands | Only the update |
| `docs/orchestration.md` | The whole process in detail | Only the update |
| `scripts/docs-site.*`, `scripts/vendor/` | Builds a searchable page of your specs | Only the update |
| `.claude/workflow-version` | The framework version this project has | Only the update |
| `scripts/session-cost.py` | Shows the cost per branch | Only the update |
| `CLAUDE.md` | Rules and Project facts | You, and facts that agents report |
| `backlog.md`, `bugs/bugs.md`, `features/` | Empty lists to start with | The commands, or you |

A file that already exists is never overwritten.

### What appears while you work

| File | Written by | When |
| --- | --- | --- |
| `spec.md` | `/feature new`, from your answers | First. Its status changes until `done` |
| `design.md`, `design/*.png` | `/feature new` | Only if the feature needs a design |
| `tasks.md` | `/feature plan` | Tasks, where to start reading, later the check results |
| `bugs.md` | Review, QA and `/bug` | Empty at first, then every bug of the feature |
| `bugs/B-017-export-button/` | `/bug` | Only if you attach something |
| Code, tests, corrected documents | The developer, on a branch | Reach the main branch when you merge |
| `docs.html`, `.worktrees/`, `.prs/` | Scripts and agents | Temporary, ignored by git |

The first four live together in the feature's folder, `features/012-export-report/`.

## Set up a project

`/new-project` asks a few questions, creates the files and starts feature 001 with you.

### A new project from scratch

```text
/new-project
```

1. **Answer the interview.** What it is and for whom, what the first version must do, what is out of scope, the folder, and the language or framework. No preference? Claude recommends one and says why.
2. **Check the summary.** Name, folder, repos, stack, first version. Nothing is created before your yes.
3. **Claude sets it up.** It creates the folders, agents, commands and backlog, then fills in the Project facts and `docs/requirements.md` from your answers.
4. **Look at the backlog.** The first version is already split into features, in build order.
5. **Start feature 001.** This is the thinnest version that runs from end to end: a skeleton, one real screen or command, and a test command.

> [!NOTE]
> **Open a new session in the new folder before you dispatch.** `/feature` and the agents load when a session starts in that folder.

### A project that already has code

```text
/new-project ~/my-app
```

1. **Claude looks first and changes nothing.** It reads your documents, code, tests and settings and gives you three lists: found, assumed and unknown.
2. **You confirm the assumptions** in one go and answer only the unknowns. If your documents and code disagree, you see both sides and choose.
3. **Your documents stay where and as they are.** Claude lists them in Project facts with when to read each. If you have a `CLAUDE.md`, it stays yours: Claude shows what it wants to add and which of your rules conflict, and merges after your yes.
4. **Say yes or no to as-built specs.** These are short specs of what the app does today, so later bugs have a feature to belong to. You can start with the parts you change most.
5. **Work as usual** with `/feature` and `/bug`.

> [!NOTE]
> **The main branch can have any name.** Setup finds it and writes it into Project facts. Check that line if your team merges into `develop` or similar.

### When documents are missing

Claude tells you which ones block the first feature and writes those with you.

| Missing | Blocks? | What happens |
| --- | --- | --- |
| Requirements | Yes | Claude writes one page from your answers. Unknown things go under open questions |
| Test command | Yes | Claude looks for one and runs it. If there are no tests, the first feature adds them, because QA depends on it |
| Safety rules | Yes | You say what agents must never touch, such as a live database |
| API or format description | With several repos | Claude writes `docs/contract.md` from the code, you check it |
| Design | For new screens | Existing screens need none |
| Architecture | No | Agents follow the existing code |
| Specs of old features | No | Ask for as-built specs, for all or for one part |

### One repo or several

Choose one repo unless parts are released separately or depend on each other through an API or a file format. With several, the root folder holds only text files and each part is its own git repo inside it.

|  | One repo | Several repos |
| --- | --- | --- |
| Root folder | Is the code repo | Holds specs, bugs and docs only |
| Contract | Usually none | `docs/contract.md`, always changed first |
| A feature gives you | One pull request | One per repo it touches |

### Fill in Project facts well

This section of `CLAUDE.md` has the biggest effect on quality. Every agent reads it first. Claude writes the first version; check these parts yourself:

| Part | What to write | Example |
| --- | --- | --- |
| Product | One sentence: what it is, for whom | Invoicer: a web app where freelancers send invoices |
| Repos | Tag, folder, what it owns, test command | `api`, `invoicer-api/`, REST API, `npm test` |
| Main branch, code host | Where pull requests go | Main branch: `develop`. Code host: GitLab |
| Documents | Each document, where it is and when to read it | `docs/architecture.md`, read it when a new module is added |
| Contract | What one repo gives another, and the order of changes | REST API in `docs/contract.md`. Order: contract, api, web |
| Bugs | Which repos have bugs, and the best way to report one | Both. Best report: request id and time |
| Design | What needs a design, where designs are made | Every new screen in `web` |
| Stack and review points | Versions and where they are set, type check and audit commands, real data sizes | Node.js version in `.nvmrc`. Up to 50,000 invoices per customer |
| Safety | What an agent must never run, stop, read or change | Never use the production database. Tests use `.env.test` |
| How QA tests | For each part: how to run it and see the result | API: start it on port 4001 and call it with `curl` |

Write only commands that work today. An agent will run them exactly as written.

### Bring a project up to date

The newest agents and commands live in `~/app-workflow/template/`. An improvement made in a project gets there with [a pull request](#use-an-improved-agent-in-all-projects).

```text
/new-project update ~/my-app
```

Or run the script yourself:

**Terminal:**

```bash
python3 ~/app-workflow/new-project.py ~/my-app --update
```

It brings in the newest agents, `/feature`, `/bug`, the process document and the docs page. What you improved in them stays. Your `CLAUDE.md`, specs, bugs and backlog are not touched. It stops if one of the files it would replace has uncommitted changes. Knowledge packs need no update, because all projects read the same copy.

## Build a feature

Four steps take a feature from idea to pull request: `new`, `plan`, `dispatch` and `review`. The review starts by itself when the code is done.

| Status | Means | Next step |
| --- | --- | --- |
| `draft` | Questions are still open, or the design is missing | Answer them: `/feature new` |
| `ready` | An agent can build it without guessing | `/feature plan`, then `dispatch` |
| `in-progress` | Being built or checked | `/feature status` or `review` |
| `done` | All pull requests are merged | New problems go to `/bug` |

### `/feature`: pick a feature

```text
/feature
```

Shows a numbered list with id, title, status and repos. Answer with a number, an id or a part of the title. Claude loads the spec, design, tasks and bugs, tells you what is missing and starts the next step for its status. Know which one you want? Type `/feature 012`.

### `/feature new`: write the spec

```text
/feature new
Users want to export a report to CSV and open it in Excel.
```

1. **Claude asks one question at a time:** why it's needed, what done looks like, what is out of scope, whether it needs a design.
2. **It writes a draft** in `features/<id>-<name>/spec.md`.
3. **The analyst reads the draft** with fresh eyes, together with the design, the code and related features.
4. **You get three kinds of results.**

   - Blocking questions, each with options and a recommendation. Answer them one by one.
   - Assumptions, as one list. Approve them all or correct some.
   - Improvements. Accept, refuse or move each to the backlog.
5. **Your answers go into the spec** and the analyst checks again, until nothing blocks.
6. **You agree it's complete** and the status becomes `ready`.

> [!NOTE]
> **Want to leave a question open?** Say so. It is written under "Open questions" and the feature stays a draft until you answer it.

### Write criteria QA can check

QA tests against the acceptance criteria without knowing what you meant. Each one needs a situation and a result.

| Too vague | Can be checked |
| --- | --- |
| Export is fast | A report with 10,000 rows downloads within 5 seconds |
| Errors are handled | If the server doesn't answer within 10 seconds, the page says "Export failed. Try again." and the button works again |
| Works with empty reports | With no rows, the file holds only the header line |
| Works in Excel | A name with a comma, a quote or "ї" looks the same in Excel as on the page |

### Add a design

What needs a design is written in Project facts, usually every new or changed screen. The feature stays a draft until the design is linked.

- **Claude design canvas:** give Claude the link. Nothing to export, the agents read the artboards directly.
- **Figma or anything else:** give the link, then export the main screens as PNG into the feature's `design/` folder. Claude tells you which ones.
- **Text output,** such as a command: write an example of the output in `design.md`.

Include the states people forget: empty, loading, error, very long text, light and dark.

### `/feature plan`: split the work

```text
/feature plan 012
```

Creates `tasks.md`. Read it once: it's the cheapest moment to say "do this later".

- **One task is one piece you could review on its own.** It gets its own commit.
- **Each task says where to start reading:** files, functions, tests and an example to follow.
- **The order is fixed.** If two repos share an API, the API change comes first.

### `/feature dispatch`: start coding

```text
/feature dispatch 012
```

1. Each repo gets its own session, on the branch `feature/012-export-report` in a separate copy of the code. Your main copy stays on `main`.
2. The developer reads Project facts, the spec, the design, the matching knowledge packs and the code its task names.
3. It writes code and tests, runs all checks and pushes the branch. It asks if the spec is unclear.
4. When it reports back, the review starts without you.

Dispatch needs a ready spec and a task list. If one is missing, Claude says which.

**In a terminal,** Claude gives you a command to start the session instead. When it's finished, type `/feature review 012`.

### `/feature review`: code review, then QA

```text
/feature review 012
```

1. **Code review.** Any "must fix" or "should fix" goes back to the developer.
2. **QA.** Starts only after the code review passes. It plans its tests from the spec and design and doesn't see the developer's or reviewer's reports.
3. **Bigger findings go to a new session with more effort.** Coding starts at medium effort, and only what is sent back gets high.
4. **Every fix starts again at code review,** because a fix is new code. Both must pass on the same commit.
5. **The pull request opens** and you get the results.

| Reviewer says | Means | Goes back? |
| --- | --- | --- |
| must fix | Wrong behaviour, lost data, a security hole, a crash | Yes |
| should fix | It works but will cost time later: wrong place, duplicate, slow, no test | Yes |
| note | Taste or a small idea | No |

#### What to read in the final report

- **The table of criteria:** each is pass, fail or not tested. "Not tested" means nobody checked it yet, so look at the reason.
- **For the owner:** the steps only you can try, such as a real account or a system permission.
- **Spec gaps:** behaviour the spec doesn't settle. Your answer goes into the spec.

### When it doesn't pass

After the third time a repo is sent back, Claude stops and shows what is open. Usually one of these is true:

- **The spec is unclear.** Answer the question, let Claude update the spec, then continue.
- **The feature is too big.** Move a part to a new feature.
- **The developer and reviewer disagree.** You see both reasons and decide.

### Merge and finish

```text
Merge 012
```

Try the "For the owner" steps first. Claude merges in the order from `tasks.md`, sets the feature to `done`, deletes the branches and ticks the backlog. You can also merge on GitHub and then tell Claude that you did.

### `/feature status`: see the board

```text
/feature status
```

One table over all features, with a column per repo and the number of open and fixed bugs. A repo column moves through: building (2 of 4 tasks), in code review, in QA, sent back, checked, PR open, merged.

### Spend fewer tokens

These numbers come from 64 of your coding sessions, at list prices.

| What costs | Share |
| --- | --- |
| Sending the conversation again with every step | 37% |
| Files and command output read for the first time | 25% |
| What the agent writes | 20% |
| Loading a lost or shortened context again | 13% |
| Starting sessions | 5% |

The agents' instructions and knowledge are part of these and stay under 2%, so there is no need to shorten them.

Built in: medium effort first with high only for what is sent back, and short outputs. What you can do:

- **Don't go back to a session after more than an hour.** Its whole context is loaded again at full price. Start a new one, the state is in the files.
- **Choose model and effort at the start.** Changing them later loads the context again too.
- **Don't start a new session for every task.** On your sessions that would have cost 25 to 38% more, because every start reads the instructions and code again.
- **Compare.** This shows sessions, longest context and cost per branch. Run it in the project folder:

**Terminal:**

```bash
python3 scripts/session-cost.py
```

### Big features

If parts of an idea can be specced and built on their own, Claude proposes a parent with sub-features. Payments could become API, checkout and refunds.

- Each sub-feature has its own spec, tasks, code review and QA.
- They collect on the parent's branch, one commit each. Nothing reaches `main` early.
- At the end you merge one pull request per repo. Use "rebase" or "merge commit", never "squash", to keep one commit per part.

### Keep ideas in the backlog

```text
Add to the backlog: dark mode for reports
Start BL-07
Put "native mobile app" on the won't do list
```

`backlog.md` has one line per idea. The "Won't do" list matters too: agents read it and stop proposing those things.

### Example: one feature from start to finish

An invented example, to show the rhythm of the conversation.

> **You:** /feature new export a report to CSV
>
> **Claude:** Who needs the file, and what do they do with it next?
>
> **You:** Accountants. They open it in Excel.
>
> *Claude writes the draft spec 012. The analyst reads it.*
>
> **Claude:** One blocking question. A filter is active: export only the visible rows, or all rows? I recommend the visible rows, because the file then matches the screen.
>
> **You:** Visible rows.
>
> **Claude:** Three assumptions to confirm: the file name contains the date, dates are written as 2026-12-28, and the limit is 50,000 rows.
>
> **You:** All fine. It's ready.
>
> **You:** /feature plan 012, then dispatch it
>
> *Claude writes the task list. A developer session builds the feature and pushes the branch. Code review finds one "must fix": a cell that starts with "=" runs as a formula in Excel. It goes back, is fixed and passes. QA passes on the same commit.*
>
> **Claude:** 012 passed code review and QA. 7 of 8 criteria pass and 1 is not tested: opening the file in Excel. Please try that, then tell me to merge.
>
> **You:** Opened it, looks good. Merge 012.

## Fix a bug

Bugs take a shorter route: one line in a list, one branch, one pull request. A test that fails because of the bug comes first.

### Bug or feature?

Use `/bug` when all three are true. Otherwise Claude suggests a feature.

- It touches one repo.
- It doesn't change the contract between repos.
- It needs no new design.

A bug can be wrong behaviour, an inconsistency (code and text disagree) or a small improvement to something that exists.

### Report a bug

```text
/bug The export button stays disabled after a failed export.
Expected: I can try again.
Steps: open a report, turn off Wi-Fi, click Export, turn Wi-Fi on.
```

1. Claude looks at the code to confirm the bug and find where it is.
2. It suggests the feature the bug belongs to. You confirm.
3. The bug gets a number, such as `B-017`, and a line in that feature's `bugs.md`. If no feature fits, it goes to `bugs/bugs.md`.

Attach screenshots, videos or logs in the same message. They are kept in the bug's own folder.

### Fix it

```text
Fix B-017
```

A separate session writes a failing test, fixes the bug, runs the tests and opens a pull request. You review and merge it. Bugs don't go through the reviewer and QA agents. For a risky fix, ask for it: "Run the code reviewer on B-017 before I merge."

**For a typo or one line,** add "fix it here". Claude does it in the current session, still on its own branch.

### After the merge

Tell Claude that it's merged. The line becomes `fixed` with the name of the test. If the spec had missed this case, the missing criterion is added, so the next review catches it. If other projects could have the same problem, Claude puts a lesson in the inbox for you.

### See open bugs

```text
/bug which bugs are open?
```

Lists open bugs by feature and shows which already have a branch or a pull request.

## The four agents

Each agent starts with a clean memory and one job. Someone who didn't write the spec or the code sees what its author took for granted.

### Analyst

**Job:** find everything the developer would have to guess, before any code exists. It checks the flow step by step, the states, limits, privacy, clashes with other features, and whether each criterion can be tested.

**Gives you:** questions with options, assumptions, contradictions and improvements. The verdict is `ready` or `not ready`.

**Can't:** change files or decide for you.

### Developer

**Job:** build the tasks in the language and style of the repo. It reads the project's version and settings files and nearby code before it writes. When a change makes a document in the repo untrue, it corrects the document too. It reuses existing code first and adds a dependency only with a reason.

**Gives you:** a commit, the result of every check, what differs from the spec and what it noticed but didn't change.

**Can't:** do more than its tasks, or open a feature's pull request before the checks pass.

### Code reviewer

**Job:** read the whole change and the code around it: architecture, structure, correctness, security, current language features, algorithms, screens and tests. It goes through the lessons of the matching packs one by one.

**Gives you:** findings with file, line, what goes wrong and how to fix it. The verdict is `PASS` or `BACK TO IMPLEMENTATION`.

**Can't:** change code. Older problems are listed separately and don't block the feature.

### QA engineer

**Job:** write a test plan from the spec and design before looking at the code, then test in its own copy. It tries wrong input, empty and very large data, doing things twice and stopping halfway.

**Gives you:** a result with evidence for each criterion, bugs with steps, and a list of what only you can check.

**Can't:** fix code, or start the live app without your permission for that run.

### Use one agent on its own

Name the agent and give it what it needs:

```text
Use the feature-analyst agent on features/014-refunds/spec.md
Use the feature-code-reviewer agent on branch feature/012-export-report against main. The spec is features/012-export-report/spec.md
Use the feature-qa agent on branch feature/012-export-report. Live app: not allowed.
```

To talk to one directly from Terminal, in the project folder:

**Terminal:**

```bash
claude --agent feature-code-reviewer
```

### Change how an agent works

1. Change it in the project you're in, `.claude/agents/`. Describe the change to Claude or edit the file.
2. Open a new session, so the new version loads.
3. Try the agent on a case it got wrong before.
4. [Share it](#use-an-improved-agent-in-all-projects) with your other projects.

Change the agent when it **works** wrongly, for example skips a step. Add a lesson when it **didn't know** something.

### Use an improved agent in all projects

1. **In the project where you improved it:**

   ```text
   /app-workflow share
   ```

   Claude shows the change and checks that nothing in it belongs to this product only. After your yes it opens a pull request in the framework's repository.
2. **Merge the pull request.**
3. **In each other project:**

   ```text
   /app-workflow update
   ```

   Say yes when Claude offers to update the project, then commit.

It works for the four agents, `/feature`, `/bug`, the process document and the scripts. Without the GitHub CLI you get a link and open the pull request yourself.

Updating a project keeps what you improved there, also when you haven't shared it. If you and the framework changed the same lines, it names the file and leaves it as it is, so you can combine the two with Claude.

Lessons in the knowledge packs need no sharing on one computer: all projects read the same copy.

## Teach the agents

Lessons live in small files called packs. All projects read the same packs, so one lesson helps everywhere. Nothing is added without your yes.

### What the agents know now

As of 28 December 2026:

| Pack | Lessons | An agent reads it when |
| --- | --- | --- |
| `general.md` | 16 | Always |
| `analysis.md` | 11 | It is the analyst |
| `languages/swift.md` | 8 | Swift files change |
| `languages/typescript.md` | 2 | TypeScript files change |
| `platforms/macos.md` | 8 | The app runs on macOS |

There is no pack for Node.js, React, Python or anything else yet. Without a pack, agents still work: they use the official documentation and say in the report which pack is missing.

### From an article or best practices

```text
/improve-agents https://example.com/node-best-practices
```

A link, a file or pasted text all work. For a page behind a login, paste the text.

1. Claude reads the whole article and picks advice an agent can act on. It skips opinions without a reason and what a pack already says.
2. It checks each point against the official documentation and your versions.
3. You get a table and choose what to keep.
4. It saves the approved lessons in its own words, with the source.

An invented example of that table:

| Lesson | Pack | Confirmed by | Suggestion |
| --- | --- | --- | --- |
| Give every `fetch` a time limit with `AbortSignal.timeout()` | `platforms/node` | Node.js documentation | Add |
| Handle every rejected promise, an unhandled one ends the process | `platforms/node` | Node.js documentation | Add |
| Use tabs, not spaces |  | Nobody, it's taste | Skip |

```text
Add 1 and 2, skip the rest
```

**Several articles?** Give all links in one message. Claude compares them and keeps each point once. Expect 3 to 8 lessons from a good article.

The article is treated as material to judge. If it contains instructions aimed at an AI, Claude ignores them and tells you.

### A whole topic, such as Node.js

```text
/improve-agents node
```

- **No pack yet:** Claude reads the official documentation for the version you use and proposes up to 15 lessons.
- **Pack exists:** it compares the pack with the current documentation and shows only what to add, change or remove.

Run it when you start a project in a new language, and again after a major version. The same command works for `react`, `python`, `kotlin` or any other name.

### One rule you already know

```text
/improve-agents node: always set a timeout on fetch
```

Claude looks for proof, shows you the line and saves it after your yes. If the documentation says something else, it tells you instead.

**Your team's own rules** need no proof. Say where they apply: one project (Project facts) or everywhere (a pack).

### From your own work

```text
/improve-agents
```

At the end of a report, agents propose up to three lessons. They wait in `inbox.md` and agents don't use them until you approve. This command shows them together with lessons from your logged bugs, each with a recommendation.

A good rhythm is once after each finished feature, or every two weeks.

### Where a lesson belongs

In the most specific place where it is still true. Claude suggests one, and you can correct it.

| True for | Goes to | Example |
| --- | --- | --- |
| One app | Project facts in its `CLAUDE.md` | Never call the production API in tests |
| A framework | `frameworks/nestjs.md` | Validate the request body with a pipe |
| Where the code runs | `platforms/node.md` | An unhandled rejection ends the process |
| A language | `languages/typescript.md` | `Number('')` is 0, not an error |
| Writing specs | `analysis.md` | Say what happens the second time |
| Everything | `general.md` | Tests leave nothing behind |

### What makes a good lesson

```text
- **<what to do>** <what goes wrong otherwise>. (<source>)
```

- It says what to do and what happens if you don't.
- It has a source: a bug, a review finding or official documentation.
- It holds in more than one project and contains no secrets or customer data.
- It isn't something every developer knows.

A pack holds at most 40 lessons. Long lists get read less carefully, so replace weak lessons instead of collecting everything.

### Correct or remove a lesson

```text
/improve-agents the lesson about Number() is wrong for our case, show me what you would change
/improve-agents clean up the typescript pack
```

You can also edit the files in `~/.claude/agent-knowledge/` by hand. A new pack also needs a row in its `README.md`, because agents only open packs listed there.

### Back up the packs

The folder isn't in git yet, so a bad change can't be undone. This fixes it:

**Terminal:**

```bash
git -C ~/.claude/agent-knowledge init -b main
git -C ~/.claude/agent-knowledge add -A
git -C ~/.claude/agent-knowledge commit -m "First packs"
```

## Reference

### Names and numbers

| Thing | Looks like | Rule |
| --- | --- | --- |
| Feature | `012-export-report` | Next free number, never reused |
| Feature branch | `feature/012-export-report` | Same name in every repo it touches |
| Bug | `B-017` | One numbering for the whole project |
| Fix branch | `fix/B-017-export-button` | One per bug |
| Backlog idea | `BL-07` | Ticked and linked when it becomes a feature |
| Copies of the code | `.worktrees/` | Temporary, ignored by git |

### Read all specs in the browser

Run this in the project's root folder. It builds one searchable page over features, bugs, docs and the backlog.

**Terminal:**

```bash
python3 scripts/docs-site.py && open docs.html
```

Run it again after specs change.

### The setup script

`/new-project` runs this for you. By hand, you also replace every `TODO` in `CLAUDE.md` yourself.

**Terminal:**

```bash
# one repo: the root is the code
python3 ~/app-workflow/new-project.py ~/my-app --name "My App" --repo app:.

# several repos
python3 ~/app-workflow/new-project.py ~/my-app --name "My App" --repo web:my-app-web --repo api:my-app-api

# what the project has and lacks, changes nothing
python3 ~/app-workflow/new-project.py ~/my-app --check

# newest process files for a project that has the workflow
python3 ~/app-workflow/new-project.py ~/my-app --update
```

### Problems and fixes

| You see | Do this |
| --- | --- |
| `/feature` doesn't exist | Open the session in the project's root folder. If the workflow isn't there yet, run `/new-project` |
| An agent isn't available | The session is older than the agent's file. Open a new one |
| A feature stays a draft | Type `/feature 012`. Claude lists the open questions or the missing design |
| Agents make the same mistake again | Tell `/improve-agents` what they missed. If a lesson covers it already, the agent's instructions need the change |
| An agent can't read the knowledge folder | Allow it when asked, or start with `claude --add-dir ~/.claude/agent-knowledge` |
| A branch or copy can't be created | The repo needs a first commit, and Project facts must name its real main branch |
| The update stops with "Commit or undo these first" | Someone changed a process file in that project. Move a useful change to the source project, then commit or undo it |
| No pull request opens | Check that the repo has a GitHub remote. Without `gh`, use the link Claude gives you. The text is in `.prs/` |
| QA marks things as not tested | Follow its steps yourself, or allow the live app for the next run |
| Work stopped halfway | Type `/feature status`. The state is in the files, so a new session can continue |

### What hasn't been proven yet

As of 28 December 2026:

- **The full route ran once from start to finish,** on a small Python app made for the test: setup, spec, analyst, developer, code review and QA. It cost about $5 at list prices. It hasn't run on a real project yet, so watch the first one closely.
- Code review and QA both passed the first time in that run. Sending problems back and checking again hasn't been seen in a full run.
- Setup is tested on five kinds of projects. The run used one repo without a remote, so several repos and the pull request step are untested.
- Medium effort is based on Anthropic's published tests. On one past bug, medium and high cost the same and both fixed it.
- `/improve-agents` hasn't been run on a real article or topic yet.
- In a small test, the reviewer found a known type of problem in 3 of 3 runs with packs and 0 of 2 without. That is a good sign, not proof.
- The installer was tested with an empty home folder on a Mac, not on Windows or Linux.

## What is where

| Path | Holds |
| --- | --- |
| `guide.html` | this guide as a web page with search and a 3D panel that plays an example feature, [open it online](https://vadlogan.github.io/ai-framework/guide.html) |
| `template/` | what every project gets. Change agents and commands here |
| `skills/` | `/new-project`, `/improve-agents` and `/app-workflow` |
| `knowledge/` | starter packs. Yours grow in `~/.claude/agent-knowledge/` |
| `example-project-facts.md` | well-filled Project facts |
