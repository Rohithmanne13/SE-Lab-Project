# Defects

Index of every significant defect we found, each with its GitHub Issue (label
[`bug`](https://github.com/Rohithmanne13/SE-Lab-Project/issues?q=label%3Abug)) and the regression test that failed
before the fix and passes after it (SRS TQ-8). All eight are closed. Full descriptions of the product defects, with
how each was found and fixed: [`testing/defect-log.md`](testing/defect-log.md); the three tooling defects of Stage 1 are
described in [`testing/skill-evaluations.md`](testing/skill-evaluations.md) (Stage 1 section).

## Product defects (Stage 3)

| # | Defect | Issue | Regression test |
|---|---|---|---|
| D1 | The service did not start: a strict-JSON setting had the right name but the wrong type for the Jackson builder | [#48](https://github.com/Rohithmanne13/SE-Lab-Project/issues/48) | every system test starts the service; `UsersApiTest.unknownFieldsInvalidJsonAndNonObjectsAreRejected` (duplicate key rejected) |
| D2 | local-check could not start the service once API keys became mandatory | [#49](https://github.com/Rohithmanne13/SE-Lab-Project/issues/49) | `tests/test_local_check.py` `ServerEnvTest` |
| D3 | Tests meant to use their own database used the shared one; the amount-limit test broke five unrelated tests | [#50](https://github.com/Rohithmanne13/SE-Lab-Project/issues/50) | `AmountLimitApiTest` and `FaultInjectionTest` `usesItsOwnDatabaseNotTheSharedOne` |
| D4 | Test databases were created inside the repository, i.e. on the Windows drive in WSL clones | [#51](https://github.com/Rohithmanne13/SE-Lab-Project/issues/51) | `TestDatabaseTest.databasesLiveInTheSystemTemporaryFolderNotInTheRepository` |
| D5 | `POST /transfers` p95 of 241.6 ms, close to the 250 ms limit, because every request opened a new SQLite connection | [#52](https://github.com/Rohithmanne13/SE-Lab-Project/issues/52) | `scripts/nfr/load_test.py`; `SqliteConnectionSettingsTest.everyPooledConnectionCarriesTheSettings` |

## Tooling defects (Stage 1)

| Defect | Issue | Regression test |
|---|---|---|
| `ingest.py` treated link examples inside inline code as real links | [#10](https://github.com/Rohithmanne13/SE-Lab-Project/issues/10) | `tests/test_brain_tools.py` `test_links_inside_inline_code_are_not_treated_as_links` |
| An escaped `\|` inside a table wikilink was read as part of the heading | [#11](https://github.com/Rohithmanne13/SE-Lab-Project/issues/11) | `tests/test_brain_tools.py` `test_escaped_pipe_in_table_link` |
| Issue and PR references in note front matter were unquoted, so YAML read them as comments | [#19](https://github.com/Rohithmanne13/SE-Lab-Project/issues/19) | `tests/test_brain_tools.py` `test_issue_and_pr_references_are_quoted_in_front_matter` |

Process for a new defect: `testing/test-plan.md` section 6.
