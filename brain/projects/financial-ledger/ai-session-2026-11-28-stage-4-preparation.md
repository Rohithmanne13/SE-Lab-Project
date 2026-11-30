---
title: "AI session 2026-11-28: preparing the Stage 4 deliverables"
type: ai-session
status: distilled
tags: [ai-session, stage-4, review, release]
created: 2026-11-28
author: Abhiram P B S
related: [FR-1, FR-2, FR-3, FR-4, FR-5, SK-3, SK-4, SK-5, SE-5, PR-4, TQ-7, SB-2, AI-1, AI-2, AI-3, "#66", "#69"]
---

# AI session 2026-11-28: preparing the Stage 4 deliverables

Recorded under AI-3. Tool: Claude Code (model Claude Opus 5.5). The session was run by Manne Rohith Sai to prepare the hand-off; the work was then committed and pushed in pull requests by Rudraraju Dhanush Varma and Abhiram P B S, each reviewed by the other (AI-1).

## Goal

Prepare every Stage 4 deliverable of [[sdlc-and-workflow]] strictly within [[srs-requirements]]: the plan for the live demonstration of FR-1 to FR-5 in a client, the live runs of simulate-transfer, local-check and brain-query, the walkthrough of one requirement from brain note to ADR, code and test, the Stage 4 evaluations and review note, and the final release 1.0.0 - split equally between Dhanush and Abhiram.

## What worked

- Running the whole demonstration in the runbook's order against the real service before writing it down: every request, every collection test and both reconciliations behaved as written.
- Testing the connection from Postman on Windows to the service inside WSL on a team laptop, which showed that 127.0.0.1 inside WSL is not reachable from Windows in WSL's default network mode.
- A test (`tests/test_demo_docs.py`) that keeps the runbook and the walkthrough consistent with the collection, the files, the line numbers and the test names they quote.
- Checking every new file against the generic API-key rule of the secret scanner before the pull requests, after that rule had flagged example keys in Stage 3.

## What failed or needed correction

- The first demonstration order would have turned a collection test red (concurrent transfers before the ledger-entries request); the order was changed.
- The first runbook named two requests as "Create user Alice / Bob"; the new test caught it, and every request is now named exactly as in Postman.
- A clean-up command that searched for the service by its command line also matched the shell running it and stopped that shell; processes are now stopped by their process ID.

## Human review

Each pull request is reviewed and approved by a member other than its author before merge (AI-1, PR-3); every member must be able to explain the merged work (AI-2).
