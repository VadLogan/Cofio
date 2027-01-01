# The docs page, redesigned: design and plan

Status: agreed with the owner on 2027-01-01, on a design canvas. Size: a project.

## Intent

The owner opens `docs.html` to see where the product stands. The old page listed documents and statuses; it didn't say what to do next, mixed plain and technical text, and had no picture of how the parts of the system talk to each other.

**Goals:** what waits for the owner comes first; every feature has the same four sections (Overview, Technical, Checks, Bugs); documents are grouped; a map shows every app, service, database and outside service of any system; light and dark follow the Mac.

**Not goals:** a server, an editable page, a library. `docs.html` stays one file that works offline.

**It has failed if** an old project loses something it could read before, an item is missing, or the page claims a check nobody recorded.

## Approaches

1. **Keep the script and page, redraw the page, record a little more in the files (chosen).** Old files still work: what isn't recorded is left out.
2. **A static site generator.** Dropped: a dependency, a build step and many files for one page.
3. **Draw the map with a diagram or 3D library.** Dropped: a large download that can't show a part's kind better than a few drawn shapes.

## What is recorded, and where

| Data | Where | Without it |
| --- | --- | --- |
| Result of each criterion | `- criteria: 1-6 passed · 7, 8 owner` under `## Checks` in `tasks.md` | The criteria are listed without results |
| What only the owner can try | `## For the owner` in `tasks.md` | The section is left out |
| Cause of a bug | `Cause: …` at the end of the `Bug` cell, after what the user sees | The first sentence is the title, the rest stays together |
| Group of a document | `Group` column of "Documents" in Project facts | Worked out from the file name |
| Parts, connections and flows | `docs/connections.md` | The map page says how to get one |

## Calls made by the builder

- The state of a feature (your turn, being built, planned, done, replaced) is worked out in `docs-site.py`, where it is tested. The page only shows it.
- Nobody writes positions for the map. The page looks for a layout with short, uncrossed lines and always gets the same one from the same file.
- The side menu searches everything, so the search window is gone. So is "Key points only": the sections do its job.
- Ideas wasn't on the canvas. It follows the style of Features.

## Plan

1. `docs-site.py`: states, checks, criteria, document groups, `connections.md`. Test: `tests/test_docs_page.py`.
2. `docs-site.html`: menu, search, Overview, Features, Feature, Bugs, Ideas, Documentation.
3. `docs-map.js`: shapes, layout, map. Test: the layout, with Node if it is installed.
4. Process files: what `/feature`, `/bug`, `/new-project` and the process guide write down.
5. Check with an old project, a new one and an empty one, in both themes and on a phone. Then README, guide and version.
