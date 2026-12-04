# ADR-0005: One problem writer for all errors, and a hand-written OpenAPI contract

## Status

Accepted (2026-12-04). Records two implementation decisions taken in Stage 3 (#39, #42) that replace parts of earlier
ADRs: the use of Spring `ProblemDetail` in ADR-0004 decision 2 and in ADR-0001's "Error responses" row, and the
expectation of springdoc OpenAPI generation in ADR-0001's Consequences. Everything else in ADR-0001 and ADR-0004 stands.

## Context

- Every error must be the same RFC 9457 problem document - `type`, `title`, `status`, `detail`, `code`, `request_id`,
  and `errors` for validation - with nothing internal in it (SRS 3.3.4, FR-0.3, UI-3, SEC-6).
- The checks run in a fixed order and the first failing one decides the error (SRS 4.7.2, ADR-0004 decision 3). Three
  of them run in servlet filters before Spring MVC: `RequestIdFilter`, `PayloadSizeFilter` (413) and `ApiKeyFilter`
  (401/403). An `@RestControllerAdvice`, and the `ProblemDetail` handling built on it, only sees exceptions thrown
  inside Spring MVC, so it never sees a request a filter rejects.
- The API must be documented in OpenAPI 3.x, and that document is the API's source of truth for clients
  (CON-4, SE-7, UI-1). It must state rules a code scan cannot see: which operations need an ADMIN key, which need an
  `Idempotency-Key`, and every error code of SRS 3.3.4.

## Decision

1. **One writer for every error.** `api/ProblemWriter` builds every problem document as a map of exactly the SRS
   members and writes it as `application/problem+json`. The filters call it directly, and `ApiExceptionHandler` (the
   `@RestControllerAdvice`) calls it for everything thrown inside Spring MVC, so no error leaves in another format.
   `ErrorCode` still holds each code's status and title, and its `type` URI points into `docs/design/error-codes.md`
   (ADR-0004 decisions 1 and 6 unchanged). Responses outside the SRS error conditions (unknown path 404, method 405,
   `Accept` 406) use `type` `about:blank` with the HTTP status phrase as `title`, as RFC 9457 defines.
2. **A hand-written contract.** `docs/api/openapi.yaml` (OpenAPI 3.1.0) is written and reviewed by hand, not generated
   from the code. The build copies it into the jar; `GET /openapi.yaml` serves it and `GET /docs` renders it with
   Swagger UI from the `org.webjars:swagger-ui` jar, pinned at 5.34.1 (SEC-9). `OpenApiContractTest` fails the build
   when the file and the code disagree on operations, request fields, response fields, error codes, ADMIN-only
   operations or `Idempotency-Key` headers.

## Alternatives considered

- **Spring `ProblemDetail` from the controller advice, plus separate error code in each filter** - two code paths
  that build the same document, which can drift apart; the filters would still need their own writer.
- **springdoc-openapi generating the document from the controllers** - the contract would follow the code instead
  of the code being checked against the contract; the role and idempotency rules and every error response would need
  annotations on every controller; and it adds a dependency whose version must be pinned and kept compatible with
  Spring Boot.

## Consequences

- Every system test checks the error format through one helper (`assertProblem`: code, status, type, title, detail,
  `request_id` equal to `X-Request-ID`, no stack trace, SQL or file path), whichever layer rejected the request.
- Every API change must update `docs/api/openapi.yaml` in the same pull request, or `OpenApiContractTest` fails
  (`AGENTS.md`). The price is hand work; the gain is a contract that reviewers read and that cannot drift unnoticed.
- Swagger UI is a static page and a pinned jar; the service has no OpenAPI library at runtime.

## Sources

- [[rfc-9457-problem-details]] - the members of a problem document, `about:blank` with the status phrase as title, no
  stack dumps in errors.
- [[openapi-specification-3-1]] - an OpenAPI document describes an HTTP API for humans and tools without access to its
  source code; it may be written as YAML.
- [[srs-requirements]] - SRS 3.3.4, 4.7.2, FR-0.3, CON-4, SE-7, UI-1, UI-3, SEC-6, SEC-9.
