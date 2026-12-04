# Development plan and task breakdown

Required by SRS **SE-4**; kept up to date as work proceeds. Scope is exactly the submitted SRS (`docs/srs/Team007_SRS_Submission.pdf`) - nothing outside it is planned. Deliverables per stage follow SRS section 6.8.

Every task becomes a GitHub Issue (PR-2) and is delivered through a reviewed pull request (PR-3). Owners are recorded in the Issue; the traceability matrix (`docs/traceability.md`, SE-5) links each requirement to its issue, PR, test, skill and brain note.

## Team

| Member | Roll no. | GitHub |
|---|---|---|
| Manne Rohith Sai | BT2024144 | Rohithmanne13 |
| Sunnapu Suhith Reddy | BT2024066 | suhithreddy07 |
| Rudraraju Dhanush Varma | BT2024211 | RudrarajuDhanushvarma |
| Abhiram P B S | BT2024166 | Bhargava180724 |

## Stage 1 - Requirements

| # | Task | Requirements | Owner | Status |
|---|---|---|---|---|
| 1.1 | SRS with FR, NFR and SK requirements | SE-1 | Team | Done (submitted) |
| 1.2 | Obsidian vault `brain/` with PARA folders, `index.md`, `log.md` | SB-0 | Rohith | Done |
| 1.3 | brain-ingest skill (SKILL.md, helper and evaluation scripts) | SK-0, SK-1 | Rohith | Done |
| 1.4 | At least 10 research notes added with brain-ingest | SK-1 | Rohith (13 notes) | Done |
| 1.5 | Research note ingested with brain-ingest from his own account (Model Context Protocol intro, #13) | SB-6, SK-1 | Suhith | Done |
| 1.6 | AGENTS.md at the repository root | SB-4 | Rohith | Done |
| 1.7 | Repository skeleton: README, CONTRIBUTING (branching strategy), CHANGELOG | PR-1, PR-4, SE-7 | Rohith | Done |
| 1.8 | CI skeleton: build/lint/test, secret scan, SKILL.md and brain-note validation | PR-5, SEC-8, SEC-9 | Rohith | Done |
| 1.9 | Development plan (this file) and traceability matrix | SE-4, SE-5 | Rohith | Done |
| 1.10 | Skill evaluation run, results recorded | TQ-7 | Rohith; fidelity review by a reviewer | Done; fidelity review in PR |
| 1.11 | Stage 1 review note and AI-session notes | SB-2, AI-3 | Rohith; all members add points | Done (draft) |
| 1.12 | GitHub Issues for the Stage 1 work; branch protection on `main` (1 approving review, CI required) | PR-2, PR-3 | Rohith | Done |
| 1.13 | Review the Stage 1 PR (#18), including the human fidelity check; add review points | PR-3, AI-1, SB-2 | Suhith | Done |
| 1.14 | Merge the Stage 1 PR; tag release `v0.1.0` and update CHANGELOG | PR-3, PR-4 | Rohith | Done |

## Stage 2 - Design

| # | Task | Requirements | Owner | Status |
|---|---|---|---|---|
| 2.0 | Research notes from Dhanush (Superpowers skill set, #14) and Abhiram (OpenAPI 3.1.0, #15), each from his own account - deferred from Stage 1 by team decision | SB-6, SK-1 | Dhanush, Abhiram | Done |
| 2.1 | ADR-0001: implementation language, framework and build tool (citing a distilled note) | CON-6, SE-3, SB-3 | Abhiram (#23) | Done |
| 2.2 | Architecture and design documentation with UML and ER diagrams | SE-2, CON-5, DR-1 | Abhiram (#24) | Done |
| 2.3 | Further ADRs for significant decisions (e.g. idempotency storage, locking, hash-chain serialisation) | SE-3, FR-2.4, FR-3.1, FR-4.4 | Abhiram (#23) | Done - ADR-0002 to ADR-0004 |
| 2.4 | brain-refine skill | SK-2 | Dhanush (#21) | Done |
| 2.5 | brain-query skill | SK-3 | Dhanush (#22) | Done |
| 2.6 | First version of local-check skill | SK-4 | Dhanush (#26) | Done |
| 2.7 | Turn on the build/lint/test CI job for the chosen build tool | PR-5, TQ-5 | Abhiram (#25) | Done - service skeleton with GET /health |
| 2.8 | Skill evaluations; Stage 2 review note | TQ-7, SB-2 | Abhiram, Dhanush (#27) | Done |
| 2.9 | Release `v0.2.0` | PR-4 | Abhiram (#28) | After merge |

## Stage 3 - Testing and CI

Split by team decision: about 60 % to Rohith (the product code and its tests) and 40 % to Suhith (test and CI plan,
skill, API documentation, non-functional tests, wrap-up); each reviews and merges the other's pull requests.

| # | Task | Requirements | Owner | Status |
|---|---|---|---|---|
| 3.1 | Ledger core: schema migration, domain, hash chain, providers, persistence, system funding accounts | SI-1-SI-4, DR-1-DR-7, FR-1.5, FR-4.2-FR-4.4, CON-5, SE-6, TQ-1 | Rohith (#37) | Done |
| 3.2 | Continuous testing and CI plan; coverage gate; CI Maven cache | PR-5, TQ-5, NFR-MAINT-2 | Suhith (#38) | Done |
| 3.3 | API foundation (keys, roles, request IDs, size limit, problem details, strict JSON, access log); users and wallets | FR-0, FR-1.1-FR-1.5, FR-1.9, FR-6.1, FR-6.2, NFR-OBS-1, SEC-1, SEC-4-SEC-7 | Rohith (#39) | Done |
| 3.4 | Deposits, idempotent transfers, concurrency, transaction queries; integration, negative and precision tests | FR-1.6-FR-1.8, FR-2, FR-3, FR-6.3, TQ-1, TQ-2, TQ-4, TQ-6 | Rohith (#40) | Done |
| 3.5 | Reversals and reconciliation; tamper and security tests | FR-4.1, FR-4.5-FR-4.7, FR-5, NFR-REL-1, NFR-REL-5, TQ-3, TQ-SEC | Rohith (#41) | Done |
| 3.6 | OpenAPI contract and Swagger UI at /docs, contract test | SE-7, CON-4, UI-1, FR-0.2 | Suhith (#42) | Done |
| 3.7 | simulate-transfer skill with test results; CI end-to-end step | SK-5, TQ-7 | Suhith (#43) | Done |
| 3.8 | Load and crash tests with recorded results | NFR-PERF-1-NFR-PERF-5, NFR-SAFE-3, NFR-SAFE-4, NFR-REL-2 | Suhith (#44) | Done |
| 3.9 | Usage guide, Postman collection, README, `.env.example` | SE-7, UI-2, NFR-USE-1, CON-9 | Suhith (#45) | Done |
| 3.10 | Skill evaluations, test results, defect log, Stage 3 review note, traceability, changelog | TQ-7, TQ-8, SB-2, SE-4, SE-5, AI-3, PR-4 | Suhith (#46); review points Rohith (#41) | Done |
| 3.11 | Release `v0.3.0` | PR-4 | Rohith (#47) | Done |

## Stage 4 - Review

Done by Dhanush and Abhiram, two pull requests each; each reviews and merges the other's. Abhiram releases 1.0.0.

| # | Task | Requirements | Owner | Status |
|---|---|---|---|---|
| 4.1 | Walkthrough of FR-2.6 from brain note to ADR, code and test; rehearsal runs of local-check and brain-query | SE-5, SK-3, SK-4 | Dhanush (#66) | Done |
| 4.2 | Stage 4 skill evaluations (simulate-transfer and local-check rehearsal runs), traceability, development plan | TQ-7, SK-5, SK-4, SE-4, SE-5 | Abhiram (#68) | Done |
| 4.3 | Demonstration runbook (FR-1 to FR-5 in Postman, the skills live, roles and timing); Stage 4 review note | FR-1-FR-5, UI-2, SB-2 | Dhanush (#67) | Done |
| 4.4 | Release 1.0.0 preparation: version, CHANGELOG, README, review points, AI-session note | PR-4, SB-2, AI-3 | Abhiram (#69) | Done |
| 4.5 | Final release tag `v1.0.0` (SRS release 1.0) | PR-4 | Abhiram (#70) | Done at the release |
| 4.6 | Live review: demonstration, skills live, walkthrough | FR-1-FR-5, SK-3-SK-5, SE-5 | Dhanush and Abhiram (#71) | At the review |
| 4.7 | Map every course submission item to its path; testing entry point with test cases and results; defect index; ADR-0005; architecture drift fixed | SE-2, SE-3, SE-4, SE-5, SE-7, TQ-7, TQ-8 | Rohith (#76) | Done |
| 4.8 | Final project report; patch release `v1.0.1` with the submission documentation | PR-4, SB-2 | Rohith (#78) | Done at the release |
