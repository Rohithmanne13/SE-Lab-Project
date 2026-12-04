# Stage 4 review - demonstration runbook

The plan for the live Stage 4 review (SRS 6.8; SDLC document section 7): a live demonstration of FR-1 to FR-5 in a
client, simulate-transfer end to end, local-check live, brain-query live, a walkthrough of one requirement from brain
note to ADR, code and test, and the final release tag. Presenters: Rudraraju Dhanush Varma and Abhiram P B S.
Time: about 25 minutes plus questions. Every member must be able to explain any part (AI-2).

## 1. Agenda and roles

| # | Part | Requirements | Presenter | Minutes |
|---|---|---|---|---|
| 1 | The problem, the product, the repository (README, `docs/`, `brain/`, `skills/`) | SRS 1.4 | Dhanush | 2 |
| 2 | FR-1 wallet initialisation and FR-2 idempotent transfers, in Postman (section 4) | FR-1, FR-2 | Dhanush | 5 |
| 3 | FR-4 immutable audit trail and reversal, FR-5 reconciliation, in Postman (section 5) | FR-4, FR-5 | Abhiram | 4 |
| 4 | FR-3 concurrent transfers, then reconciliation again (section 6) | FR-3, FR-5 | Dhanush | 3 |
| 5 | brain-query live (section 7) | SK-3 | Dhanush | 2 |
| 6 | Walkthrough of FR-2.6 from brain note to ADR, code and test (section 8, `requirement-walkthrough.md`) | SE-5 | Abhiram | 4 |
| 7 | simulate-transfer end to end and local-check live (section 9) | SK-5, SK-4 | Abhiram | 3 |
| 8 | Final releases v1.0.0 and v1.0.1, CI history, defect log, traceability (section 10) | PR-4, PR-5, TQ-8, SE-5 | Dhanush | 2 |

Dhanush presents 12 minutes, Abhiram 11. Use one demo laptop for everything (switching laptops costs time). The other laptop stays ready as a backup.

## 2. Before the review (day before, about 30 minutes)

