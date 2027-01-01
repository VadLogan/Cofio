# Goals, connected features and a test guide: design

Status: approved by the owner on 2027-01-01. Size: a small change. Built on the stage (1.7.0).

## Intent

The owner wants to understand every feature and bug from the first talk to the test: what it is for, how it fits the rest of the app, what a later feature can use from it, and how to try it when it is built.

Today a spec has Why, What and criteria, but no goal and nothing about what others can reuse. A bug row says what goes wrong, and what should happen only reaches the developer's brief. For the test the owner gets one "Try" line and a list of what the agents couldn't check; steps in the system (a permission, a setting) have no place.

**Goals**

- Every feature has one goal and says what it uses, which other goals it helps and what others can use from it. Nothing is built before that is checked.
- Every bug says what works again after the fix.
- After the build the owner can test without knowing the code: what to set up first, each step with what they should see, and how to put things back.

**Not goals:** a separate document with the app's goals, new fields for old specs nobody touches, tests the owner has to run for the agents.

**It has failed if** a spec becomes `ready` without a goal, a goal only repeats the title, an agent builds for a feature nobody planned, or the owner meets a system question the guide didn't mention.

## Approaches

1. **In the files that exist (chosen by the owner).** Goal and links in `spec.md`, the goal of a bug in its row, the guide in `tasks.md`. Nothing new to keep up to date, and the docs page reads these files already.
2. **A document with all goals, each feature pointing to it.** One overview, but a second place to correct with every feature. The requirements already hold the "Why" of the product.
3. **A `test.md` per feature.** Cleaner to open, but one more file, and bugs have no folder for it.

## What a spec gets

```markdown
## Goal
A shop owner sends a report to their accountant without copying numbers.

## Connects to
- Uses: 008 Reports, the finished table
- Helps: 015 Monthly email, the same goal: less work at the end of the month
- Others can use: the export file, the progress window
```

- **Goal:** one sentence with who and what they can do after it, not how it is built. "Why" keeps the reason.
- **Connects to:** the three lines, each with "nothing yet" if that is the answer. Features by number, ideas by their `BL` number.
- `/feature new` starts with the goals and links of the specs that exist, so a new feature uses what is there.
- The analyst checks both. Without them its verdict is `not ready`.
- "Others can use" names what this feature makes anyway. It adds no work for a feature nobody planned.
- When the feature is done, the lines are corrected to what was really built.
- `/discover` writes a `Goal:` line for each planned feature.
- A parent has the shared goal, each sub-feature its part of it.

## What a bug gets

`Goal: <what works after the fix>` in the `Bug` cell, before `Cause:`. No new column: old lists stay valid.

## The test guide

`## How to test` in `tasks.md`, in place of `## For the owner`. QA writes it for a feature, the agent that made the fix for a bug (in its report and PR).

```markdown
## How to test
### Before you start
- System Settings → Privacy & Security → Accessibility: switch My App on. Once. Without it the app can't read the selected text.
### Steps
1. Open Reports and click Export. → A progress window opens.
2. Click Cancel. → The Export button is active again.
3. Export a report from your own account. → The file opens in Excel. Only you: the agents have no account with real data.
### Put it back
- Delete the exported file.
```

The "Ready to test" block of the stage starts with the goal, and the guide stands under it instead of the "Try" line. If something is wrong, the owner says the number of the step and what they saw.

## On the docs page

Goal and links under "Overview", the guide first under "Checks", a bug's goal as "What should happen". "Steps only you can try" counts the steps marked `Only you:`. Projects with the old `## For the owner` list look as before.

## Calls made by the builder

- Steps are marked "Only you" instead of a second list, so the owner reads one guide.
- A step no agent could check is always marked, with the reason. The guide never claims more than was tried.
- Specs that exist get a goal when a new feature uses them, or when somebody opens them as a draft.
- Version 1.8.0.
