# Tests

The automated test suite of the project is in two places:

| Folder | Tests | What they cover | Run |
|---|---|---|---|
| `src/test/java/edu/iiitb/team007/ledger/` | 166 JUnit 5 tests in 42 classes | The service: unit, integration, system (FR-0 to FR-6 through real HTTP), negative, precision, security and contract tests | `sh ./mvnw -B verify` |
| `tests/` (this folder) | 65 Python `unittest` tests | The Agent Skills, the CI validators, the NFR helpers, the Postman collection and the Stage 4 demo documents | `python3 -m unittest discover -s tests -v` |

The Java tests live in `src/test/java/` because that is where Maven compiles and runs them (ADR-0001). They use an
isolated test database: every run creates fresh SQLite files in the system temporary folder and never touches the
real database (SRS TQ-5, NFR-SAFE-5).

| Kind (SRS) | Java packages and classes |
|---|---|
| Unit (TQ-1) | `domain`, `support`, `config`, `service/PostingServiceTest`, `api/PagingTest`, `inspection` |
| Integration (TQ-2) | `persistence`, `service/SystemAccountsTest`, `api/FaultInjectionTest`, `api/BusyApiTest` |
| System, FR-1 to FR-5 (TQ-3) | `api/*ApiTest`: Users, Wallets, Deposit, Transfer, Idempotency, Concurrency, Reversal, Transactions, Reconciliation, TamperDetection |
| Negative (TQ-4) | `TransferApiTest`, `IdempotencyApiTest`, `ConcurrencyApiTest`, `DepositApiTest`, `ReversalApiTest` |
| Precision (TQ-6) | `PrecisionApiTest`, `AmountLimitApiTest`, `inspection/MoneyTypesInspectionTest` |
| Security (TQ-SEC) | `SecurityApiTest`, `CrossCuttingApiTest`, `AccessLogTest`, `config/ApiKeysTest` |
| Contract (SE-7) | `OpenApiContractTest` |

Test plan, test cases and results: `docs/testing.md`.
