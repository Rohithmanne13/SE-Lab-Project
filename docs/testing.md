# Testing

Entry point of our testing documentation (course Submission 3; SRS TQ-1 to TQ-8, TQ-SEC). Every test passed on
2026-12-04 at commit `630ac18` (release `v1.0.0`): 166 Java tests and 65 Python tests, with the coverage gate met.
The detail lives in `docs/testing/`; this page links it, lists the test cases and records the latest results.

| Document | Contents |
|---|---|
| [`testing/test-plan.md`](testing/test-plan.md) | Continuous testing and CI plan: test levels, isolation, tools, CI jobs, entry and exit criteria, Stage 3 results |
| [`testing/skill-evaluations.md`](testing/skill-evaluations.md) | Skill evaluation results of every stage (TQ-7) |
| [`testing/defect-log.md`](testing/defect-log.md) | Defect log with the regression test of each defect (TQ-8); index in [`defects.md`](defects.md) |
| [`testing/performance-results.md`](testing/performance-results.md) | Load and timing tests, NFR-PERF-1 to NFR-PERF-5 |
| [`testing/crash-test-results.md`](testing/crash-test-results.md) | Hard-kill crash tests, NFR-SAFE-3, NFR-SAFE-4, NFR-REL-2 |
| [`traceability.md`](traceability.md) | Requirement -> issue -> pull request -> test -> skill -> brain note (SE-5) |

## Where the tests are

| Folder | Tests | What they cover |
|---|---|---|
| `src/test/java/edu/iiitb/team007/ledger/` | 166 JUnit 5 tests in 42 classes | The service: unit, integration, system (FR-0 to FR-6 through real HTTP), negative, precision, security and contract tests |
| `tests/` | 65 Python `unittest` tests in 10 files | The Agent Skills, CI validators, NFR helpers, Postman collection and demo documents |

The Java tests sit in `src/test/java/`, the standard Maven location the build runs them from (ADR-0001); `tests/README.md`
explains the split. Every Java test runs against a fresh SQLite file in the system temporary folder, never the real
database (TQ-5, NFR-SAFE-5), and every system test ends with a reconciliation that must report `PASSED` (NFR-REL-1).

```bash
sh ./mvnw -B verify                       # lint, all Java tests, coverage gate, package
python3 -m unittest discover -s tests -v  # Python tests
```

## Execution results (2026-12-04)

The Java and Python suites and both skills ran on the code of commit `630ac18` (release `v1.0.0`); later commits change
documentation only.

| Run | Result |
|---|---|
| `sh ./mvnw -B verify` | PASS - 166 tests, 0 failures, 0 errors, 0 skipped; 0 Checkstyle violations |
| Line coverage, gate >= 80 % (NFR-MAINT-2) | PASS - service 96.4 % (323/335), domain 100 % (72/72), persistence 92.1 % (234/254); api 92.4 %, config 100 %, support 85.7 % |
| `python3 -m unittest discover -s tests` | PASS - 65 tests |
| `validate_brain.py`, `validate_skills.py`, `validate_adrs.py` | PASS - 31 vault files (29 notes, `index.md`, `log.md`), 5 skills, 5 ADRs |
| local-check skill (SK-4) | PASS 5/5 - build, tests, server, `GET /health` 200 with version 1.0.0, report |
| simulate-transfer skill (SK-5) | PASS 5/5 - balances 100000/0 -> 25000/75000, reconciliation PASSED |
| CI on `main` (four required jobs) | PASS - run of the merge commit of release 1.0.0 |

Machine: Linux (WSL2) x86_64, OpenJDK 21.0.13, Python 3.10.12.

## Test cases

One row per test case; the test column names the JUnit class and method in `src/test/java/edu/iiitb/team007/ledger/`.
All passed in the run above. Levels: S = system (HTTP), I = integration, U = unit.

