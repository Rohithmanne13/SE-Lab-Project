---
title: "Stage 4 review: final review and release"
type: review
status: distilled
tags: [review, stage-4]
created: 2026-11-28
author: Rudraraju Dhanush Varma
related: [SB-2, FR-1, FR-2, FR-3, FR-4, FR-5, SK-3, SK-4, SK-5, SE-5, PR-4, TQ-7, AI-3, "#67", "#69"]
---

# Stage 4 review: final review and release

Written under SB-2 at the end of Stage 4, the last stage. Each member adds their own points, signed with their name.

## What we delivered

- The demonstration runbook for the live review - FR-1 to FR-5 in Postman, the skills live, roles and timing - and the walkthrough of FR-2.6 from the note [[idempotency-key-header-draft]] through the [[srs-requirements]], ADR-0002, the code and the tests (SE-5). (Dhanush)
- The Stage 4 skill evaluations from the rehearsal runs, the traceability and plan for Stage 4, and release 1.0.0 - the final release of the SRS scope - with this note and the AI-session note [[ai-session-2026-11-28-stage-4-preparation]]. (Abhiram)

## What worked

- The Postman collection carries its own tests, so one rehearsal shows at once whether every request still answers as the runbook says. (Dhanush)
- Every note, ADR, test and traceability row names its requirement IDs, so the walkthrough of FR-2.6 found a trace at every stage without searching. (Dhanush)
- simulate-transfer and local-check start their own copy of the service with throwaway keys, so they run live on the demo laptop without any setup. (Abhiram)

## What did not work

- Postman sends one request at a time, so FR-3 has to be demonstrated from a terminal with two parallel cURL requests and by the acceptance tests, not in the client. (Dhanush)
- Our first demonstration order showed the concurrent transfers before the reversal; that would have turned a collection test red in front of the reviewers, so we moved FR-3 after FR-4 and FR-5. (Dhanush)
- On WSL, Postman on Windows cannot reach the service listening on 127.0.0.1 inside WSL in its default network mode; the runbook now checks this first and starts the service with LEDGER_HOST=0.0.0.0 there, which stays reachable only from the same laptop. (Abhiram)

## What we would change next time

- Keep a demonstration database outside the repository and start it fresh for every rehearsal, as the runbook now does. (Dhanush)
- Tag a release only after the CI run on the merge commit of `main` is green, as we did for 1.0.0. (Abhiram)
