# Status overview in `/feature status`: design

Status: agreed with the owner on 2026-12-30, in conversation. Size: a small change.

## Intent

The owner wants to see every planned feature in one place, with what is done and what is in progress. `/feature status` left out backlog ideas that have no spec yet and gave no totals.

**Not goals:** a new command, a new page, changing how status is recorded.

**It has failed if** an item is missing or listed twice, or the numbers don't match the specs and the backlog.

## Approaches

1. **`scripts/docs-site.py --status` prints the list, `/feature status` runs it and adds branches and PRs (chosen by the owner).** The script already reads the specs and the backlog, so the list is exact, instant and also works in Terminal without Claude.
2. **Only change the instructions.** Dropped: Claude would read every file each time, which costs tokens and can miscount.
3. **A separate `/features` command.** Dropped: two commands for one question.

## What it shows

Totals, then In progress, Merged but not closed, Ready to build, Planned, Done and Replaced. Planned is draft specs, then backlog ideas in backlog order.

## Calls made by the builder

- "Won't do" items are left out. An idea that became a feature is listed once, as the feature.
- A status the script doesn't know gets its own group, so nothing disappears.
- Every spec counts as a feature, parents included, as on the docs page. Replaced ones are listed but not counted.
- Whether a feature is merged but not closed is worked out in `docs-site.py` for both the list and the page, no longer in the page.
- Open bugs are one line at the end. The table with branches, checks and PRs covers only work in progress.