### FR-1 Wallet initialisation

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-01 | FR-1.1 | S | `api/UsersApiTest.createsAUserWith201LocationAndAllFields` | `POST /users` with a name padded by spaces | 201, UUID v4 `user_id`, name trimmed, `Location`, RFC 3339 `created_at` |
| TC-02 | FR-1.2 | S | `api/UsersApiTest.duplicateEmailIgnoringCaseIs409` | second user with the same email in upper case | 409 `EMAIL_ALREADY_EXISTS` |
| TC-03 | FR-1.3 | S | `api/WalletsApiTest.createsAWalletAtBalanceZeroWithLocation` | `POST /users/{id}/wallets` `{"currency":"INR"}` | 201, `balance` 0 as a JSON integer, `Location` |
| TC-04 | FR-1.4 | S | `api/WalletsApiTest.oneWalletPerCurrencyButSeveralCurrenciesPerUser` | INR, USD, then INR again for one user | 201, 201, then 409 `WALLET_ALREADY_EXISTS` |
| TC-05 | FR-1.5 | S | `api/WalletsApiTest.systemFundingAccountsAreNeverVisibleToClients` | CLIENT reads the INR system wallet and its user | 404 on every read |
| TC-06 | FR-1.6 | S | `api/DepositApiTest.depositDebitsTheSystemAccountAndCreditsTheWallet` | ADMIN deposit of 50000 | 201 `DEPOSIT`: DEBIT on the hidden system account, CREDIT on the wallet, hash-chained; balance 50000 |
| TC-07 | FR-1.8 | U | `service/PostingServiceTest.unbalancedOrSingleEntryOrMixedCurrencyTransactionsAreRefusedAndNothingIsWritten` | unbalanced, single-entry and mixed-currency postings | refused, nothing written |
| TC-08 | FR-1.7 | U | `domain/MoneyAndLedgerMathTest.workedExampleOfTheSrsBalances` | SRS Appendix B: deposit 50000, transfer 12550 | both transactions balanced |

### FR-2 Idempotent transfers

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-09 | FR-2.2 | S | `api/TransferApiTest.transferMovesMoneyAndReturnsTheFullTransaction` | transfer 12550 from a wallet holding 50000 | 201 `TRANSFER`, DEBIT and CREDIT entries; balances 37450 and 12550 |
| TC-10 | FR-2.6 | S | `api/IdempotencyApiTest.replaysReturnTheByteIdenticalStoredResponseAndPostOnlyOnce` | the same transfer and key sent 6 times | 201 each time, `Idempotent-Replayed: true` on 5, byte-identical body, one record, balance changed once |
| TC-11 | FR-2.4 | S | `api/IdempotencyApiTest.keyOrderAndWhitespaceDoNotMakeADifferentRequest` | same key, body with reordered keys and extra whitespace | replayed, not a new posting |
| TC-12 | FR-2.7 | S | `api/IdempotencyApiTest.sameKeyWithADifferentBodyIs422AndChangesNothing` | same key, different amount or direction | 422 `IDEMPOTENCY_KEY_REUSED`, balances unchanged |
| TC-13 | FR-2.9 | S | `api/IdempotencyApiTest.keysAreUniqueAcrossAllIdempotentEndpoints` | a deposit key reused for a transfer and another deposit | 422 `IDEMPOTENCY_KEY_REUSED` |
| TC-14 | FR-2.8 | S | `api/IdempotencyApiTest.aFailedRequestStoresNoRecordSoTheSameKeyCanBeRetried` | transfer fails with insufficient funds, wallet funded, same key retried | no record after the failure; the retry posts (201, not a replay) |
| TC-15 | FR-2.3 | S | `api/TransferApiTest.headerChecksComeBeforeTheBody` | no key; key `bad`; `text/plain` body | 400 `IDEMPOTENCY_KEY_MISSING`, 400 `IDEMPOTENCY_KEY_INVALID`, 415 |
| TC-16 | FR-2.10 | S | `api/TransferApiTest.sameWalletCurrencyMismatchAndInsufficientFundsAre422AndChangeNothing` | same wallet; INR to USD wallet; wrong currency; 1001 from 1000 | 422 `SAME_WALLET_TRANSFER`, `CURRENCY_MISMATCH`, `INSUFFICIENT_FUNDS`; no entry written |
| TC-17 | FR-2.4 | U | `support/RequestFingerprintTest.fingerprintMatchesIndependentlyComputedVector` | fixed method, path and body | SHA-256 equal to a vector computed independently in Python |

