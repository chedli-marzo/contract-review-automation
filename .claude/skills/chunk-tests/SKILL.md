---
name: chunk-tests
description: Write the failing tests for one chunk of an approved spec (red), run them, and stop.
argument-hint: "<spec number> <chunk number>"
disable-model-invocation: true
---

# /chunk-tests: red for one chunk

Arguments: $ARGUMENTS (spec number NNN, chunk number K)

## 1. Check the spec

- Open `specs/NNN-*.md` (NNN padded to 3 digits). No spec: say so and stop.
- If its Status is not `Approved`, say so and stop.
- Find `### Chunk K/N`. No such chunk: say so and stop.
- `git log --oneline develop..HEAD`: chunks 1 to K-1 each have a commit ending `(#N - chunk J/N)`. If one is missing, ask the developer to commit it first, then stop.

## 2. Write the tests

- Read chunk K (Files, Interface, Criteria covered, Tests), the existing tests in `api/tests/`, and the code they touch. Read "Testing rules" in `CLAUDE.md`.
- Write or extend `api/tests/test_*.py` with only the tests listed for chunk K. Names match the spec exactly. Nothing for later chunks.
- Each test asserts the behaviour its line in the spec describes, against the chunk's Interface.
- Models (Gemini, Groq, Ollama) are always faked: a fake `LLMClient` through `app.dependency_overrides` or passed in. Tests never call a network.
- Import code that doesn't exist yet inside the test, not at the top of the file, so a missing name fails only chunk K's tests and the file's earlier tests still run.
- No `xfail` or `skip` markers. Shared fakes and fixtures go in `api/tests/conftest.py`.
- Never edit or delete an earlier chunk's tests.

## 3. Run

- Run `pytest` (whole suite).
- Expected: chunk K's new tests fail for the right reason: `ImportError`, `NotImplementedError` or an assertion about the behaviour. A syntax error, a typo, a fixture error or a network call is the wrong reason: fix the test and rerun.
- A new test that already passes tests nothing new: report it.
- All tests from chunks 1 to K-1 still pass. If an earlier test fails, stop and report it. Don't fix it.

## 4. Stop

Show the test files changed, the pytest summary line, each new test with its failure reason (one line each), and the number of earlier tests still passing. The next step is `/chunk-build NNN K`.

Do not write production code. Do not run any git command that changes the repo.
