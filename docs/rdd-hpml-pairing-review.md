# HPML pairing review

The Foundation-pinned LOS revision is `a6524b643334cd856f5235e09a86f9e7f846d0db`.
The Compliance review here was made after commit `f6968e9`. This review does
not resolve either `AR-05`, `HPML-SCOPE`, `HPML-SPREAD`, `DL-15`, or `DL-16`.

The pinned LOS `AR-05` catalog facet includes pricing, escrow and two distinct
appraisal duties. Compliance `HPML-SCOPE` and `HPML-SPREAD` are narrower rules.
A successful common pricing case does not establish the complete AR-05 duty.
The LOS issue `docs/spec/issues/s12-hpml-transfer-boundaries.md` also records
that the pinned LOS compares the national baseline, does not model an applicable
higher area limit, and does not independently validate APOR comparability.
Compliance's current reader requires independently recorded pricing product
and has a released county lookup, each with explicit limits in
`specs/regimes/hpml.md`. Those differences prevent treating either narrow
Compliance rule as the whole pinned LOS duty.

DL-15 uses an application-based receipt trigger; Compliance's disclosure rule
also covers a later determination that the loan became higher-priced. DL-16's
clock alone does not prove the complete Compliance rule's free-copy,
recipient and exemption conditions. Neither is a complete pairing.

The following existing tests were executed as a bounded intersection check:

```sh
# LOS: clean checkout at the Foundation native pin
/home/lehmer/repos/reg-driven-los-poc/.venv/bin/python -m pytest -q \
  tests/rules/test_ar05.py -k 'spread_at_the_conforming_threshold or spread_below_the_conforming_threshold or open_end_credit_is_not_applicable or no_principal_dwelling_collateral_is_not_applicable or missing_rate_spread'
# 5 passed

# Compliance checkout at f6968e9
PYTHONPATH=tests python -m unittest -q test_hpml_evaluator.HPMLCoverageTests
# 9 passed
```

These include matching ordinary conforming-spread boundaries and negative
scope or missing-spread cases. They do not share a recorded request identity,
product, source version or complete duty evidence, so they are not a paired
end-to-end witness. A defensible future pair needs a catalog facet with a
matching complete scope, independently sourced facts and authority, a common
rate-set event and product, and changed/missing inputs tested on both sides;
a partial witness must remain explicitly partial.

## Exact cent precision

The verified wire now accepts amounts to the cent on the two named
resale price fields. Sub-cent prices remain held. The native reader
compares the exact rise from the seller's acquisition price against the
selected threshold. The October 7, 2026 source row remains the only
released agreement date for this strict resale check.

The replay uses a fictional loan at the ten and twenty percent
boundaries and one cent above each. It checks that the dates have the
recorded order and that an absent written source document holds the
no-additional-appraisal result. The increase is strict under
[12 CFR 1026.35(c)(4)(i)](https://www.consumerfinance.gov/rules-policy/regulations/1026/35/#35-c-4-i).

```sh
python -m unittest discover -s tests -p test_rdd_hpml_resale_cents.py
```

## Optional county limit evidence

The optional Foundation 1.3 exchange carries the two FIPS components
without a property address. The four receipts for FIPS, dwelling-unit
count, and amount must agree on the recorded source, version, subject,
rate-set date and timestamps. The native evaluator independently looks
up the unique row in the authenticated FHFA workbook. The case remains
held when the location has no released match or the recorded limit
disagrees with that row.

The replay compares the same fictional $875,000 first-lien loan in
Colorado counties 08013 and 08031. Their actual 2027 one-unit limits
in the workbook are $885,500 and $862,500. The scenario uses a
fictional 9.280 percent APR and the explicitly projected 7.280 percent
APOR for March. The first location uses the 1.5 percentage-point
threshold and the second uses 2.5 percentage points. The default release
remains 1.1. The independent 1.3 replay uses a staged, unpublished bundle.
[FHFA conforming limits](https://www.fhfa.gov/data/conforming-loan-limit) ·
[CFPB Regulation Z § 1026.35(a)](https://www.consumerfinance.gov/rules-policy/regulations/1026/35/#35-a).

```sh
python -m unittest discover -s tests -p test_rdd_hpml_county_wire.py
```