### FR-3 Concurrent balance mutability

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-18 | FR-3.4 | S | `api/ConcurrencyApiTest.twentyConcurrentTransfersOfHundredFromThousandExactlyTenSucceed` | 20 simultaneous transfers of 100 from a wallet of 1000 | exactly 10 x 201 and 10 x 422 `INSUFFICIENT_FUNDS`, no 5xx, each under 10 s, final balance 0 |
| TC-19 | FR-3.5 | S | `api/ConcurrencyApiTest.twoConcurrentTransfersOfSixHundredFromThousandExactlyOneSucceeds` | 2 simultaneous transfers of 600 from 1000 | exactly one 201; source ends at 400 |
| TC-20 | FR-2.8 | S | `api/ConcurrencyApiTest.concurrentRequestsWithTheSameKeyPostAtMostOnce` | 10 simultaneous requests with one key | one posts, 9 replay the same body; balance changed once |
| TC-21 | FR-3.3 | S | `api/ConcurrencyApiTest.simultaneousCreditsAndDebitsOnOneWalletLoseNoUpdate` | 10 x 30 out of and 10 x 20 into one wallet at once | all 201; final balances exact (no lost update) |
| TC-22 | FR-3.6 | I | `api/BusyApiTest.transferWhileAnotherWriterHoldsTheLockIs503WithRetryAfter` | another connection holds `BEGIN IMMEDIATE` | after >= 4.9 s: 503 `SERVICE_BUSY`, `Retry-After: 1`, nothing stored; the same key then posts |

### FR-4 Immutable audit trail

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-23 | FR-4.5, FR-4.7 | S | `api/ReversalApiTest.reversingATransferPostsOppositeEntriesAndLeavesTheOriginalUnchanged` | ADMIN reverses a transfer of 300 | 201 `REVERSAL` with opposite entries; original unchanged, shows `reversed_by_transaction_id` |
| TC-24 | FR-4.6 | S | `api/ReversalApiTest.aTransactionIsReversedAtMostOnceAndAReversalIsNotReversible` | reverse twice; reverse the reversal | 409 `TRANSACTION_ALREADY_REVERSED`; 422 `TRANSACTION_NOT_REVERSIBLE` |
| TC-25 | FR-4.6 | S | `api/ReversalApiTest.aReversalThatWouldMakeAWalletNegativeIs422` | destination already spent 60 of 100 | 422 `INSUFFICIENT_FUNDS`; not marked reversed |
| TC-26 | FR-4.1 | S | `api/TransactionsApiTest.noOperationUpdatesOrDeletesTransactions` | `PUT`, `PATCH`, `DELETE` on a transaction with an ADMIN key | 405 each; transaction and balance unchanged |
| TC-27 | FR-4.2 | I | `persistence/SchemaConstraintsTest.ledgerEntriesCannotBeUpdatedOrDeleted` | raw SQL `UPDATE` and `DELETE` on `ledger_entries` | aborted by trigger: "ledger_entries is append-only" |
| TC-28 | FR-4.4 | U | `support/HashChainTest.entryHashMatchesIndependentlyComputedVector` | one fixed entry | `entry_hash` equal to an independently computed vector |

### FR-5 Ledger reconciliation

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-29 | FR-5.2-FR-5.6 | S | `api/ReconciliationApiTest.reportHasEveryRequiredFieldAndPasses` | a deposit and a transfer, then reconcile | 200 `PASSED`, counts equal the table counts, debits = credits per currency and in total |
| TC-30 | FR-5.7 | S | `api/ReconciliationApiTest.onlyAdminKeysMayReconcile` | CLIENT key; no key | 403 `FORBIDDEN`; 401 `UNAUTHENTICATED` |
| TC-31 | FR-5.1, NFR-REL-5 | S | `api/ReconciliationApiTest.reconciliationIsAConsistentSnapshotWhileTransfersContinue` | 15 reconciliations while 4 writers keep transferring | every report `PASSED`; transfers kept committing; total stays 20000 |
| TC-32 | FR-5.5 | S | `api/TamperDetectionApiTest.changingAnEntryAmountBreaksTheHashBalanceAndWalletChecks` | triggers dropped, one CREDIT amount raised by 1 | 200 `FAILED` with `ENTRY_HASH`, `TRANSACTION_BALANCED`, `WALLET_BALANCE`, `CURRENCY_BALANCED`, `LEDGER_BALANCED`; restored -> `PASSED` |
| TC-33 | FR-5.5 | S | `api/TamperDetectionApiTest.aDeletedEntryLeavesASequenceGap` | last entry's sequence moved by 10 | `SEQUENCE_GAP` and `ENTRY_HASH` |

