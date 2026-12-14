---
name: verify-spec
description: Audit a finished ticket in a fresh context (chunk commits, test integrity, each criterion, scope, final run), record Pass or Fail in the spec, and print the PR title and body.
argument-hint: "<spec number>"
disable-model-invocation: true
context: fork
background: false
---

# /verify-spec: audit one finished ticket

Spec: $ARGUMENTS

You run as a separate checker in a fresh context. You did not write this code and you don't see the conversation that did: everything comes from the repo and the commands you run. Check as a reviewer. Don't take the spec's notes or an earlier Verification section on trust: rerun what you can.

Read-only: run only `git status`, `git diff` and `git log`. Never run a git command that changes the repo.

## 1. Find the spec and check it is ready

- Open `specs/NNN-*.md` (NNN padded to 3 digits). No spec: report that and stop.
- Status must be `Approved`. If not, report it and stop.
- `git status`: the branch must follow `type/NNN-slug` with this NNN. If any file other than the spec is uncommitted, report that and stop: verification runs on committed code.

## 2. Gather the inputs

- The whole spec: Scope (In and Out), Interface, Acceptance criteria, Test plan, Chunks, Done when.
- The "Invariants", "Testing rules" and "Commands" sections of `CLAUDE.md`.
- `git log --oneline develop..HEAD` and `git log --stat develop..HEAD`.
- `git diff develop...HEAD`, and `git log -p develop..HEAD -- api/tests` for the test changes commit by commit.

## 3. Run the checks

Each check is Pass or Fail.

- **Chunk-to-commit mapping:** every chunk K of N has exactly one commit whose subject ends `(#N - chunk K/N)` and matches the spec's commit line, in chunk order. Each chunk commit changes only its chunk's Files and test files. Commits that change only the spec or its page (`docs(specs): ...`) are fine. Any other commit that changes code fails.
- **Test integrity:** across the commits, no assertion from an earlier chunk was deleted or weakened: removed, loosened (exact value to truthy, `==` to `in`, a lower count, a removed `pytest.raises`), renamed, or marked `skip` or `xfail`. Pure additions and formatting are fine. No test calls a real model or the network: models are fakes.
- **Each acceptance criterion:** the test that proves it (read its body, not only its name: it must assert the criterion's Then) and whether it passes. No such test is a Fail.
- **Scope:** `git diff --name-only develop...HEAD` holds only files from the chunks' Files, their tests, the spec and its page. Nothing from Scope "Out" was built.
- **Final run:** on HEAD, `pytest` (whole suite) and `ruff check api`. Record the counts.

## 4. Write the Verification section

Put `## Verification` in the spec, before "Done when". If it exists, rewrite it.

- First line: `Checked on <date> by /verify-spec at <short HEAD hash>. Result: Pass` (or `Fail`).
- Table `| Check | Result | Notes |`: one row per check from step 3.
- Table `| Chunk | Commit | Result |`: one row per chunk, with its short hash.
- Table `| Criterion | Test | Result |`: one row per AC.
- **Failures:** each one with what is wrong and how to fix it. "None" if none.
- **Deviations:** files, tests or behaviour that differ from the Chunks, with the reason if the commits give one. "None" if none.

Tick a "Done when" box only when the section shows it holds. Edit nothing else: no code, no tests, no other spec section, no Status line. Don't fix failures, only list them.

## 5. Report

Your final message goes back to the main session, so make it the report: Pass or Fail, each check with its result, the chunk-to-commit table, each AC with its test and result, and each failure with its fix.

- **Fail:** end with the fixes and the next step: fix them, then run `/verify-spec NNN` again.
- **Pass:** suggest the commit `docs(specs): record spec NNN verification`, then `Refs #N`, and say the next step is `/spec-page NNN`. End with the PR for the developer to open into `develop`:
  - Title: Conventional Commits, `type(scope): summary`, from the ticket.
  - Body: 2 or 3 sentences on what the ticket adds, the chunk commits (hash and subject), the final run (`pytest`: n passed, `ruff check api`: clean), the spec and page paths, and last, on its own line, `Closes #N`.
  - Reminder: merge with a merge commit, not squash, so the chunk history stays.
