---
description: Finish a ticket's plain-language page (docs/spec-pages/NNN-slug.html) after /verify-spec, with each chunk marked done and the check results.
argument-hint: "<issue number>"
disable-model-invocation: true
---

# /spec-page: finish the page for one ticket

Issue: $ARGUMENTS

The page has two modes. Draft mode is `/spec` step 4: chunks "Not built yet", checks "Not checked yet". This skill is final mode: what was really built and checked.

## 1. Find the files

- The spec `specs/NNN-*.md` (NNN = the issue number padded to 3 digits) and its page `docs/spec-pages/NNN-slug.html`.
- No spec: ask the developer to run `/spec NNN` first, then stop.
- No Verification section in the spec: ask the developer to run `/verify-spec NNN` first, then stop.
- No page: copy `.claude/skills/spec-page/template.html` to `docs/spec-pages/NNN-slug.html`, fill sections 1 and 2 as `/spec` step 4 describes, then go on.

## 2. Read the spec and the commits

- All of the spec: Status, Goal, Scope, Acceptance criteria, Chunks, Decisions, Verification (results, failures, deviations), and "Notes for other tickets". The page adds no fact the spec or the commits don't hold.
- `git log --oneline develop..HEAD`: the commit for each chunk is the one whose subject ends `(#N - chunk K/N)`.

## 3. Update the page

- **Header:**
  - The status pill follows the Verification result: `status-approved` when it is Pass, `status-draft` while failures remain, `status-blocked` when blocked.
  - Pull request: its number if `gh pr view` finds one, else "not opened yet".
  - The lead stays 3 or 4 sentences: what existed before, what was done, and what it lets the app do now.
- **Section 1:**
  - Keep the picture.
  - Bring the table and the scope boxes in line with what was really done.
  - "Why it matters" names the tickets this one unblocks.
- **Section 2:** keep the terms, and add one if the work brought in a new thing a reader needs, up to 6.
- **Section 3, chunk roadmap:** one card per chunk, in order.
  - Mark each chunk done: add the class `done` to its `chunk-card` and use `<span class="res pass">Done · <code>abc1234</code></span>`, with its short hash from `git log develop..HEAD`. A chunk with no commit keeps `<span class="res todo">Not built yet</span>`.
  - Bring each card's files, interface and tests in line with what the commit really holds. Happy paths keep `test-happy`, edge cases keep `test-edge`.
- **Section 4:**
  - One row per acceptance criterion, with results taken only from the Verification section:
    - `<span class="res pass">Passed</span>`
    - `<span class="res fail">Failed</span>`
    - `<span class="res todo">Not checked yet</span>` for a gap.
  - The tally is `X of Y`: X criteria passed, out of Y criteria. The bar's width is X/Y as a percentage.
  - A gap is never counted as passed.
- **Section 5, review checklist:** one unchecked `<input type="checkbox">` per acceptance criterion, with its test name. The list matches the spec's criteria exactly.
- **Section 6:**
  - The callout holds the biggest surprise (from the deviations in Verification): what it was, why it mattered, and what changed. Delete the callout if nothing surprising happened.
  - The card lists the spec's Decisions, with their date, one sentence each.
- **Section 7:** what comes next, from "Notes for other tickets", the open failures, and the PR (the developer opens it into `develop` with `Closes #N` and merges with a merge commit).

Rules:
- Name the real thing first, in `<code>`, then explain it plainly, for a reader who doesn't know the codebase.
- Fill every `{{…}}` slot and delete every template comment. `grep -nE '\{\{|<!--' <page>` prints nothing.
- Don't change the design tokens, the CSS or the script. The page stays one file, with no external scripts or images; the only external resource is the Geist font link the template already has.
- No secret, key or real connection string.

## 4. Check

If the `browser-automation` skill is available, load the page. It renders with no console errors, every section is reachable from the sidebar and the arrow keys, and the checkboxes tick.

## 5. Stop

Show the page path, the tally, each chunk with its hash, and what changed since the draft. Ask the developer to approve or change it. Suggest the commit: `docs(specs): finish spec NNN page`, then `Refs #N`. The page goes in the same PR as the ticket's code; the developer does all git work. Do not run any git command that changes the repo.
