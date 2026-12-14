---
name: chunk-commit
description: Check one finished chunk (scope, tests, lint) and print the git add and git commit commands for the developer to run.
argument-hint: "<spec number> <chunk number>"
disable-model-invocation: true
---

# /chunk-commit: commit commands for one chunk

Arguments: $ARGUMENTS (spec number NNN, chunk number K)

Read-only: run only `git status`, `git diff` and `git log`. Never run a git command that changes the repo (add, commit, push, checkout, merge, reset or any other).

## 1. Check the scope

- Read chunk K in `specs/NNN-*.md`: its commit line, Files and Tests.
- Run `git status` (it shows new files too) and `git diff --stat`. No change at all: say so and stop.
- Every changed or new file must be in chunk K's Files or be a test file holding chunk K's tests. List any unexpected file and stop.
- Run `git diff api/tests`. A removed or changed line inside an earlier chunk's test: list it and stop.

## 2. Run the checks

- `pytest` (whole suite) and `ruff check api`. Both must pass. If either fails, show the output and stop.
- `pytest <chunk K's test files>` gives the count for the Verified line.

## 3. Print the commands

Print the exact commands for the developer to run, with the real files and the real test count:

```
git add <each file from step 1>
git commit -F - <<'EOF'
<commit line from the spec, exactly>

- <what behaviour was added>
- <edge cases covered>

Verified: pytest <test files> (<n> passed), ruff check api
Refs #N
EOF
```

Then stop. After the developer commits, the next step is `/chunk-tests NNN K+1`, or `/verify-spec NNN` after the last chunk.
