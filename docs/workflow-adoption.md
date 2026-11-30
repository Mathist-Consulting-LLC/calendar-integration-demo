# Workflow adoption for this portfolio demo

This change applies the maintainer's current personal engineering practices to a
small public simulation. It does not distribute private workflow instructions or
claim use of a customer Kit. The public structure reference is acknowledged in
the [requirements index](../requirements/README.md); this repo owns its rules.

## Baseline and adoption

The inventory at `9c3f1534f30915a38dc1f757ea973ff596d5060b` covered README,
design notes, all three fictional scenarios, six implementation modules plus
entry points, 31 tests, publication audit and CI. Identity, idempotency, validation,
cancellation review, ambiguity and uncertainty behavior already existed. Missing
pieces were the indexed catalog, component ownership map and explicit acceptance
trace. Runtime code, fixtures, existing tests and MIT license remain unchanged.

| Practice | Demo adoption and evidence |
| --- | --- |
| Durable requirements | Nine stable CAL records, revisioned sources, fourteen acceptance criteria, exact test mapping and generated reader guide. New documentation obligations are tracked in issue #3; existing behavior is preserved. |
| Component ownership | Charter traces normalization, planning, approvals, simulated mutation and persistence to consumers and composed-flow tests. No architecture refactor. |
| Adverse-case acceptance | Added assertions that canceled, invalid, ambiguous and unapproved records never call the provider, plus pre-write recheck, managed-field preservation and failure-isolation coverage. |
| Recovery and repeat runs | Added actual CLI/storage save/reload checks, including one uncertain accepted write followed by review and zero replay operations. Networking is forbidden in those tests. |
| Reviewable changes | Issue-backed branch/PR; exact baseline/final revision, clean-checkout results and independent review recorded in the PR. A checked-in test map alone is not passing evidence. |
| Offline checks | Standard-library tests and requirements navigation/trace checks run in CI on Python 3.11–3.13; no private checkout, credentials or package installation is required to run them locally. |
| Public disclosure | Bounded tracked-file audit plus review of changed content, reachable history, fixtures and attribution. Pattern scans are supporting evidence, not a privacy guarantee. |

## Intentionally outside this demo

- Production provider acceptance, deployed-cycle observation, backups, databases,
  authentication, webhooks, retries and scheduling: there is no deployed service
  or live provider. Local simulation evidence cannot establish those claims.
- Concurrent workers, crash recovery across external writes, transactional
  state/report storage and automated uncertainty resolution: the existing design
  has no such guarantees. Uncertain writes remain manual review items.
- Always-on monitors, specialist fleets, orchestration infrastructure and separate
  packages per component: no present consumer or operational need justifies them.
- ML execution: there is no predictive decision or representative dataset here.
  Deterministic tests are the appropriate evidence; synthetic fixtures would not
  establish business efficacy.
- Private task manifests, usage/account readings and personal workflow sources:
  kept outside public Git. The public checker intentionally checks navigation and
  trace integrity only; broader baseline/evidence review belongs to the task's
  independent review, not a claim that this small checker proves authorization.

The PR is the observed validation/review record. Branch protection configuration,
production readiness and persistent adoption on other projects or machines are
not established by this change. No merge or deployment is part of this task.
