---
title: "AI session 2026-12-04: mapping the course submissions to the repository"
type: ai-session
status: distilled
tags: [ai-session, submission, testing, design]
created: 2026-12-04
author: Manne Rohith Sai
related: [SE-2, SE-3, SE-5, SE-7, TQ-7, TQ-8, SK-0, SB-3, AI-1, AI-3, "#76"]
---

# AI session 2026-12-04: mapping the course submissions to the repository

Recorded under AI-3. Tool: Claude Code (model Claude Opus 5.5). Session run by Manne Rohith Sai; the pull request for #76 is reviewed and approved by another member before merge (AI-1).

## Goal

Check every item of the course briefs for Submission 2 (design) and Submission 3 (testing) against the released repository (`v1.0.0`), strictly within [[srs-requirements]], and close the gaps without changing code or the SRS.

## What worked

- Checking each path the briefs name against GitHub itself, not against memory: four of them differ from ours (`skills/brain/...`, `tests/`, `docs/testing.md`, `docs/defects.md`).
- Keeping our own baseline where it conflicts with a brief: SK-0 fixes `skills/<skill-name>/` ([[agent-skills-format]]), so the brain skills stay where they are and `skills/README.md` explains it instead of moving them.
- Writing each test case of `docs/testing.md` from the test's own code, and recording results from a fresh `mvn verify` run (166 tests, coverage gate met) and the local-check and simulate-transfer skills.
- Recording the two Stage 3 implementation choices that differ from ADR-0001 and ADR-0004 as ADR-0005, as our ADR rules ask, instead of editing the old decisions.
- Writing the final report from the repository's own records (commit history, review notes, logs) and the team's answers, then laying it out as a 6-page PDF; it ships in release 1.0.1 (#78).

## What failed or needed correction

- Maven could not build in the repository folder from this session: the WSL user of the session does not own the files on the Windows drive, so copying resources with their timestamps failed ("Operation not permitted"). The build and tests ran in a copy on the Linux file system instead.
- The local clone was eight commits behind `main` at the start; `git status` reported it up to date because it compares with the last fetch only. It was updated before any change.
- A first claim in the report draft overstated how reviews were done; it was corrected to what the review notes record.
- The authoring AI left three mismatches in the architecture diagrams; Suhith's review of PR #77 found them, and they were fixed before he approved.

## Human review

Rohith chose the identity for the session's commits; a member other than the author reviews the pull request (AI-1, PR-3).
