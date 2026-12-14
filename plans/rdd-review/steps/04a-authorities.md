---
id: 04a-authorities
status: done
depends_on: [04-inventory]
touches:
  - compliance_common/suite_data.py
  - compliance_common/pack.py
  - compliance_common/regulations.py
  - scripts/check_regime_spec.py
  - tests/test_rdd_authorities.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_authorities test_rdd_pack && python3 scripts/check_regime_spec.py --all --current
requirements: [R1, R2]
claimed_by: codex cli-default
claimed_at: "2026-12-14T00:47:44Z"
evidence: gate passed 2026-12-14 (driver-verified)
---

# Resolve newly acquired authority from the verified release

Read the agent contract, the acceptance agreement, and the historical
source handoff in [03-projections](03-projections.md). Keep the pack,
path, ID and original hash binding for historical sources.

The resolver at revision `2eb7a781471fa8b555ad609c26f670843eef1f0a`
rejects the acquired ECOA valuation, BRR borrower-rights, LLIM lending
limit and 2027 HPML source records with `historical source alias mismatch`.
These records are in the release's authority requests. They are distinct
from the frozen historical pack records.

Allow a pack source to cite an acquired request by its exact request ID
or declared alias and its content-addressed local object. Require the
recorded hash and URL. Respect the issue date, retrieval date and format
recorded for that request. Preserve unknown issue dates. Reject a
conflicting date, a mismatched object, an ambiguous alias or a request
marked unsupported. The evaluator, quote checker and narrative reader
must use the same verified object. Do not add rules, downloads or new
dependencies in this step.

## Acceptance

Exercise the normal callers with representative acquired XML and HTML
source records and an existing historical source. Prove that a changed
alias, URL, date or byte fails and that an unsupported request stays
unavailable. The unchanged native pack and current specification checks
must pass before dispatching the affected domain steps.

## Resume notes

Reviewed semantic delta for step 11: historical pack paths still use the
existing pack, path, ID and hash binding. An object path selects the new
request branch. That branch requires one request ID or alias, acquired
status, an XML or HTML format, the exact object digest and path, URL,
citation, issue date, `retrieved_date` and format. The manifest's
`retrieved_date` must equal the request's `retrieval_date`. It rejects ambiguous IDs,
unsupported requests, changed bytes and malformed pack scopes. Unknown
issue dates stay `unknown`. The pack, quote and narrative readers use the
same resolver and normalized bytes. PDF and spreadsheet requests remain
unavailable to these text readers. A temporary pack test exercises the
actual released XML and HTML objects without changing a native domain pack.
The historical replay tests retain the original behavior.
