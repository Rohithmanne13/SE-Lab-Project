# Course submissions: where each deliverable is

Every item the course asked for, per submission, and the path that holds it. Release `v1.0.1` contains all of them.
Where our path differs from the one the brief names, the last column says why. Requirement IDs refer to the submitted
SRS (`docs/srs/Team007_SRS_Submission.pdf`).

## Submission 1 - Requirements (release `v0.1.0`)

| Deliverable | Path |
|---|---|
| SRS with FR, NFR and SK requirements | `docs/srs/Team007_SRS_Submission.pdf` (and `.docx`); every requirement ID as a linkable heading in `brain/projects/financial-ledger/srs-requirements.md` |
| Obsidian vault with PARA, `index.md`, `log.md` | `brain/` |
| brain-ingest skill and at least 10 research notes | `skills/brain-ingest/SKILL.md`; 13 notes logged in `brain/log.md` |
| `AGENTS.md`; repository and CI skeleton | `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, `.github/workflows/ci.yml` |

## Submission 2 - Design (release `v0.2.0`)

| The brief asks for | Path in this repository | Note |
|---|---|---|
| Design doc: system architecture and design documentation | [`docs/design/architecture.md`](design/architecture.md) (context, layers, provider interfaces, API surface, configuration, deployment), [`docs/design/behaviour.md`](design/behaviour.md), [`docs/design/error-codes.md`](design/error-codes.md) | Markdown; GitHub draws the Mermaid diagrams |
| UML diagrams | 13 diagrams: class diagram and component, layer and deployment diagrams in `architecture.md`; 6 sequence and 2 state diagrams in `behaviour.md` | |
| ER diagram (Financial Ledger) | [`docs/design/data-model.md`](design/data-model.md): ER diagram, SQLite schema, the rules it enforces | |
| `docs/adr/`, each ADR citing a distilled brain note | [`docs/adr/`](adr/README.md): ADR-0001 to ADR-0005 | `scripts/ci/validate_adrs.py` checks the citations in CI (SB-3) |
| `skills/brain/brain-refine/SKILL.md` | [`skills/brain-refine/SKILL.md`](../skills/brain-refine/SKILL.md) | SRS SK-0 requires `skills/<skill-name>/` and CI enforces it, so there is no `skills/brain/` level ([`skills/README.md`](../skills/README.md)) |
| `skills/brain/brain-query/SKILL.md` | [`skills/brain-query/SKILL.md`](../skills/brain-query/SKILL.md) | as above |
| `skills/local-check/SKILL.md` | [`skills/local-check/SKILL.md`](../skills/local-check/SKILL.md) | |
| `brain/`: `index.md`, `log.md`, refined PARA notes, Stage 2 review note | `brain/index.md`, `brain/log.md`; notes in `projects/`, `areas/`, `resources/` (inbox empty, all `distilled`); `brain/projects/financial-ledger/stage-2-review.md` | |

## Submission 3 - Testing (release `v0.3.0`)

| The brief asks for | Path in this repository | Note |
|---|---|---|
| `tests/`: unit, integration, system (FR-1 to FR-5), negative and security tests on an isolated test database | `src/test/java/edu/iiitb/team007/ledger/` (166 JUnit tests) and `tests/` (65 Python tests) | Maven compiles and runs Java tests from `src/test/java/` (ADR-0001); [`tests/README.md`](../tests/README.md) maps each kind of test to its classes |
| `docs/testing.md`: testing plan, test cases, execution results, skill evaluation results | [`docs/testing.md`](testing.md) (test cases, results, skill evaluation summary) with the detail in `docs/testing/`: [`test-plan.md`](testing/test-plan.md), [`skill-evaluations.md`](testing/skill-evaluations.md), [`performance-results.md`](testing/performance-results.md), [`crash-test-results.md`](testing/crash-test-results.md) | |
| `skills/simulate-transfer/SKILL.md` with its test results | [`skills/simulate-transfer/SKILL.md`](../skills/simulate-transfer/SKILL.md); results in `docs/testing/skill-evaluations.md` and in every CI run | |
| `docs/defects.md` or a GitHub Issues link | [`docs/defects.md`](defects.md); full log [`docs/testing/defect-log.md`](testing/defect-log.md); [issues labelled `bug`](https://github.com/Rohithmanne13/SE-Lab-Project/issues?q=label%3Abug) | |
| `docs/traceability.md` | [`docs/traceability.md`](traceability.md) | |
| Stage 3 review note in `brain/` | `brain/projects/financial-ledger/stage-3-review.md` | |

## Submission 4 - Review (release `v1.0.0`)

| Deliverable | Path |
|---|---|
| Live demonstration of FR-1 to FR-5 in a client; skills live | `docs/demo/stage-4-demo.md`; `docs/api/financial-ledger.postman_collection.json` |
| Walkthrough of one requirement from brain note to ADR, code and test | `docs/demo/requirement-walkthrough.md` (FR-2.6) |
| Review note for each stage | `brain/projects/financial-ledger/stage-1-review.md` to `stage-4-review.md` |
| Final release tag | `v1.0.0` (Stage 4), `v1.0.1` (this documentation); `CHANGELOG.md` |
| Final project report | [`docs/final-report.md`](final-report.md) and [`docs/final-report.pdf`](final-report.pdf) (6 pages); LaTeX source [`docs/final-report.tex`](final-report.tex) |