1. `git checkout main && git pull` - the demo uses the released `main` (tag `v1.0.1` or later).
2. Build once, so the review does not wait for Maven: `sh ./mvnw -B -q -DskipTests package`.
3. Install the client: Postman desktop (<https://www.postman.com/downloads/>, free account) - or Bruno
   (<https://www.usebruno.com/>, no account), which imports the same collection (UI-2).
4. Import `docs/api/financial-ledger.postman_collection.json` (Postman: **Import** -> select the file).
5. Rehearse sections 3 to 7 once, completely, on the demo laptop.

## 3. Start the service (about 2 minutes)

The service reads its API keys from the environment (FR-0.1, SEC-5). Create throwaway keys and a fresh demo
database outside the repository, in a terminal in the project folder:

```bash
mkdir -p ~/ledger-demo && rm -f ~/ledger-demo/ledger.db*
( umask 077
  echo "export LEDGER_CLIENT_KEYS=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
  echo "export LEDGER_ADMIN_KEYS=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
  echo 'export LEDGER_DB_PATH="$HOME/ledger-demo/ledger.db"' ) > ~/ledger-demo/demo.env
. ~/ledger-demo/demo.env
java -jar target/financial-ledger-api.jar
```

Keep this terminal open (the JSON log lines of every request appear here - NFR-OBS-1). In a **second** terminal:

```bash
. ~/ledger-demo/demo.env
curl -s http://127.0.0.1:8000/health
echo "clientKey: $LEDGER_CLIENT_KEYS"; echo "adminKey: $LEDGER_ADMIN_KEYS"
```

`/health` answers `{"status":"ok","database":"ok","version":"1.0.1"}`. In Postman open the collection, tab
**Variables**, and paste the two keys into the **Current value** column of `clientKey` and `adminKey` - never into
"Initial value", which Postman may sync, and never into the repository (CON-9).

**WSL only.** Postman runs on Windows, the service inside WSL. Check from Windows PowerShell:
`curl.exe http://localhost:8000/health`. If that fails, stop the service (Ctrl+C) and start it with
`LEDGER_HOST=0.0.0.0 java -jar target/financial-ledger-api.jar`: with WSL's default network mode the address is
reachable only from this laptop. Never use `0.0.0.0` on a shared network (CI-1).

Optional: <http://127.0.0.1:8000/docs> shows the API in Swagger UI (UI-1).

## 4. FR-1 and FR-2 in Postman (Dhanush)

Send the requests of folder **1 Demo flow** in order, one by one, up to "Get Alice's wallet (balance)", and show each
response. Say what it proves:

| Request | Expected | Shows |
|---|---|---|
| Health check | 200 `status ok` | FR-6.4, no key needed |
| Create user Alice, then Create user Bob | 201, `Location`, `user_id` | FR-1.1 |
| Get user Alice | 200, the user | FR-6.1 |
| Create INR wallet for Alice, then Create INR wallet for Bob | 201, `balance 0` | FR-1.3, a wallet starts at zero |
| List Alice's wallets | 200 | FR-6.1 |
| Deposit 50000 to Alice (ADMIN) | 201 `DEPOSIT`, DEBIT entry with `wallet_id null` (system funding account), CREDIT on Alice | FR-1.5, FR-1.6, double entry |
| Transfer 12550 from Alice to Bob | 201 `TRANSFER`, two entries, hash-chained (`prev_hash` = previous `entry_hash`) | FR-2.2, FR-4.4 |
| Retry the same transfer (same Idempotency-Key) | 201, header `Idempotent-Replayed: true`, same `transaction_id` | FR-2.6 - no double charge |
| Get Alice's wallet (balance) | 200 `balance 37450` | the money moved once: 50000 - 12550 |

Then folder **2 Error examples**: "Same Idempotency-Key, different body" (422 `IDEMPOTENCY_KEY_REUSED`, FR-2.7),
"Insufficient funds" (422, FR-2.10), "Fractional amount" (400 `VALIDATION_ERROR` - amounts are integers of minor
units, TQ-6), "Missing Idempotency-Key" (400, FR-2.3), "No API key" (401) and "CLIENT key on reconciliation" (403).
Every error is an RFC 9457 problem document with a stable `code` and the `request_id` (UI-3).

## 5. FR-4 and FR-5 in Postman (Abhiram)

Continue folder **1 Demo flow**:

| Request | Expected | Shows |
|---|---|---|
| Alice's ledger entries | 200, entries in ascending `sequence`, `total_count 2` | FR-6.2, FR-4.3 |
| Get the transfer transaction | 200 with all entries | FR-6.3 |
| Reverse the transfer (ADMIN) | 201 `REVERSAL`, `reverses_transaction_id` = the transfer, opposite entries | FR-4.5 |
| Get the transfer transaction (send it again) | `reversed_by_transaction_id` set; the original entries unchanged | FR-4.7 |
| Reconciliation (ADMIN) | 200 `status PASSED`, totals per currency, `discrepancies []` | FR-5.2-FR-5.6 |

Also show: sending "Reverse the transfer" again (a new key is made each time) -> 409 `TRANSACTION_ALREADY_REVERSED`
(FR-4.6); its Postman test turns red because it expects 201 - that is the point. There is no update or delete (FR-4.1) - in the second terminal:

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X DELETE -H "X-API-Key: $LEDGER_ADMIN_KEYS" \
  http://127.0.0.1:8000/api/v1/transactions/<the transfer's transaction_id>
```

prints `405`. Tamper evidence (FR-4.4, FR-5.5): the test `TamperDetectionApiTest` changes rows with the append-only
triggers dropped, and the report turns FAILED with the matching discrepancy; show the test file.

## 6. FR-3 concurrent transfers (Dhanush)

Postman sends one request at a time, so concurrency is shown from the second terminal. After the reversal Alice holds
50000 again; two transfers of 30000 fire at the same moment and exactly one can succeed (FR-3.3, FR-3.5):

```bash
. ~/ledger-demo/demo.env
ALICE=<Alice's wallet_id from Postman>; BOB=<Bob's wallet_id>
for i in 1 2; do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:8000/api/v1/transfers \
    -H "X-API-Key: $LEDGER_CLIENT_KEYS" -H "Content-Type: application/json" \
    -H "Idempotency-Key: $(python3 -c 'import uuid; print(uuid.uuid4())')" \
    -d "{\"source_wallet_id\":\"$ALICE\",\"destination_wallet_id\":\"$BOB\",\"amount\":30000,\"currency\":\"INR\"}" &
done; wait
```

One line prints `201`, the other `422`. Send "Reconciliation (ADMIN)" in Postman again: still `PASSED`. The acceptance
tests prove the same on every CI run: `ConcurrencyApiTest` - 20 x 100 from 1000 gives exactly 10 x 201 and 10 x 422
(FR-3.4); 2 x 600 from 1000 gives one success (FR-3.5). Say why: every transfer runs in one `BEGIN IMMEDIATE`
transaction, so writers execute one at a time (ADR-0002).

## 7. brain-query live (Dhanush)

```bash
python3 skills/brain-query/scripts/query.py search "Which status code is returned when an Idempotency-Key is reused with a different payload" --top 3
```

The top results include `srs-requirements` and `idempotency-key-header-draft`; read the cited passages (422, FR-2.7)
and point out that the skill answers only from the vault and cites every note it uses (SK-3).

## 8. Requirement walkthrough (Abhiram)

Follow `docs/demo/requirement-walkthrough.md`: FR-2.6 from the brain note to the SRS, the ADR, the design, the code,
the tests, the skill and the traceability matrix.

## 9. simulate-transfer and local-check live (Abhiram)

Stop the demo service first (Ctrl+C in its terminal) - both skills start their own copy on a throwaway database:

```bash
python3 skills/simulate-transfer/scripts/simulate_transfer.py
python3 skills/local-check/scripts/local_check.py
```

simulate-transfer prints five PASS lines (setup, initial, idempotent, concurrent, reconcile), the initial and final
balances (100000/0 -> 25000/75000) and `reconciliation: PASSED` (SK-5). local-check prints `PASS: 5/5 steps` (SK-4);
it runs the whole build and test suite (a few minutes), so start it first and run simulate-transfer in a second
terminal while it works.

## 10. Release and process (Dhanush)

On GitHub show: the releases **v1.0.0** (Stage 4) and **v1.0.1** (the final report `docs/Team007_Report.pdf` and the
submission map `docs/submissions.md`) and `CHANGELOG.md`; the Actions tab (every pull request green on the four
required checks, PR-5); `docs/testing/defect-log.md` (defects with issues and regression tests, TQ-8);
`docs/testing/test-plan.md` (results); `docs/traceability.md` (SE-5); the review notes of all four stages in
`brain/projects/financial-ledger/` (SB-2).

## 11. If something goes wrong

- Postman cannot connect: check section 3 (WSL) or use `docs/user-guide.md`, which shows every step with cURL.
- A request answers 401: the key in Postman's **Current value** differs from `~/ledger-demo/demo.env` - paste it again.
- The demo database is in a confusing state: stop the service and run section 3 again (it starts a fresh database).
- After the review: stop the service and delete the demo folder: `rm -rf ~/ledger-demo`.
