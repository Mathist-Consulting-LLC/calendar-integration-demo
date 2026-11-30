# Requirements index

This demo's [catalog.json](catalog.json) is the authoritative behavior catalog.
It owns stable IDs, revisions, statements, plain-language explanations, examples,
owners, sources and acceptance criteria. One file is appropriate because this is
one small reconciliation flow. The catalog format is version 2; each initial
record is revision 1. These versions do not change the package version.

| Record | Reader entry point |
| --- | --- |
| CAL-IDENTITY | [Identity](guide.md#cal-identity) |
| CAL-IDEMPOTENCY | [Repeat runs](guide.md#cal-idempotency) |
| CAL-FIELDS | [Field ownership](guide.md#cal-fields) |
| CAL-VALIDATION | [Validation and timezones](guide.md#cal-validation) |
| CAL-CANCELLATION | [Cancellation review](guide.md#cal-cancellation) |
| CAL-AMBIGUITY | [Ambiguous or invalid identity](guide.md#cal-ambiguity) |
| CAL-APPROVAL | [Approval and pre-write checks](guide.md#cal-approval) |
| CAL-RECOVERY | [Failures and uncertain writes](guide.md#cal-recovery) |
| CAL-OFFLINE | [Simulation and local storage](guide.md#cal-offline) |

[guide.md](guide.md) is generated from the catalog and
[test-map.json](test-map.json); do not edit it by hand. Test references are exact
unittest IDs. They describe coverage, not a recorded passing execution. Run both:

```sh
python -m unittest discover -s tests -v
python scripts/check_requirements.py
```

After an authorized catalog edit, regenerate the guide with
`python scripts/check_requirements.py --write-guide`. CI checks drift, unique IDs,
nonempty metadata, criteria coverage and discoverable tests. This bounded checker
does not prove authority, semantic correctness, preservation against a historical
baseline, or that a mapped test asserts everything in a criterion. Review those
against the original baseline and run the tests; retain exact revision evidence
in the issue/PR. It is not a general JSON Schema validator.

## Authority and changes

[Issue #3](https://github.com/Mathist-Consulting-LLC/calendar-integration-demo/issues/3)
records the maintainer's direction to formalize existing behavior. Each record
links the demo's original README/design notes at commit
`9c3f1534f30915a38dc1f757ea973ff596d5060b`. That baseline had no structured catalog;
the original source/tests remain the preservation baseline. Acceptance on
2026-11-30 records this documentation decision, not the date the behavior was
first implemented or a claim that this PR has merged.

Before a behavior change, reconcile the authorized decision, owning record and
regression expectation. Keep IDs and acceptance IDs stable; never reuse them for
a different meaning. Advance normative revisions with a change entry containing
previous revision, canonical record SHA-256, source, reason and impact. Retain
superseded/retired records and link successors; do not delete accepted history.
Editorial explanations must not silently change the contract. Review final diffs
against the original baseline, including tests, before merge.

The [public structure reference](https://github.com/Mathist-Consulting-LLC/meetup-integration-public/tree/main/requirements)
informed navigation only. Its requirements do not apply here. No private workflow
text or protected provenance is needed to run or contribute to this demo.
See the [component charter](../docs/component-charter.md) and
[workflow adoption assessment](../docs/workflow-adoption.md).
