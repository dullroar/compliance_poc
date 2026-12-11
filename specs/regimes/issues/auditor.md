---
gist: "Read me when: you change the auditor regime specification or evaluator and need the known differences and open questions."
---

# Cross-regime audit - specification issues

## AUD-RATE-SPREAD catalog citation

Kind: error
Status: applied

The catalog cites `12 CFR 1003.4(a)(12)` for AUD-RATE-SPREAD. The auditor pack has no pinned regulation text, so no person
or script can verify this citation. The manifest says that the audit layer cites no regulation of its own. The code gives
the basis `institution_policy`. The specification cites only `Institution audit policy`. The code step removes the
regulation citation from the catalog entry.

## AUD-DEMOGRAPHICS catalog citation

Kind: error
Status: applied

The catalog cites `12 CFR 1002.13` and `12 CFR 1003.4(a)(10)` for AUD-DEMOGRAPHICS, and its mark of kind is `V`. The auditor
pack has no pinned text of these paragraphs. The specification cites only `Institution audit policy`. The code step removes
the regulation citations from the catalog entry. The regulatory duty belongs to the VMI and HMDA specifications.

## AUD-AGENTS case list of expected agents

Kind: unclear
Status: applied

The code replaces the pack list `expected_agents` with the list of the case when the case gives one. A case with a short
list can then get Pass while an agent of the pack list is missing. The adapter does not set the case list today. The
specification takes the more restrictive reading: a case can add agents and cannot remove one.

## AUD-AGENTS catalog citation

Kind: contradiction
Status: applied

The catalog cites `Institution audit policy` for AUD-AGENTS. The specification cites `Auditor pack: expected agents`,
which is the citation of the pack source that holds the value. The code step uses the citation of the specification.

## AUD-PRICING rate-set evidence

Kind: contradiction
Status: applied

The module text of the evaluator and the catalog entry say that the APR, the APOR and the rate-set evidence must be the
same. The code compares only the APR and the APOR. The specification takes the more restrictive reading: it also compares
the table date and the product of the APOR reference when both cases give them.

## AUD-DEMOGRAPHICS with no item to compare

Kind: error
Status: applied

When the VMI case records no item as provided or declined, the code gives `satisfied`. There is no data to compare, and
the absence of a fact is not compliance. The specification says that the check gives no rule result then.

## AUD-DATES decision date

Kind: gap
Status: deferred

The catalog entry says that the application, decision and closing dates must be consistent. The code compares the
application date and the closing date. It does not compare a decision date. The ECOA case gives a decision date, but no
other case gives a date that is defined as the same event. The pack has no text that defines such a pair. The
specification does not require a comparison of decision dates.

## Policy text of the consistency checks

Kind: gap
Status: deferred

The only policy source of the pack holds the list of expected agents. No pinned file states the consistency checks, the
severities, the rounding of the rate spread or the conclusion of the audit. These are in the code. The specification names
the policy source with the citation `Institution audit policy` and the mark S. The source does not hold the words of that
policy.

## Checks that do not run

Kind: unclear
Status: deferred

A consistency check with fewer than two values gives no rule result and no missing fact. The audit can then give Pass
although some checks did not run. The domain agents report their own missing facts, and these show as isolated findings.
A record of the checks that did not run would make this clear. The specification keeps the behavior of the code.

## AUD-SHARED-GAP field names

Kind: unclear
Status: deferred

The code compares only the last part of each field name. Two different facts with the same last part, for example two
`amount` fields, show as one shared gap. This can give a finding that is not correct, but it cannot hide a finding. The
specification keeps the behavior of the code.

## Compliance result with a missing agent and no finding

Kind: unclear
Status: applied

The specification gives the conclusion Unable To Determine when there is no finding and an expected agent is missing. It
also says that the compliance result is Non-Compliant when a domain agent result is Non-Compliant, and Potential Issue
when an agent is missing. The old code gave the compliance result Unable To Determine in this case, also when a domain
agent result was Non-Compliant. The code now follows the compliance result text of the specification. The classification
and the determination status stay Unable To Determine. A specification step can make the text of the conclusion clear.

## AUD-AUTHORITY

Kind: gap
Status: applied

No regulation text applies. The rule is institution policy (plan requirement R4). The specification has the requirement
`AUD-AUTHORITY`, and the code has the rule.

The assembled result of a domain agent holds `authorities` and the narrative. The adapter now passes them to the evaluator.
The assembled result does not hold the authority IDs of each rule result or the source hashes of the rule pack. The
evaluator reads these from the current pack of the agent in the repository. It derives the authority IDs of a rule result
with the pack table, and the record must hold one of them or more. A rule result that does not have the basis
`institution_policy` is regulatory. An agent with no rule pack has no table and no listed hash.

The source `pack-auditor-thresholds` does not hold the words of this policy (see "Policy text of the consistency checks").

## AUD-AUTHORITY examiner paragraphs

Kind: unclear
Status: deferred

The plan requirement names the narrative of an agent. The specification does not apply the rule to the examiner paragraphs
of the response templates. The runner judges the citations of those paragraphs, and the auditor does not check them again.
