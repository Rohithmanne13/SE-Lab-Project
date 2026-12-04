# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- The final report is one submission version: `docs/Team007_Report.pdf`, compiled from the self-contained `docs/Team007_Report.tex` (architecture diagram drawn in TikZ); `docs/final-report.md`, `.pdf` and `.tex` removed; no "team lead" label (#82).

### Fixed

- The Stage 4 demonstration runbook `docs/demo/stage-4-demo.md` describes release 1.0.1: `/health` reports version 1.0.1, and the release step shows v1.0.0 and v1.0.1 (#80).

## [1.0.1] - 2026-12-04

Documentation for the course submissions; no change to the API or its behaviour.

### Added

- Final project report: `docs/final-report.md` and `docs/final-report.pdf` (6 pages), its LaTeX source `docs/final-report.tex` (same text; compile with pdflatex), and the architecture diagram `docs/final-report-architecture.png` (#78).
- `docs/submissions.md`: every deliverable of course Submissions 1 to 4 mapped to its path, with the reason where our path differs from the brief (#76).
- `docs/testing.md`: testing entry point with 48 test cases (input and expected result), the execution results of 2026-12-04 and the skill evaluation results; `docs/defects.md`: index of all eight defects with their issues and regression tests (TQ-3, TQ-4, TQ-7, TQ-8).
- `tests/README.md` and `skills/README.md`: where the Java tests and the brain skills are, and why (SK-0, ADR-0001).
- ADR-0005: one problem writer for all errors, and a hand-written OpenAPI contract - the two Stage 3 implementation choices that replace parts of ADR-0001 and ADR-0004 (SE-3).

### Changed

- Version 1.0.1 in `pom.xml`, `GET /health` and `docs/api/openapi.yaml`; README status.

### Fixed

- `docs/testing/skill-evaluations.md`: the Stage 1 human fidelity review, done by Suhith in the PR #18 review, was still marked pending (TQ-7).
- `docs/design/architecture.md` names the packages and class signatures as built (`ReconciliationReport` is in `service`; `IdempotencyService.execute`; `LedgerRepository.insertTransaction`/`insertEntry`), and its diagrams match the code: `createdAt` is text, errors go through `ProblemWriter`, `Clock` is in `config` (SE-2; review of #77).

## [1.0.0] - 2026-12-01

Stage 4 - Review. Release 1.0 of the SRS: the final release of the project.

### Added

- Stage 4 demonstration runbook `docs/demo/stage-4-demo.md`: FR-1 to FR-5 in Postman, simulate-transfer, local-check and brain-query live, roles and timing (SRS 6.8, UI-2).
- Requirement walkthrough `docs/demo/requirement-walkthrough.md`: FR-2.6 from brain note to SRS, ADR, design, code and tests (SE-5), with `tests/test_demo_docs.py` keeping both documents consistent with the repository.
- Stage 4 skill evaluations, traceability and development plan; Stage 4 review note and AI-session note (TQ-7, SE-4, SE-5, SB-2, AI-3).

### Changed

- Version 1.0.0 in `pom.xml`, `GET /health` and `docs/api/openapi.yaml`; README status.

### Fixed

- The Stage 2 local-check rows of `docs/testing/skill-evaluations.md` point to the Stage 3 runs (#64).

## [0.3.0] - 2026-11-28

Stage 3 - Testing and CI.

### Added

- The complete API of the SRS (FR-0 to FR-6): users and per-currency wallets, system funding accounts, ADMIN deposits, idempotent and concurrency-safe transfers, reversals, reconciliation, balance and ledger-history queries; API keys with CLIENT and ADMIN roles, RFC 9457 errors, request IDs and one JSON log line per request.
- SQLite schema migration `V1__schema.sql` with append-only triggers, and the SHA-256 hash chain of ledger entries (SI-4, FR-4.2-FR-4.4).
- Unit, integration, system, negative, precision, security and contract tests (166 Java tests), each system test ending with a reconciliation that must pass; JaCoCo coverage gate of 80 % for the service, domain and persistence layers, reported in CI (TQ-1-TQ-6, TQ-SEC, NFR-MAINT-2).
- simulate-transfer skill, also run end to end in CI (SK-5).
- OpenAPI 3.1 contract `docs/api/openapi.yaml` with Swagger UI at `/docs`, Postman collection, usage guide `docs/user-guide.md`, `.env.example` (SE-7, UI-1, UI-2).
- Load and crash tests in `scripts/nfr/` with recorded results; continuous testing and CI plan and results; defect log; Stage 3 review note (NFR-PERF, NFR-SAFE, TQ-7, TQ-8, SB-2).

### Changed

- The service requires `LEDGER_CLIENT_KEYS` and `LEDGER_ADMIN_KEYS`; local-check starts it with throwaway keys.
- SQLite connections are pooled (each with the SI-2 settings); test databases live in the system temporary folder.
- CI caches the Maven downloads.

## [0.2.0] - 2026-11-27

Stage 2 - Design.

### Added

- Architecture, data model and behaviour design with UML/ER diagrams and an error-code catalogue in `docs/design/` (SE-2).
- Architecture Decision Records ADR-0001 to ADR-0004 in `docs/adr/`, with a CI check that each cites distilled notes (SE-3, SB-3, CON-6).
- brain-refine skill; every inbox note filed into PARA folders and marked distilled (SK-2).
- brain-query skill with a 15-question evaluation set (SK-3).
- local-check skill: build, test, start, `GET /health`, report (SK-4).
- Spring Boot service skeleton (Java 21, Maven) with `GET /health`, SQLite connection settings, Checkstyle lint and tests; the CI build/lint/test job now builds (FR-6.4, SI-2, PR-5).
- Research notes on Superpowers and OpenAPI 3.1.0; Stage 2 review note; skill evaluation results (SB-6, SB-2, TQ-7).

### Fixed

- brain-ingest removes the empty-inbox placeholder written by brain-refine.

## [0.1.0] - 2026-11-23

Stage 1 - Requirements.

### Added

- Software Requirements Specification (FR, NFR, SK) in `docs/srs/` (SE-1); course material in `docs/course/`.
- Obsidian second-brain vault `brain/` with PARA folders, `index.md`, `log.md` and an SRS requirement index (SB-0, SB-1).
- brain-ingest Agent Skill with helper and evaluation scripts (SK-0, SK-1); 13 research notes added with it.
- Distilled notes on the vault workflow and the skill format (SB-3); Stage 1 review note (SB-2); AI-session notes (AI-3).
- `AGENTS.md` (SB-4), `README.md`, `CONTRIBUTING.md` with the branching strategy (PR-1) and this changelog (PR-4).
- CI skeleton on GitHub Actions: build/lint/test, secret scanning, SKILL.md and brain-note validation (PR-5, SEC-8, SEC-9).
- Development plan (SE-4), traceability matrix (SE-5), skill evaluation record (TQ-7) and regression tests (TQ-8).

[Unreleased]: https://github.com/Rohithmanne13/SE-Lab-Project/compare/v1.0.1...HEAD
[1.0.1]: https://github.com/Rohithmanne13/SE-Lab-Project/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/Rohithmanne13/SE-Lab-Project/compare/v0.3.0...v1.0.0
[0.3.0]: https://github.com/Rohithmanne13/SE-Lab-Project/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/Rohithmanne13/SE-Lab-Project/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/Rohithmanne13/SE-Lab-Project/releases/tag/v0.1.0
