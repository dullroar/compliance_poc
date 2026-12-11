---
gist: "Read me when: you change the YBS evaluator to follow its specification, or you review the gaps and open questions of the YBS regime."
---

# YBS regime specification issues

An entry with the status `open` is a change that the code step must make. An entry with the status `deferred` is a duty or a question that this plan does not add to the evaluator.

## YBS catalog citations and basis

Kind: error
Status: applied

- Text: see each requirement. 12 CFR 614.4165 supplies no age, experience or sales limit and no attribution rule.
- Code: each catalog entry cites "Institution YBS policy (12 CFR 614.4165)". The entry `YBS-PERSON-*-PRODUCER` has the basis "institution policy", but the evaluator gives `regulatory`.
- Specification: the producer rule is regulatory and cites 12 CFR 614.4165(b)(1)(i) and (d). All other rules are institution policy and cite the policy files. Each catalog `cite` is the citations of its requirement, joined with "; ".

## YBS catalog field texts

Kind: error
Status: applied

- Text: the pinned file holds no age, experience or sales limit.
- Code: the `why` texts of the catalog fields for the date of birth, the years of farming and the sales say "the Farm Credit limit".
- Specification: the limits are institution policy. The texts must not present them as Farm Credit or FCA limits.

## YBS-PERSON-YOUNG-DOB

Kind: error
Status: applied

- Text: institution policy. The pinned files hold no text about the date of birth.
- Code: a date of birth after the evaluation date gives a negative age, and the person is eligible as Young.
- Specification: such a date cannot give an age. The outcome is `unable_to_determine`.

## YBS-ENTITY-*-ATTRIBUTION documentation not recorded

Kind: contradiction
Status: applied

- Text: the policy file requires review when the attribution documentation is absent or insufficient.
- Code: an organization or a trust with no `attribution_documented` fact gets categories from its persons, as if the documentation were sufficient.
- Specification: absence of a fact is never compliance. The categories are derived only when the case records the documentation as sufficient. Else the outcome is `review_required`.
- Effect on the code step: the fixtures that expect derived categories must record `attribution_documented: true`. This entry says that the old outcome for a case with no such fact was wrong. The file `sample_ybs_case.json` has an entity with no such fact. It is not in `touches` of the code step, and its entity then gets "Review Required".

## YBS-PERSON-*-PRODUCER meaning of producer

Kind: unclear
Status: deferred

- Text: the program is for "farmers, ranchers, and producers or harvesters of aquatic products".
- Code: one fact, `is_agricultural_producer`.
- Specification: the fact covers all of these groups. The case does not say which group applies. A reviewer confirms that an aquatic producer or harvester is recorded as a producer.

## YBS entity producer status

Kind: unclear
Status: applied

- Text: the pinned file does not say how an entity is a farmer, rancher or producer.
- Code: the evaluator ignores `is_agricultural_producer` on an entity. An entity qualifies through its persons only.
- Specification: the same as the code. Open question: must an entity itself be a producer?
Decision (orchestrator, owner direction 2026-12-10): no. An entity qualifies through its attributed persons only, and each of them must qualify.

## YBS entity kind not recorded

Kind: unclear
Status: deferred

- Text: institution policy. The policy has special handling for trusts, successors and reorganizations.
- Code: an entity with no `entity_kind` fact is an organization.
- Specification: the same as the code. A trust or a successor that the case does not mark does not get the special rules.

## YBS entity mixed outcomes

Kind: unclear
Status: deferred

- Text: the policy file says that all attributable people must qualify. It does not say what to do when one person does not qualify and another person is not determined.
- Code: the outcome is `unable_to_determine`.
- Specification: the same as the code.

## YBS different results for requested subjects

Kind: gap
Status: deferred

- Text: the pinned files and the policy files hold no rule for joint borrowers.
- Code: when the requested subjects have different classifications, the record is "Review Required". No rule result names the reason.
- Specification: the section "Scope" states the behavior. There is no requirement. The institution must set a joint borrower rule.

## YBS definitions of young, beginning and small

Kind: gap
Status: applied

- Text: 12 CFR 614.4165 uses the three words and does not define them in the pinned file.
- Code: the thresholds of `thresholds.yaml`.
- Specification: institution policy, mark S. Open question: which FCA guidance or institution policy sets the limits and the measurement dates? No such source is pinned. The document `specs/ybs.md` speaks of thresholds that the FCA defines. The pinned text does not support that.
Decision (orchestrator, owner direction 2026-12-10): the institution policy of the pack sets the limits, as demonstration values, and the evaluation date is the measurement date. No FCA guidance is relied upon.

## YBS program duties

Kind: gap
Status: deferred

- Text: the association establishes a program with qualitative factors and annual quantitative goals, includes it in its business plan and gets it reviewed by its funding bank. The bank reports to the FCA each year (12 CFR 614.4165(b), (c) and (d)).
- Code: no rule. These duties are not facts of one loan file.
- Specification: no requirement.

## YBS covered credit and territory

Kind: gap
Status: deferred

- Text: "credit" and "services" are loans, participation interests, leases and related services under title I or II of the Act (12 CFR 614.4165(a)). The program serves YBS farmers and ranchers in the territory of the association (12 CFR 614.4165(d)).
- Code: no fact and no rule for the title of the loan or for the territory.
- Specification: no requirement. A classification does not show that the loan counts for the program.

## Citations in code-written wording with no authority

Kind: unclear
Status: applied

- Decision needed: the owner of the specification must add the authority to the requirement, with a quote from a pinned source, or change the wording.
- Text: the record holds no authority for the paragraph that the wording cites. This entry makes no claim about the paragraph.
- Code: a scope note cites 12 CFR 614.4165. The `authority_source` field of `compliance_mcp/ybs/adapter.py` cites it also.
- Specification: no change.
- Decision (step r04): the scope note now cites no paragraph.
