---
title: "Stage 4 review: final review and release"
type: review
status: distilled
tags: [review, stage-4]
created: 2026-11-28
author: Rudraraju Dhanush Varma
related: [SB-2, FR-1, FR-2, FR-3, FR-4, FR-5, SK-3, SK-4, SK-5, SE-5, PR-4, "#67", "#69"]
---

# Stage 4 review: final review and release

Written under SB-2 at the end of Stage 4, the last stage. Each member adds their own points, signed with their name.

## What we delivered

- The demonstration runbook for the live review - FR-1 to FR-5 in Postman, the skills live, roles and timing - and the walkthrough of FR-2.6 from the note [[idempotency-key-header-draft]] through the [[srs-requirements]], ADR-0002, the code and the tests (SE-5). (Dhanush)

## What worked

- The Postman collection carries its own tests, so one rehearsal shows at once whether every request still answers as the runbook says. (Dhanush)
- Every note, ADR, test and traceability row names its requirement IDs, so the walkthrough of FR-2.6 found a trace at every stage without searching. (Dhanush)

## What did not work

- Postman sends one request at a time, so FR-3 has to be demonstrated from a terminal with two parallel cURL requests and by the acceptance tests, not in the client. (Dhanush)
- Our first demonstration order showed the concurrent transfers before the reversal; that would have turned a collection test red in front of the reviewers, so we moved FR-3 after FR-4 and FR-5. (Dhanush)

## What we would change next time

- Keep a demonstration database outside the repository and start it fresh for every rehearsal, as the runbook now does. (Dhanush)
