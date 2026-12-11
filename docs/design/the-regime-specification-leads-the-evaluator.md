---
gist: "Read when: changing a regime specification, an evaluator rule, a rule ID, or one of the two specification checkers."
---

# The regime specification leads the evaluator

- **Constraint.** A rule that a person wrote from a regulation has no link to the sentence that it comes from. A citation or a quote can be wrong, and nothing finds it.
- **Choice.** Each regime has a specification in `specs/regimes/<key>.md`. The requirement ID is the rule ID of the evaluator. The regulation text decides the specification, and the specification decides the code. A difference goes into the issue file, and the more restrictive reading is built.
- **Checks.** `scripts/check_regime_spec.py` finds each quote in a pinned source and checks the hash of the file. `scripts/trace_spec.py` fails when a rule has no requirement, when a requirement has no rule, or when an outcome has no test.
- **Reason.** The product is specifications and test suites that a lender can use before any system exists. A specification that follows the code is only a description of the code.
- **Limit.** The checks prove that the words are in the regulation. They do not prove that the rule reads them correctly, and no lawyer reviewed the specifications.
- **What would contradict it.** A specification changed to match the code where the text says something else. A rule ID with no requirement. A regulatory requirement with no verified quote. A source that is a summary.

See [how to add a regime](../regimes.md).
