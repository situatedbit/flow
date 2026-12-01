# Issue tracker: Local Markdown

Issues and specs for this repo live as markdown files in `.scratch/`.

## Conventions

- One feature per directory: `.scratch/<feature-slug>/`
- The spec is `.scratch/<feature-slug>/spec.md`
- Implementation issues are one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`, never a single combined tickets file
- Triage state is recorded as a `Status:` line near the top of each issue file (see `triage-labels.md` for the role strings)
- Comments and conversation history append to the bottom of the file under a `## Comments` heading

## Implementation ticket lifecycle

Implementation tickets move through two states, recorded in their `Status:` line:

- `ready-for-agent` — open and not yet built. Applied when the ticket is published.
- `done` — built and reviewed. Every acceptance criterion is checked, and a `## Comments` entry names the commit or range that landed the work.

`done` is a completion state, not a triage role; the five role strings in `triage-labels.md` describe a separate axis and may accompany an open implementation ticket.

Record completion on the branch that contains the implementation, in the same commit that builds the ticket: tick the criteria, set `Status: done`, and append the `## Comments` pointer. Do not record completion on `main` for work that lives on a feature branch. When the branch merges, the code and the completed ticket land on `main` together, so `main` never shows a ticket as done before its code is there and never carries code whose ticket is still open.

When the last ticket of a spec reaches `done`, set the spec's own `Status:` line to `done` in that same commit.

If work lands directly on `main` with no feature branch, close the ticket in that same commit.

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<feature-slug>/` (creating the directory if needed).

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a file with one **child** file per ticket.

- **Map**: `.scratch/<effort>/map.md` (the Notes / Decisions-so-far / Fog body).
- **Child ticket**: `.scratch/<effort>/issues/NN-<slug>.md`, numbered from `01`, with the question in the body. A `Type:` line records the ticket type (`research`/`prototype`/`grilling`/`task`); a `Status:` line records `claimed`/`resolved`.
- **Blocking**: a `Blocked by: NN, NN` line near the top. A ticket is unblocked when every file it lists is `resolved`.
- **Frontier**: scan `.scratch/<effort>/issues/` for files that are open, unblocked, and unclaimed; first by number wins.
- **Claim**: set `Status: claimed` and save before any work.
- **Resolve**: append the answer under an `## Answer` heading, set `Status: resolved`, then append a context pointer (gist + link) to the map's Decisions-so-far in `map.md`.
