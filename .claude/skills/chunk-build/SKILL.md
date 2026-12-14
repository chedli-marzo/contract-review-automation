---
name: chunk-build
description: Write the minimal production code that makes one chunk's failing tests pass, refactor, and run the suite and ruff (green).
argument-hint: "<spec number> <chunk number>"
disable-model-invocation: true
---

# /chunk-build: green for one chunk

Arguments: $ARGUMENTS (spec number NNN, chunk number K)

## 1. Read

- `specs/NNN-*.md`, chunk K: Files, Interface, Criteria covered, Tests.
- Chunk K's failing tests in `api/tests/` and the code they touch.
- The "Invariants" and "Code style" sections of `CLAUDE.md`.
- Run `pytest`. Chunk K's tests must fail and every earlier test must pass. If chunk K's tests don't exist or already pass, ask the developer to run `/chunk-tests NNN K` first, then stop.

## 2. Build

- Write the minimal production code that makes chunk K's tests pass, in the files the chunk lists, following its Interface exactly.
- If another file must change (a new dependency included), stop and ask: name the file and why.
- Nothing for later chunks.

## 3. Refactor and check

- Refactor the chunk's code (names, duplication) while the tests stay green.
- Run `pytest` (whole suite), `ruff check api` and `ruff format --check api`. Fix what fails in the chunk's files; `ruff format <file>` is fine.

Never edit, delete or weaken any test assertion to make it pass. If a test looks wrong, stop and explain: which test, why it looks wrong, and the change you suggest. The developer decides.

## 4. Stop

Show the files changed, the pytest summary line, and the ruff results. The next step is the developer's review, then `/chunk-commit NNN K`.

Do not run any git command that changes the repo.
