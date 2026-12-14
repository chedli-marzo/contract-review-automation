# Spec NNN: `<issue title>`

**Issue:** #N · **Milestone:** M? · **Status:** Draft | Approved (date)

## Goal

<1 to 2 sentences: what changes for the user or the system, and why.>

## Context

- **PRD:**
- **Architecture:**
- **Invariants that apply:**
- **Depends on:**

## Scope

**In:**

- ...

**Out:**

- ...

## Interface

<API contract, function signature, CLI or UI behaviour. For an endpoint: method, path, request body, response body, status codes.>

## Data changes

<Tables, columns, migrations, settings, env variables. "None" if none.>

## Acceptance criteria

- **AC1:** Given `<state>`, when `<action>`, then `<result>`.
- **AC2:** ...

## Test plan

| Criterion | Test |
| --- | --- |
| AC1 | `test_<behaviour>` |

## Chunks

Rules: chunks are ordered. Each chunk is independently testable and leaves the whole suite green. Every AC is covered by at least one chunk. Aim for 2 to 6 chunks; a chunk is at most about half a day.

### Chunk K/N: <short name>

- Commit: `feat(scope): imperative summary (#N - chunk K/N)`
- Files: <exact paths to create or change>
- Interface: <exact signatures, Pydantic models, endpoint contract>
- Criteria covered: AC1, AC3
- Tests:
  - Happy path: `test_<behaviour>` - <one line>
  - Edge: `test_<behaviour>` - <one line>
- Depends on: chunk J (or none)

## Open questions

- ...

## Done when

- [ ] All criteria have passing tests
- [ ] Lint passes
- [ ] Every chunk committed once, ending `(#N - chunk K/N)`
- [ ] `/verify-spec` reports Pass
- [ ] PR into `develop` with `Closes #N`
