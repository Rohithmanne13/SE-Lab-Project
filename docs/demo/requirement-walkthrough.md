# Requirement walkthrough: FR-2.6 idempotent replay

Stage 4 deliverable "walkthrough of one requirement from brain note to ADR, code and test" (SRS 6.8; SDLC document
section 7). We follow **FR-2.6** because it is the core promise of the product - a retried network request never
charges twice - and every stage of our process left a trace of it. Each step names the file to open; the commands
show it live from the repository root.

## 1. The requirement (SRS, Stage 1)

> **FR-2.6** A request with an already recorded key and identical fingerprint shall create no ledger entry and shall
> return the stored response (same status and body) with Idempotent-Replayed: true, however many times it is
> repeated.

Related: FR-2.3 (key required), FR-2.4 (fingerprint), FR-2.5 (record in the same transaction), FR-2.7 (same key,
different body -> 422), FR-2.8 (failures store nothing; concurrent duplicates post once), CI-4 (the header),
NFR-REL-4 (byte-identical body), BR-9. Open `brain/projects/financial-ledger/srs-requirements.md`, heading `FR-2.6` -
the verbatim statement that every note, ADR and test links to.

## 2. The research note (second brain, Stage 1)

`brain/resources/http-api/idempotency-key-header-draft.md` - added with the brain-ingest skill from the IETF draft
"The Idempotency-Key HTTP Header Field" and distilled with brain-refine. Its key points give the idea we built on: the
key is a client-generated unique value; a duplicate retried after completion gets a response consistent with the
completed request; a key reused with a different payload is rejected with 422; a fingerprint of the payload may be
stored with the key. brain-query finds it:

```bash
python3 skills/brain-query/scripts/query.py search "Idempotency-Key reused with a different payload" --top 3
```

## 3. The decision (ADR, Stage 2)

`docs/adr/0002-transactions-concurrency-idempotency.md` - cites `[[idempotency-key-header-draft]]` and
`[[sqlite-transactions]]` in its Sources (SB-3). The decisions that implement FR-2.6:

- decision 3 - the order inside the one write transaction: look the key up first; same fingerprint -> return the
  stored status and body with no writes; otherwise post the entries and store the record before COMMIT;
- decision 5 - concurrent requests with one key are serialised by `BEGIN IMMEDIATE`, so the second always sees the
  committed record and gets the replay; we deliberately do not answer 409 as the draft suggests (and say why);
- decision 6 - the fingerprint: SHA-256 of `METHOD + "\n" + path + "\n" + canonical body` (keys sorted, no
  whitespace).

## 4. The design (Stage 2)

`docs/design/behaviour.md` section 3, the sequence diagram "Idempotent, concurrency-safe transfer": the branch
"K recorded, same fingerprint -> stored status + body, ROLLBACK, same 201 body + Idempotent-Replayed: true".
`docs/design/data-model.md`: the table `idempotency_records` (key as primary key, `request_hash`, `transaction_id`,
`response_status`, `response_body`) - created by `src/main/resources/db/migration/V1__schema.sql`, lines 51-58.

## 5. The code (Stage 3)

| Where | What it does |
|---|---|
| `src/main/java/edu/iiitb/team007/ledger/api/TransferController.java`, lines 31-36 | requires the `Idempotency-Key` header (FR-2.3) and computes the fingerprint from the parsed body (FR-2.4) before any database work |
| `src/main/java/edu/iiitb/team007/ledger/service/IdempotencyService.java`, line 46 | `fingerprint(...)` - SHA-256 of method, path and canonical JSON (`support/RequestFingerprint`, `support/CanonicalJson`) |
| same file, lines 53-62 | `execute(...)` - inside one `inWriteTransaction`: `records.find(key)`; a different fingerprint throws `IDEMPOTENCY_KEY_REUSED` (FR-2.7); the same fingerprint returns the **stored** status and body with `replayed = true` and writes nothing (FR-2.6) |
| same file, lines 64-68 | a new key: post the transaction, serialise the response once, store key + fingerprint + transaction + status + exact body in the same transaction (FR-2.5) |
| `src/main/java/edu/iiitb/team007/ledger/api/MoneyResponses.java`, lines 16-29 | sends the stored body byte for byte and adds `Idempotent-Replayed: true` on a replay (CI-4, NFR-REL-4) |

```bash
sed -n 46,70p src/main/java/edu/iiitb/team007/ledger/service/IdempotencyService.java
sed -n 14,31p src/main/java/edu/iiitb/team007/ledger/api/MoneyResponses.java
```

## 6. The tests (Stage 3)

| Test | Proves |
|---|---|
| `api/IdempotencyApiTest.replaysReturnTheByteIdenticalStoredResponseAndPostOnlyOnce` | five replays: 201, `Idempotent-Replayed: true`, identical body and `Location`; the balance changed once; one record (FR-2.6, NFR-REL-4) |
| `api/IdempotencyApiTest.sameKeyWithADifferentBodyIs422AndChangesNothing` | FR-2.7 |
| `api/IdempotencyApiTest.aFailedRequestStoresNoRecordSoTheSameKeyCanBeRetried` | FR-2.8 |
| `api/ConcurrencyApiTest.concurrentRequestsWithTheSameKeyPostAtMostOnce` | ten simultaneous identical requests: one posts, nine replay, one body (FR-2.8) |
| `support/RequestFingerprintTest.fingerprintMatchesIndependentlyComputedVector` | the fingerprint against a vector computed with Python (FR-2.4, TQ-1) |
| `api/FaultInjectionTest.transferFailingAfterTheDebitEntryPersistsNothing` | a fault before COMMIT leaves no record, so the same key works afterwards (FR-2.5, TQ-2) |

Run them live (about 1 minute):

```bash
sh ./mvnw -B -q test -Dtest='IdempotencyApiTest,ConcurrencyApiTest,RequestFingerprintTest' && echo "TESTS PASS"
```

The same tests run in CI on every push and pull request (job "build, lint, test").

## 7. The skill, the client and the evidence (Stages 3 and 4)

- simulate-transfer step 3 "idempotent" (`skills/simulate-transfer/scripts/simulate_transfer.py`, `step_idempotent`)
  sends a transfer twice with one key and checks the replay header, the identical body and that the balances changed
  once (SK-5).
- The Postman request "Retry the same transfer (same Idempotency-Key)" shows it in the client (UI-2).
- `docs/traceability.md`, row "FR-2.1 - FR-2.10": issue #40, the tests above, skill simulate-transfer (3), brain note
  `idempotency-key-header-draft` (SE-5); the work was delivered by the pull request that closed issue #40.
