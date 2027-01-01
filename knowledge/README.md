# Agent knowledge

What the agents of all projects have learned. One agent per role, small packs per topic: the agent brings the way of working, the packs bring what is specific.

## Index: which packs to read

Read this first, then only the packs whose signal you see in the project. Several can apply: a web API in TypeScript on Node.js reads `general`, `languages/typescript` and `platforms/node`.

| Pack | Read it when | Checked for |
| --- | --- | --- |
| `general.md` | always | |
| `analysis.md` | you are the analyst | |
| `discovery.md` | you read the whole product for `/discover` | store rules, January 2027 |
| `languages/swift.md` | `.swift` files change | Swift 6 |
| `languages/typescript.md` | `.ts` or `.tsx` files change | |
| `platforms/macos.md` | the product is a macOS app (`platform: macOS`, `.macOS(` in `Package.swift`) | macOS 15–27 |

`inbox.md` holds proposed lessons waiting for the owner. Don't read it as advice.

## Where a lesson goes

Put it in the most specific place where it is still true:

1. One product only → that project's `CLAUDE.md`, "Project facts". Not here.
2. `frameworks/<name>.md`: a library or framework (React, NestJS, SwiftUI).
3. `platforms/<name>.md`: where the code runs (Node.js, browser, macOS, iOS, Docker).
4. `languages/<name>.md`: the language itself, wherever it runs.
5. `analysis.md`: what specs miss. `discovery.md`: what a project's starting documents miss. `general.md`: true everywhere.

Example: "`Number('')` is 0" is TypeScript, "an unhandled rejection ends the process" is Node.js, "validate the request body with a pipe" is NestJS.

Create a folder or pack when it has its first lesson, and add its row to the index in the same change: a pack without a row is never read.

## What a pack looks like

```markdown
# <Name>
Checked for: <versions>, <date>

## Build and review
- **<what to do>** <what goes wrong otherwise>. (<source>)
## Test
- **<what to try>** <why>. (<source>)
## Commands
- <format, lint, type check, test, audit>
```

- The source is a bug, a review or QA finding, something missing when a project started (`setup`), or a link to official documentation. No source, no lesson.
- It holds in another project too. No secrets, no customer data.
- Name the version when it matters: `(Node.js 22+)`.
- At most 40 lessons per pack. When it's full, merge, remove the weakest, or split off a framework.
- "Project facts" and the project's own code win over a lesson.
- Agents only propose lessons. They are added with `/improve-agents`, after the owner agrees.
