---
description: Draft a spec with its chunk plan, plus its draft page, for one ticket from a GitHub issue number or pasted ticket text.
argument-hint: "<issue number or ticket text>"
disable-model-invocation: true
---

# /spec: draft a spec for one ticket

Ticket: $ARGUMENTS

## 1. Get the ticket

- If the argument is a number, run `gh issue view <number> --json number,title,body,labels,milestone`.
- If it is text, treat it as the ticket.
- If `gh` fails or nothing was given, ask the developer to paste the ticket, then stop.
- Read the current branch with `git status` (`git branch` is blocked). It must follow `type/NNN-slug` and match the issue number, if there is one. If not, ask the developer to create that branch from `develop` first, then stop.

## 2. Read the context

- `docs/prd.md`, and `docs/architecture.md` once it exists (the sections this ticket touches).
- The "Invariants", "Code style" and "Testing rules" sections of `CLAUDE.md`.
- Existing specs in `specs/` (`specs/NNN-slug.md`) that this ticket depends on.

## 3. Write the spec

- Copy `specs/_template.md` to `specs/NNN-slug.md`, with NNN and slug taken from the branch (`feat/004-review-endpoint` → `specs/004-review-endpoint.md`).
- If the file already exists, show what you would change and ask before overwriting.
- Set Status to `Draft`.
- Every acceptance criterion in the issue becomes at least one Given/When/Then criterion (AC1, AC2, ...).
- Add the edge cases a reviewer would ask about (validation, errors, limits, empty results) and mark them "(added)" so the developer sees what is new.
- Do not invent scope. Anything not in the issue, the PRD or the architecture goes under "Open questions".
- Fill the test plan: one test name per criterion, named after the behaviour.
- Fill `## Chunks` from the acceptance criteria:
  - First read the existing files in `api/` and `api/tests/` that the ticket touches, so each chunk's Files and Interface name real paths and fit the code that is there.
  - Use the template's chunk format and keep its rules line: ordered chunks, each independently testable and leaving the whole suite green, every AC covered by at least one chunk, 2 to 6 chunks, each at most about half a day.
  - Commit line: `type(scope): imperative summary (#N - chunk K/N)`, with the type from the branch and the folder as scope (`api`, `evals`).
  - Tests: each chunk lists its happy path and edge tests. The names are the same as in the test plan, and every test in the test plan belongs to exactly one chunk.
  - Interface: exact signatures, Pydantic models and endpoint contracts, so `/chunk-tests` can write tests against them.

## 4. Draft the page

Copy `.claude/skills/spec-page/template.html` to `docs/spec-pages/NNN-slug.html` (create `docs/spec-pages/` if missing) and fill it. The page explains the spec to a reader who doesn't know the codebase. The spec stays the source of truth: the page adds no fact the spec doesn't hold.

- **Header:** `status-draft` pill reading `Draft · <date>`. The title says what the ticket does, verb first. The lead (3 or 4 sentences): what exists today, naming the file or ticket, what this ticket adds, and what it lets the app do. Pull request: "not opened yet".
- **Section 1, the big picture:**
  - Explain the goal with an everyday analogy, drawn as 2 to 4 stations: simple inline SVG shapes, `lock` for checks and limits, `data` for data and results.
  - Add a table of the files, endpoints, models or env variables the ticket touches.
  - "Why it matters" names the tickets this one unblocks.
  - The scope boxes come from Scope In and Out.
- **Section 2, words to know:** 4 to 6 terms. Each names the real file, column or command, then gives a "Like …" comparison.
- **Section 3, chunk roadmap:** one `chunk-card` per chunk, `Chunk 1/N` to `Chunk N/N`, each with `<span class="res todo">Not built yet</span>`. Each card shows the commit message, the files, the interface in plain words, the criteria it covers, and its tests: `test-happy` for happy paths and `test-edge` for edge cases.
- **Section 4, how we checked:**
  - The tally reads `0 of N`, with the bar at `0%`.
  - One row per criterion: the criterion in plain words, and "Planned: " plus its test from the test plan, with `<span class="res todo">Not checked yet</span>`.
- **Section 5, review checklist:** one unchecked `<input type="checkbox">` per acceptance criterion: the criterion in plain words and its test name.
- **Section 6:** delete the surprise callout. The card is titled "Open questions" and lists them, or says "None".
- **Section 7:** "For later tickets" comes from "Notes for other tickets", if any. The other card says what happens after this ticket, such as its PR or the next milestone.

Rules:
- Name the real thing first, in `<code>`, then explain it plainly.
- Fill every `{{…}}` slot, repeat the blocks marked "repeat", and delete every template comment. `grep -nE '\{\{|<!--' docs/spec-pages/NNN-slug.html` prints nothing.
- Don't change the design tokens, the CSS or the script. The page stays one file, with no external scripts or images; the only external resource is the Geist font link the template already has.
- No secret, key or real connection string, even in an example.

## 5. Size check

If the spec needs more than 6 chunks or has more than about 8 criteria, propose how to split it into smaller tickets.

## 6. Stop

Show a short summary: the spec and page paths, the criteria count, each chunk with its commit line and criteria, what you added, and the open questions. Ask the developer to approve or change the spec and the page. Once approved, set Status to `Approved (<date>)` and suggest the commit for the spec and page: `docs(specs): add spec NNN`, then `Refs #N`. The next step is `/chunk-tests NNN 1`.

Do not write code. Do not run any git command that changes the repo; the developer does all git work.