### Integration: rollback on failure (TQ-2)

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-34 | TQ-2, NFR-SAFE-3 | I | `api/FaultInjectionTest.transferFailingAfterTheDebitEntryPersistsNothing` | fault injected after the DEBIT entry, before COMMIT | 500 `INTERNAL_ERROR`; no transaction, entry or idempotency record; balances unchanged; the same key then posts |
| TC-35 | TQ-2 | I | `persistence/TransactionRunnerTest.anExceptionRollsBackEverything` | exception inside a unit of work | every write rolled back |
| TC-36 | NFR-REL-5 | I | `persistence/TransactionRunnerTest.anOpenReaderDoesNotBlockTheWriter` | a read transaction stays open during a write | the write commits |

### Negative and precision (TQ-4, TQ-6)

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-37 | TQ-6 | S | `api/PrecisionApiTest.nonIntegerAmountsAreRejectedEverywhere` | amounts `10.5`, `1e3`, `"100"`, `true`, `0.1`, `-0.0`, `1.0E2` on deposits and transfers | 400 `VALIDATION_ERROR`; balances unchanged |
| TC-38 | TQ-6 | S | `api/PrecisionApiTest.thousandTransfersOfOneMinorUnitAreExact` | 1000 transfers of 1 | balances exactly 0 and 1000 |
| TC-39 | FR-2.10 | S | `api/TransferApiTest.invalidAmountsAre400` | `0`, `-5`, `null`, `9007199254740992` and others | 400 `VALIDATION_ERROR` on field `amount` |
| TC-40 | FR-1.9 | S | `api/UsersApiTest.malformedIdIs400AndUnknownIdIs404` | IDs `not-a-uuid`, `123`, an unknown UUID | 400 `INVALID_ID`, 400, 404 `USER_NOT_FOUND` |

### Security (TQ-SEC)

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-41 | FR-0.1 | S | `api/SecurityApiTest.everyEndpointExceptHealthNeedsAValidKey` | all 11 API operations without a key and with a wrong key | 401 `UNAUTHENTICATED`; `/health` 200 |
| TC-42 | SEC-4 | S | `api/SecurityApiTest.clientKeysGet403OnAdminEndpointsOnly` | CLIENT and ADMIN keys on every operation | 403 only for CLIENT on deposits, reversals, reconciliation |
| TC-43 | SEC-2 | S | `api/SecurityApiTest.negativeAmountsCannotInflateABalance` | transfers and a deposit of -500 | 400; no balance changes |
| TC-44 | SEC-3 | S | `api/SecurityApiTest.injectionAttemptsInIdentifiersAreRejectedAsMalformed` | SQL and path-traversal strings as wallet IDs | 400 or 404, no SQL or exception text; data intact |
| TC-45 | SEC-3 | S | `api/UsersApiTest.textIsStoredLiterallyNeverAsSql` | name `Robert'); DROP TABLE users;--` | stored and returned literally |
| TC-46 | FR-0.5 | S | `api/CrossCuttingApiTest.bodiesOver16KibAre413WithoutProcessing` | 16 KiB+ body, with and without `Content-Length` | 413 `PAYLOAD_TOO_LARGE` |
| TC-47 | SEC-6 | I | `api/FaultInjectionTest.internalErrorsRevealNoInternals` | an injected internal fault | 500 body without exception, SQL or table names |

### Product skill (SK-5)

| ID | Req. | Level | Test | Input / scenario | Expected result |
|---|---|---|---|---|---|
| TC-48 | SK-5 | S | `skills/simulate-transfer/scripts/simulate_transfer.py` (also run by CI) | setup, initial balances, idempotent transfer, 2 concurrent transfers, reconcile | 5/5 PASS, reconciliation `PASSED` |

The remaining tests (166 in total) cover the same requirements in more cases; `traceability.md` maps every requirement
to its test classes.

## Skill evaluation results (TQ-7)

Latest result of each skill; every run is recorded in [`testing/skill-evaluations.md`](testing/skill-evaluations.md).

| Skill | Latest evaluation | Result |
|---|---|---|
| simulate-transfer (SK-5) | 2026-12-04 run above; CI on every push | PASS 5/5, reconciliation PASSED |
| local-check (SK-4) | 2026-12-04 run above; all four members' machines (Stages 3 and 4) | PASS 5/5 |
| brain-query (SK-3) | `eval_query.py`, 15 fixed questions (Stage 4) | PASS 15/15 |
| brain-refine (SK-2) | `refine.py check` (Stage 4) | PASS - inbox empty, 0 broken links |
| brain-ingest (SK-1) | `check_note.py` E1-E7 on 13 Stage 1 notes; negative cases N1-N6 | PASS |
