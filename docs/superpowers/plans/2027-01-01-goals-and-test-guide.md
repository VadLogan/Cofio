# Goals, connected features and a test guide: plan

**Goal:** every feature and bug says what it is for, and the owner gets a guide to test it.

**Spec:** `docs/superpowers/specs/2027-01-01-goals-and-test-guide-design.md`

**How:** process text in `template/`, a few lines in the docs page, no new script. Carried out in one session, one commit.

## Rules for every task

- No other project is named. Examples use the invented report export (012).
- Plain English for the owner. Old files (no goal, `## For the owner`) still work.
- The format of each section is written once, in `docs/orchestration.md`; the skills show the template and point there.

## Tasks

- [x] **1. Docs page, test first.** `tests/test_docs_page.py`, then `template/scripts/docs-site.py` and `docs-site.html`.
  - `owner` of a feature = the steps of `## How to test` with `Only you:`; without that section, the items of `## For the owner`.
  - A guide without such a step gives `owner == []`, and the note stays "Built and checked".
  - `#…/spec.md` shows Goal and Connects to under Overview; `?tab=checks` shows the guide, also while nothing is marked.
  - A bug's `Goal:` is shown as "What should happen" and is in neither the title nor "What happens", with and without `Cause:`.
- [x] **2. Specs.** `template/docs/orchestration.md` (format), `template/.claude/skills/feature/SKILL.md` (`list`, `new`, `review` step 5), `template/.claude/skills/discover/SKILL.md` (section 4 and 6), `template/.claude/agents/feature-analyst.md` (look for, verdict), `template/CLAUDE.md` (rule).
- [x] **3. Bugs.** `template/.claude/skills/bug/SKILL.md` (report, brief), `template/docs/orchestration.md`.
- [x] **4. Test guide.** `template/docs/orchestration.md` ("Test guide", "When it is ready"), `feature` and `bug` skills, `template/.claude/agents/feature-qa.md` (report).
- [x] **5. README, `guide.html`, version 1.8.0.** The guide's copies of the changed files are made again from the files.
- [x] **6. Check.** All tests, a demo project with the docs page opened in a browser, `new-project.py --update` on a project with the old format, and a search for what still says "For the owner".

## Review focus

- A project whose features still have `## For the owner`.
- A step text with "only you" in the middle of a sentence, which is not a mark.
- A bug with `Goal:` but no `Cause:`, and the other way round.
- `Connects to` with a feature number that doesn't exist.
- A parent: it has no `tasks.md`, so its guide needs another place.
