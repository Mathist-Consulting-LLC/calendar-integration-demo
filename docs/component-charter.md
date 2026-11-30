# Calendar demo component charter

**Owner:** Mathist Consulting maintainers. **Identity:**
`Mathist-Consulting-LLC/calendar-integration-demo`, package `calendar_demo`.
**Purpose:** explain a safe reconciliation flow with fictional local data.
This is a simulation, not the live scheduler or a reusable live-provider SDK.

The [requirements index](../requirements/README.md) links the authoritative
records, revisions, sources and acceptance tests. The initial charter covers all
nine CAL records at revision 1. Change the owning records before relying on a new
contract; this charter is a responsibility map, not a competing rule store.

| Boundary / owner in code | Input and output contract | Requirements / consumers / evidence |
| --- | --- | --- |
| `models.py`: normalization | Fictional source objects become validated `MappedEvent` values or controlled validation errors. Owns canonical IDs, required fields, managed-field list and timezone conversion. | CAL-IDENTITY, CAL-FIELDS, CAL-VALIDATION; planner/provider consume these values; mapping tests plus workflow denial tests. |
| `reconciliation.py`: pure planner | Source list plus destination snapshot become create/update/skip/review `PlanItem` values. Owns matching, ambiguity and review policy; no writes. | CAL-IDENTITY, CAL-IDEMPOTENCY, CAL-VALIDATION, CAL-CANCELLATION, CAL-AMBIGUITY, CAL-RECOVERY; workflow/report consumers; reconciliation and workflow contract tests. |
| `workflow.py`: application orchestration | Plan plus explicit action-type approvals become item outcomes and actual operation summaries. Owns approval enforcement, pre-write replanning and failure isolation. | CAL-APPROVAL, CAL-RECOVERY; CLI/report consumers; workflow contract tests and CLI replay tests. |
| `provider.py`: simulated mutation boundary | Mapped create/update items mutate only the supplied local state and produce an operation log. Rechecks identity and uncertainty; owns deterministic failure injection and uncertainty markers. | CAL-FIELDS, CAL-IDEMPOTENCY, CAL-APPROVAL, CAL-RECOVERY; workflow consumes exceptions and operations; provider checks plus persisted CLI replay tests. |
| `storage.py` and `cli.py`: local persistence / entry point | Fixture JSON and optional generated state become printed reports and, only on apply, generated state/report JSON. | CAL-OFFLINE, CAL-IDEMPOTENCY, CAL-RECOVERY; portfolio readers and repeat CLI invocations; storage guards and CLI contract tests. |

Exact criterion-to-test links are in the [generated guide](../requirements/guide.md).
The composed flow is CLI -> storage -> workflow -> mapper/planner -> simulated
provider -> saved state/report -> next CLI run. CLI tests exercise the actual
storage functions in temporary directories; planner tests alone cannot prove
persisted repeat-run or uncertainty behavior.

## Where rules belong

Keep behavioral authority in `requirements/catalog.json`, normalization in
`models.py`, reconciliation decisions in the planner, action approval in the
workflow, and mutation integrity checks at the provider boundary. Rechecking
identity/uncertainty at mutation time is intentional defense against stale plans,
not another policy authority. Storage owns file boundaries, not event policy.

Retain these internal modules: their responsibilities are testable and the whole
flow is small. Extracting packages, services or a generic provider framework
would add contracts without a current consumer. A real adapter requires separate
authorization, API/authentication contracts and isolated compatibility evidence.

## Dependencies, limits and stewardship

Python 3.11+ standard library is the runtime dependency. System IANA timezone
data has a documented bounded fallback in [design notes](design-notes.md).
Fixtures, examples, CLI users and portfolio copy are direct or indirect consumers
of the contracts; there is no verified external service consumer. Review those
surfaces when behavior or reports change.

State is local JSON, with an atomic replacement per file, not a transactional
state/report pair or concurrent-worker store. Uncertainty persists after a normal
save; no crash-between-write-and-save guarantee is claimed. Resolution is a
manual inspection of simulated state, never automatic marker clearing. There is
no scheduler, live provider, deployment, operational monitor or automatic watch
policy. Maintainers own decisions and recovery; this charter activates none.

Validation: run the two commands in the requirements index and the bounded
`python scripts/publication_audit.py`. Review evidence and omissions in
[workflow adoption](workflow-adoption.md) and the associated PR.
