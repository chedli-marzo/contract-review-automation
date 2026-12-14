# PRD: Contract Review Automation

Project 2 (legal). Repo: contract-review-automation. Status: approved Dec 14, 2026. User stories live on the GitHub Projects board.

> Copied from Notion on Dec 14, 2026. Notion is the source of truth.

## 1. Problem

Mid-market companies and small law firms review the same commercial contracts again and again. A person reads 20 to 60 pages to find a few things: who the parties are, how long it runs, how it ends, how much liability is capped, and whether it renews automatically. It takes 30 to 90 minutes per contract, and risky clauses get missed when people are tired or rushed.

## 2. Users

- **Reviewer** (legal ops, paralegal, in-house lawyer): wants a one-page summary with risk flags, each linked to the exact sentence, so they can check it fast.
- **Admin** (whoever runs it): picks the model and the rules, and checks accuracy.

## 3. Goals and success metrics

| Metric | Target |
| --- | --- |
| Recall per field on a fixed set of 50 CUAD contracts | 80% or more |
| Recall for Liability (missing an uncapped liability clause is the dangerous error) | 90% or more |
| Precision per field | Measured and published |
| Every quote matched to a span in the contract (normalized exact match, then fuzzy match at 95% or more) | 100% |
| Output passes Pydantic validation on every model, local included (after at most 1 retry) | 98% or more |
| Time per contract on a cloud model | Under 60 seconds |
| Rule engine unit tests | 100% pass |
| Accuracy per model (local vs cloud) | Measured and published |

## 4. Milestones

| # | Milestone | Done when | Date |
| --- | --- | --- | --- |
| M0 | Kickoff | PRD approved, repo and board set up, local model test done (gpt-oss:20b vs Qwen3 8B on 5 contracts: RAM, speed, accuracy) | Wed Dec 16 |
| M1 | Architecture approved | Architecture doc, decision records and rulebook v1 approved | Fri Dec 18 |
| M2 | Extraction works | POST /v1/review takes contract text and returns the 5 fields with quotes; LLMClient supports Gemini, Groq and Ollama; CI green | Wed Dec 23 |
| M3 | Rules and accuracy | Rule engine with pytest; CUAD runner on a 10-contract smoke set first, then all 50; precision and recall per field and per model | Sun Jan 3 |
| M4 | v1 live | FastAPI on Cloud Run, per-visitor limit, model list from config, engineering README drafted | Sun Jan 10 |
| M5 | v2 built | n8n flow (email or form in, report out by email), Next.js dashboard with a settings modal to pick the model, PDF upload (text PDFs) | Sun Jan 24 |
| M6 | v2 shipped | Business case study, engineering README, 2-minute demo video, n8n template published | Wed Jan 27 |

Days off: Dec 28 and Dec 29. Project 1 keeps about 1 hour a day until its embedding quota work is done.

## 5. What it extracts (mapped to CUAD labels)

| Field | CUAD label(s) |
| --- | --- |
| Parties | Parties |
| Term | Agreement Date, Effective Date, Expiration Date |
| Renewal | Renewal Term, Notice Period to Terminate Renewal |
| Termination | Termination for Convenience |
| Liability | Cap on Liability, Uncapped Liability |

Each field returns a value, a list of quotes (a field can appear in more than one place), and "not found" when the contract has no such clause. Each quote returns the original contract text and its start and end position, not the model's copy.

## 6. Rulebook v1

The model only extracts facts. Plain Python code applies the rules. Rules and thresholds live in a YAML file.

| ID | Rule | Severity |
| --- | --- | --- |
| R1 | No liability cap found, or an uncapped liability clause exists | High |
| R2 | Renews automatically and the notice to stop it is under 30 days | Medium |
| R3 | Renews automatically and no notice period is stated | High |
| R4 | Only one party can terminate for convenience (neutral in v1: names the side holding the right) | Medium |
| R5 | Initial term over 3 years with no termination for convenience | Medium |
| R6 | Parties or Term not found | Info: check manually |

v2: the reviewer can optionally name their party; R4 becomes High when only the other side can terminate.
Later: R7, liability cap too low (needs currency and fee parsing).

## 7. Scope

- **v1:** API that takes plain text, extracts the 5 fields with quotes, applies rule flags, lets the caller choose the model from a fixed list, CUAD test runner, live deployment.
- **v2:** n8n intake and email report (n8n runs locally in Docker; docker-compose.yml and workflow JSON in the repo), Next.js dashboard, model settings modal, text-based PDF upload. Stateless: shows only the current review, with a Markdown or JSON download. No database.
- **Out of scope:** suggested edits or redlines, legal advice, scanned PDFs (OCR), languages other than English, user accounts, storing reviews, comparing several contracts.

## 8. Non-functional requirements and tech stack

- **Pattern A:** Python 3.12, FastAPI, Pydantic, pytest. No embeddings (lesson from Project 1): the whole contract goes to the model in one call.
- **Models (all free):** Gemini 3.5 Flash-Lite is the default cloud model (500 requests/day, 250K tokens/min). Groq gpt-oss-120b is the second cloud option. Ollama runs locally and appears only when `OLLAMA_URL` is set; `num_ctx` is set so long contracts are not cut off.
- **LLMClient:** one interface, structured output per provider (Gemini `response_schema`; Ollama `format` with the JSON schema; Groq JSON mode plus the schema in the prompt), then Pydantic validation with 1 retry.
- **Input limits:** a max input size per provider in config. A contract too long for the chosen model returns 422 with a clear message (for example "too long for groq, try gemini-flash-lite").
- **Hosting:** Cloud Run (1 instance max, budget alert), Next.js on Vercel.
- **Security:** per-visitor limit (for example 5 reviews a day) as an in-memory counter keyed by IP. It resets when the container restarts, which is fine for v1 (no Redis or database). The client IP is read from the last X-Forwarded-For entry, which Google's load balancer adds. Contract text is treated as data, never as instructions.
- **Privacy:** the demo warns users not to upload confidential contracts (free cloud tiers may use prompts for training). Real client documents use local mode only. No contract text is stored.
- **CI/CD:** tests and lint run on every pull request. Same branches, commits and spec workflow as Project 1.

## 9. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Free quotas change or run out | LLMClient makes the provider a config setting; CUAD runs use the local model |
| Local model too slow or too heavy on the M3 (24 GB) | M0 test picks the model from measured numbers; run tests with the browser closed |
| A full CUAD run takes hours locally | 10-contract smoke set first; full 50 only when it passes |
| The model invents values | Every quote must match a span in the contract; precision and recall measured against CUAD |
| Project 1 (1 h/day) overlaps with this plan | Dates include that hour; review at M2 |
| Scope grows | Anything not in section 7 goes to the "Later" column |
