# Team 007 Final Report: Financial Ledger & Digital Wallet API

4 December 2026 · Team 007: Manne Rohith Sai (team lead), Sunnapu Suhith Reddy, Rudraraju Dhanush Varma, Abhiram P B S

## 1. Cover and summary

We built and released (`v1.0.1`) a REST backend for per-currency wallets whose ledger cannot lose, create or double-charge money, even under retries, concurrent requests and process crashes.

| | |
| --- | --- |
| Team | Team 007, Software Engineering Lab, IIIT Bangalore |
| Members | Manne Rohith Sai (BT2024144, team lead), Sunnapu Suhith Reddy (BT2024066), Rudraraju Dhanush Varma (BT2024211), Abhiram P B S (BT2024166) |
| Project | Project 2: Financial Ledger & Digital Wallet API |
| Repository | [github.com/Rohithmanne13/SE-Lab-Project](https://github.com/Rohithmanne13/SE-Lab-Project), tag `v1.0.1`. `docs/submissions.md` maps every course deliverable to its path |
| Requirements baseline | `docs/srs/Team007_SRS_Submission.pdf`: 179 requirement IDs, frozen after Stage 1 |

**Problem statement.** In a naive database, two simultaneous balance updates can overwrite each other, and a network retry can charge a user twice. The brief asks for a backend that treats money as verifiable truth: a double-entry ledger where every credit has an equal debit, idempotent transfers, race-safe concurrent updates, an immutable audit trail with explicit reversals, and an administrative reconciliation that proves the books balance.

**Outcome.** The service runs on Java 21 and Spring Boot with SQLite. Every money-moving request is one `BEGIN IMMEDIATE` transaction, entries are append-only and SHA-256 hash-chained, and amounts are integer minor units. It ships with 166 Java tests, 65 Python tests, four required CI checks, five Agent Skills, a 29-note Obsidian second brain and five ADRs. Stages 1 to 4 were released as `v0.1.0` to `v1.0.0`; `v1.0.1` adds the submission documentation. The Stage 4 live review with the teaching assistants is still to come, and its runbook is ready in `docs/demo/stage-4-demo.md`.

## 2. Scope and FR status

All seven functional areas of the SRS are done. The only partial or open items are cross-platform verification and TLS, both outside what release 1.0 targets (Linux machines, localhost). FR-1 to FR-5 come from the brief; we added FR-0 (cross-cutting API rules) and FR-6 (queries and health).

| FR | What it covers | Status | Evidence |
| --- | --- | --- | --- |
| FR-0 | API keys with CLIENT/ADMIN roles, strict validation, RFC 9457 errors, request IDs, 16 KiB body limit | Done | `CrossCuttingApiTest`, `SecurityApiTest` |
| FR-1 | Users, one wallet per user per currency, system funding accounts, ADMIN deposits | Done | `UsersApiTest`, `WalletsApiTest`, `DepositApiTest` |
| FR-2 | Transfers with a mandatory `Idempotency-Key`: replay, 422 on reuse, nothing stored on failure | Done | `IdempotencyApiTest`, `TransferApiTest`, `FaultInjectionTest` |
| FR-3 | Concurrent transfers on one wallet with no lost update; 503 when the lock times out | Done | `ConcurrencyApiTest` (20 x 100 from 1000: exactly 10 succeed), `BusyApiTest` |
| FR-4 | Append-only ledger enforced by triggers, hash chain, explicit reversals | Done | `SchemaConstraintsTest`, `HashChainTest`, `ReversalApiTest` |
| FR-5 | ADMIN reconciliation: debits = credits, balances = entry sums, chain intact | Done | `ReconciliationApiTest`, `TamperDetectionApiTest` |
| FR-6 | Balances, paged ledger history, transaction detail, `/health` | Done | `TransactionsApiTest`, `HealthEndpointTest` |

| Other requirement | Status | Note |
| --- | --- | --- |
| NFR-PERF-1 to 5 | Done | Transfer p95 140.5 ms (target 250 ms), 171 transfers/s (target 50), reconciliation of 100,002 entries in 1.77 s |
| NFR-SAFE-3/4, NFR-REL-2 | Done | 3 hard kills under load: 1,644 acknowledged transfers, 0 lost |
| NFR-PORT-1 (Windows, macOS, Linux) | Partial | local-check passed on all four laptops, all Linux: WSL on three and native Linux on one (brain log). The log also records one simulate-transfer run under Windows 11. macOS was never tested |
| CI-1 (TLS beyond localhost) | Not done, by scope | Release 1.0 runs only on localhost |

## 3. Architecture and key design decisions

Our central decision: correctness lives in the database's single-writer transaction, not in application locks. Every deposit, transfer and reversal is one `BEGIN IMMEDIATE` unit of work that takes SQLite's only write lock before the first balance is read, so races and double charges cannot happen by construction.

![Every money request is one transaction holding the single SQLite write lock](final-report-architecture.png)

A deposit, transfer or reversal passes the api checks, then runs its four steps inside one write transaction. Reads take a snapshot and never block that writer.

**Structure (CON-5, SE-6).** Code is layered `api` -> `service` -> `persistence`, with dependencies pointing one way, plus `domain` (value types, money rules), `support` (hashing, IDs) and `config`. Every external dependency sits behind an interface that tests replace: `TransactionRunner`, the repositories, `DatabaseHealth`, `Clock` and `IdGenerator`. Two guards back the rules: `LedgerJdbc` throws if a repository is used outside a unit of work, so no balance can be read outside its transaction (FR-3.2); and `PostingService`, the only code that changes a balance, refuses an unbalanced transaction, a negative non-system balance or a value beyond 2^53 - 1 before writing anything.

**Design decisions**, each an ADR that cites a brain note and the alternatives we rejected:

| Decision | What we chose | What we rejected, and why | ADR |
| --- | --- | --- | --- |
| Stack | Java 21, Spring Boot, plain `JdbcTemplate` with hand-written SQL | JPA/Hibernate: hides transaction boundaries; we must control `BEGIN IMMEDIATE`, triggers and `CHECK` constraints exactly | 0001 |
| Concurrency | One write transaction per money request, in a fixed order: key lookup, checks, funds, entries, balances, balance assertion, key record, commit | Optimistic version columns (retry loops); Java locks (fail across processes). Cost: one writer at a time, measured at 171 transfers/s against the 50/s required | 0002 |
| Idempotency | SHA-256 fingerprint of method, path and canonical JSON; the key record commits in the same transaction as the entries | A separate "reserve the key" transaction (pending state, crash cleanup). We also chose not to send the IETF draft's 409 for in-flight duplicates: the lock makes a duplicate see the committed record and get the replay | 0002 |
| Integrity | Triggers abort every `UPDATE`/`DELETE` on ledger tables; one global SHA-256 chain over a fixed pipe-joined line of fields; `reversed_by` derived when reading | Hashing JSON (key order and number formats vary); updating the original row on reversal (needs the very `UPDATE` the triggers forbid) | 0003 |
| Errors and input | One `ErrorCode` enum to RFC 9457 documents; a fixed check order; Jackson with no coercion, so `10.5`, `1e3`, `"100"` and `true` are rejected; money as `long` minor units | Spring's default error body (leaks class names); `BigDecimal` money (invites fractions) | 0004 |
| Error writer, API contract | One `ProblemWriter` for filters and controller advice alike; a hand-written `openapi.yaml` that `OpenApiContractTest` checks against the code | Spring `ProblemDetail` (never sees requests the filters reject); springdoc generation (contract would follow the code) | 0005 |

**A decision changed by evidence.** The first load test measured transfer p95 at 241.6 ms, close to the 250 ms limit, because each unit of work opened a new SQLite connection. A pool of 20 connections, each carrying the same PRAGMAs, brought it to about 150 ms (defect D5).

## 4. Testing and quality of AI-generated code

We trusted AI-generated code only as far as automated gates and an independent check could prove it. Every test runs on a fresh SQLite file in the system temporary folder, and every system test ends with a reconciliation that must report PASSED.

| Level | Tests | What it proves |
| --- | --- | --- |
| Unit | 39 | Accounting rules, money limits, hash chain and request fingerprint against fixed vectors |
| Integration | 37 | Commit and rollback on real SQLite, triggers and constraints, busy timeout, readers not blocking the writer |
| System (real HTTP) | 84 | Every endpoint, FR-0 to FR-6, with negative, precision, security and concurrency cases |
| Contract | 6 | `openapi.yaml` lists exactly the operations, fields and error codes the code has |
| Python | 65 | Skills, CI validators, NFR helpers, Postman collection, demo documents |

All pass, with line coverage of 96.4 % (service), 100 % (domain) and 92.1 % (persistence) against an 80 % gate. `docs/testing.md` lists 48 representative test cases with input and expected result.

**How we checked code the AI wrote**

- **A second implementation.** The hash chain was written again in Python for the load test. The Java reconciliation then verified 100,002 Python-written entries as PASSED.
- **Proof by breaking things.** `FaultInjectionTest` fails a transfer after its DEBIT entry and checks that nothing persisted. `TamperDetectionApiTest` drops the triggers, edits rows and expects FAILED. `crash_test.py` kills the real process mid-load.
- **Gates that cannot be argued with.** Checkstyle, a coverage gate, a test that fails if `float` or `double` appears in money code, and four required CI checks on every pull request.
- **Human approval.** Every merged pull request was approved by a member other than its author (AI-1).

**What the gates caught.** Five product defects, each with an issue (#48 to #52) and a regression test. For example, the AI configured a Jackson setting with the right name but the wrong type, and the service could not start at all (D1).

**A weakness, and the fix.** Up to release 1.0.0, reviews left little written trace: one PR comment and no inline comments across 25 pull requests. PR #77 shows what a review should leave. Suhith's review recorded three mismatches between the architecture diagrams and the code; they were fixed, and only then did he approve.

## 5. Agent skills and second brain usage

We built five Agent Skills, each a `SKILL.md` plus a standard-library Python script, and `brain/log.md` records 43 runs of them. Each prints PASS or FAIL per step, refuses rather than writing a half-finished result, and is validated in CI.

| Skill | What it does | How we used it |
| --- | --- | --- |
| brain-ingest (SK-1) | One source becomes a research note: summary only from the source, links to requirement IDs | 16 notes: 13 by Rohith in Stage 1, one each by Suhith, Dhanush and Abhiram from their own accounts |
| brain-refine (SK-2) | Files inbox notes into PARA folders, merges duplicates, repairs links | Dhanush filed all 16 notes in one run (3 projects, 4 areas, 9 resources), 0 broken links |
| brain-query (SK-3) | Answers only from vault notes and cites them, or says the vault has no answer | 15/15 on a fixed evaluation set; 3 logged queries; to be run live in the Stage 4 review |
| local-check (SK-4) | Build, test, start the server, call `GET /health`, report | Passed on all four laptops (6 logged runs); it exposed defect D2 when API keys became mandatory |
| simulate-transfer (SK-5) | Funds a wallet, sends a transfer twice with one key, fires two racing transfers, reconciles | Runs in CI after every build, plus 2 logged member runs; to be demonstrated in the Stage 4 review |

**How we used the brain.** The vault holds 29 notes in PARA folders: 16 research, 3 concept, 4 stage reviews and 6 AI-session notes.

- **The SRS as link targets.** `srs-requirements.md` was generated from the SRS, so all 179 IDs are headings that notes, skills and ADRs link to; CI fails on any broken link.
- **Research that changed the design.** The note on the IETF Idempotency-Key draft surfaced its 409 for in-flight duplicates and its quoted header value. ADR-0002 answered both, deliberately departing from the draft and saying why.
- **Decisions cite knowledge.** Every ADR and skill cites a distilled note (SB-3), enforced by CI.
- **Traceability.** `docs/demo/requirement-walkthrough.md` follows FR-2.6 from that note to ADR-0002, `IdempotencyService`, its tests and simulate-transfer step 3.

## 6. AI-assisted development

We used two assistants: Claude Code (Claude Opus 5.5) for the six sessions recorded as AI-session notes in `brain/projects/financial-ledger/` (AI-3), and Google Gemini alongside it. The pattern that worked: the AI drafts, then something independent of it decides whether the draft is right, whether a test, a validator, a second implementation or a person.

**Where it helped**

- **Rehearsed pull requests.** Each stage's pull requests were built in order on a scratch copy, with the full test suite, validators and real skills run after each one, before a member opened them.
- **Repeatable mechanics.** Scripts own the fixed parts of the brain skills, and the 179 requirement IDs were generated straight from the SRS rather than retyped.
- **Checking its own designs.** It executed the schema to prove every trigger and constraint, and parsed all 13 Mermaid diagrams, catching two invalid ones.

**Where it went wrong**

- **Plausible but wrong code.** D1 (a Jackson feature with the right name but the wrong type) stopped the service starting; D3 (a test base class) let the shared database override a test's own.
- **Shell slips.** An unquoted here-document executed back-quoted words from a document; a clean-up command matched its own shell and killed it.
- **Stale claims.** It once described the SRS revision history as "1.0" after we had changed it. Our lesson: verify claims against the files, not against earlier messages.
- **Drift it did not notice.** After Stage 3 the AI left design documents that no longer matched the code (ADR-0001/0004, architecture diagrams). It took a final check, and then Suhith's review of PR #77, to find them.

**Instances where a human was needed**

- **The SRS page limit.** Our first SRS ran to 27 pages against a 10 to 15 page limit set by the teaching assistants. Rohith decided what to cut and how the cover should read. Automated ID comparison then caught three losses the AI had introduced while condensing.
- **Independent review.** The AI that wrote the research notes cannot be their reviewer (AI-1). In PR #18 Suhith checked `sqlite-write-ahead-logging` and `para-method` against their sources; in PR #77 his review found what the authoring AI had missed.
- **The demo laptop.** Only trying it on a real team laptop showed that Postman on Windows cannot reach a service on `127.0.0.1` inside WSL; the runbook now checks this first.

## 7. Team process

Rohith led the team, and we worked in pairs that reviewed each other: Rohith and Suhith in Stages 1 and 3, Dhanush and Abhiram in Stages 2 and 4. Every change went through an issue, a branch, a pull request, four green CI checks and the partner's approval. `main` is protected, so no one could push to it directly.

**Roles** (from the commit history and pull requests)

- **Manne Rohith Sai (team lead):** wrote and committed the SRS; set up Stage 1 (vault, brain-ingest, CI skeleton, AGENTS.md); wrote the Stage 3 product code (ledger core, API, transfers, reversals, reconciliation); ran the Claude Code sessions that prepared each stage; the submission documentation and release 1.0.1.
- **Sunnapu Suhith Reddy:** reviewed Stage 1, including the fidelity check, and Rohith's Stage 3 and submission PRs. In Stage 3 he built the test plan and coverage gate, the OpenAPI contract, simulate-transfer, the load and crash tests, the user guide and Postman collection, and the wrap-up.
- **Rudraraju Dhanush Varma:** brain-refine, brain-query and local-check in Stage 2; the FR-2.6 walkthrough, demo runbook and Stage 4 review note; Stage 4 presenter.
- **Abhiram P B S:** the ADRs, design documents, service skeleton and release 0.2.0 in Stage 2; the Stage 4 evaluations and release 1.0.0; Stage 4 presenter.

**Communication.** WhatsApp calls, and in-person meetings for about a week. On GitHub, one issue per task named its requirement IDs (49 issues up to release 1.0.0), and each stage ended with a review note to which members added signed points.

**Contribution table** (from GitHub and the repository, up to release 1.0.0)

| Member | PRs authored (merged) | Lines added in own PRs | PRs reviewed and approved | Commits on `main` | Brain notes authored | Skill runs logged |
| --- | --- | --- | --- | --- | --- | --- |
| Manne Rohith Sai | 6 | 10,191 | 7 | 21 | 22 | 14 |
| Sunnapu Suhith Reddy | 7 | 4,476 | 6 | 7 | 1 | 4 |
| Rudraraju Dhanush Varma | 6 | 1,812 | 6 | 6 | 3 | 21 |
| Abhiram P B S | 6 | 2,410 | 6 | 6 | 2 | 4 |

Rohith opened 43 of the 49 issues and Abhiram 6. After the release, Rohith authored the submission documentation (PR #77) and release 1.0.1; Suhith reviewed and merged both.

Two caveats on these numbers. Rohith's Stage 1 pull request alone adds 3,053 lines, because Stage 1 was built before the others joined. And as the AI-session notes state, the Stage 2 to 4 work was prepared in Claude Code sessions that Rohith ran; the owners then committed it from their own accounts, reviewed each other, ran the skills on their own machines and prepared the presentation. Line counts therefore show who owned and shipped a pull request, not who typed each line, and every owner must be able to explain it (AI-2).

**Disagreements.** None is recorded in the issues or pull requests. Choices we settled together:

- deferring Dhanush's and Abhiram's research notes from Stage 1 to Stage 2;
- splitting Stage 3 about 60/40 between Rohith (product code) and Suhith (tests, CI, documentation);
- moving the FR-3 concurrency demo after FR-4 and FR-5, so that a Postman test would not turn red in front of the reviewers.

## 8. Challenges

The hardest technical problems came from SQLite's single writer and its file locking; the hardest team problem was that Stage 1 was built by one member before the others joined.

**Technical**

- **Throughput with one writer.** Serialising writes is what makes FR-3 safe, but opening a connection per request pushed p95 to 241.6 ms against a 250 ms limit (D5); pooling fixed it.
- **A reversal that cannot update.** FR-4.7 shows `reversed_by_transaction_id` on the original, but that row is immutable, so we derive the field at read time from the reversal that points back.
- **Test isolation.** One test base class let the shared database override a test's own, and the amount-limit test then broke five unrelated tests (D3). Test databases created on the Windows drive under WSL were slow and broke SQLite's local-disk assumption (D4).

**Team and coordination**

- **Late start for half the team.** Stage 1 was built mostly on one laptop, so Dhanush's and Abhiram's notes moved to Stage 2. From Stage 2 on, we split work by issue at the start of each stage.
- **Merge conflicts in the vault.** Every brain pull request edits `index.md` and `log.md`, so those PRs had to be opened one after another from the latest `main`.
- **Failures not caused by code.** Maven Central rate-limited a CI build (HTTP 429), and a leftover untracked file blocked a pull. We added a Maven cache to CI and a `git status` habit.

**AI-related**

- **Verification takes real time.** Every AI claim had to be checked against the files, the tests or the source, from SRS content to note fidelity.
- **Too much on one machine.** The Claude Code sessions all ran on Rohith's laptop, so the others learned the work from hand-off guides and the pull requests themselves.
- **Environment limits.** A source blocked by HTTP 403, a refused `npm` install, and WSL file ownership that stopped in-place builds from one session.

## 9. Learnings and individual reflections

Our main learning: put a rule where it cannot be bypassed (the database, CI, or a test that runs every time) rather than in a convention people must remember.

**Team learnings**

- **Let the database enforce invariants.** One `BEGIN IMMEDIATE` transaction made the FR-3 acceptance tests deterministic: exactly 10 of 20 and 1 of 2 transfers succeed on every run. The triggers made immutability independent of our code.
- **Make documentation testable.** The OpenAPI contract test and `test_demo_docs.py` fail when the docs drift from the code. The architecture drift PR #77 had to fix sat exactly where no such test existed.
- **Requirement IDs everywhere pay off.** Every note, ADR, test and traceability row names its IDs, so the FR-2.6 walkthrough found a trace at every step without searching.

**Individual reflections** (from each member's own signed points in the stage review notes)

- **Manne Rohith Sai.** Running reconciliation after every system test turned FR-5 into a safety net for the whole suite. AI code that looks right is not evidence: the strict-JSON setting that stopped the service from starting had the right name and the wrong type. Next time I would confirm limits, like the SRS page count, with the teaching assistants before writing.
- **Sunnapu Suhith Reddy.** Joining after most of Stage 1 was built showed me why every member should start at the beginning of a stage. The crash test convinced me most: three hard kills under load lost no acknowledged transfer on the real jar, which unit tests alone could not show.
- **Rudraraju Dhanush Varma.** Scripting brain-refine and testing it first caught an index bug before it touched the real vault, and a fixed 15-question evaluation set gave brain-query a concrete target. Rehearsing the demo found an ordering mistake that would have turned a test red in front of the reviewers.
- **Abhiram P B S.** Checking each pull request with `gh pr checks` and `gh pr diff` from an up-to-date `main` kept merges clean. Some failures had nothing to do with code (Maven Central's rate limit, WSL networking), so the environment needs the same care as the code. Tag a release only after CI is green on the merge commit.

## 10. Limitations and future work

The main limit is the price of our central decision: one SQLite writer is simple and provably safe, but it caps throughput and ties the service to one machine.

| Limitation | Why it exists | Future work |
| --- | --- | --- |
| One process, one SQLite file, one writer at a time (171 transfers/s measured) | SQLite locking is reliable only on one host's local disk (AS-1); multi-node was out of scope | A server database with row-level locks, so transfers on different wallets run in parallel |
| One global hash chain: every write waits for the previous entry | The SRS defines one global sequence (FR-4.4) | Per-wallet chains with a periodic global checkpoint |
| Idempotency keys are kept forever | FR-2.9: no expiry in release 1.0 | A published expiry window and cleanup |
| API keys only; no TLS, key rotation or end-user login | Release 1.0 runs on localhost; clients authenticate their own users (AS-2) | TLS in front of the service, key rotation, per-client keys |
| Tested on Linux and WSL only | Every member's laptop runs one of them | A CI matrix with Windows and macOS runners |
| brain-query ranks notes by keyword frequency, not meaning | A standard-library script was enough for a 29-note vault | Embedding-based search as the vault grows |

**Documentation drift, fixed.** A final check against the code found design documents that had drifted since Stage 3. PR #77 fixed them without touching code: ADR-0005 records the hand-written OpenAPI contract and the single `ProblemWriter`, and `architecture.md` now shows the packages, signatures and diagrams as built.

## Appendix: where each submission item is

[`docs/submissions.md`](submissions.md) maps every deliverable of Submissions 1 to 4 to its path. Four paths differ from the briefs, and a README at each named path points to ours:

| The brief names | In the repository | Why |
| --- | --- | --- |
| `skills/brain/brain-refine/`, `skills/brain/brain-query/` | `skills/brain-refine/`, `skills/brain-query/` | SRS SK-0 requires `skills/<skill-name>/`, and CI enforces it (`skills/README.md`) |
| `tests/` for unit to security tests | `src/test/java/` (166 Java tests) and `tests/` (65 Python tests) | Maven runs Java tests from `src/test/java/`, per ADR-0001 (`tests/README.md`) |
| `docs/testing.md` | `docs/testing.md`, with the detail in `docs/testing/` | Plan, results and evaluations were written per stage in that folder |
| `docs/defects.md` | `docs/defects.md`, with the full log in `docs/testing/defect-log.md` | As above; also [issues labelled `bug`](https://github.com/Rohithmanne13/SE-Lab-Project/issues?q=label%3Abug) |
