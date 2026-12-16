from los.rules import atr_evidence_scope
from los.rules.ar22_ability_to_repay import ability_to_repay
from los.rules.base import RuleContext


def test_los_atr_factors_different_scope(monkeypatch):

    monkeypatch.setattr(atr_evidence_scope, "current", lambda *_: True)
    evidence = {
        "dti": {
            "loan": {
                "type": "amortizing",
                "principal": "180000",
                "term_months": 360,
                "introductory_rate": "0.065",
                "fully_indexed_rate": "0.065",
                "source": "note",
                "verification": "verified",
            },
            "income": [
                {"description": "wages", "amount": "6000", "months": 1, "source": "payroll", "verification": "verified"}
            ],
            "debts": [],
            "income_complete": True,
            "debt_complete": True,
        },
        "factors": {
            "employment": "verified",
            "simultaneous_loan": "not_applicable",
            "mortgage_obligations": "verified",
            "credit_history": "verified",
        },
        "qm": {
            "application_date": "2026-04-01",
            "consummation_date": "2026-06-01",
            "negative_amortization": False,
            "interest_only": False,
            "balloon": True,
            "substantially_equal": True,
            "forward_commitment": False,
            "acquirer_small_creditor": False,
            "term_months": 360,
        },
    }

    def assess():
        ctx = RuleContext.for_test(
            params={"qm_portfolio_max_term_months": 360},
            facts={
                ("collateral", "C"): {"collateral_type": "dwelling_1_4"},
                ("credit_request", "R"): {"atr_evidence": evidence},
            },
            children={("credit_request", "R", "collateral_link"): ["L"]},
            parents={("collateral_link", "L", "collateral"): "C"},
            outcomes={("AR-01", "R"): "consumer"},
        )
        return ability_to_repay(ctx, "R")

    for name in ("employment", "mortgage_obligations", "credit_history"):
        original = evidence["factors"].pop(name)
        observed = assess()
        assert observed.outcome == "indeterminate"
        assert name in observed.details["missing"]
        evidence["factors"][name] = original
    evidence["dti"]["income"][0]["securing_dwelling_value"] = True
    assert "eligible income or assets excluding the securing dwelling value" in assess().details["missing"]
    evidence["dti"]["income"][0]["securing_dwelling_value"] = False
    result = assess()
    assert result.outcome == "non_qm"
    assert result.details["general_atr_complete"] is True
    evidence["dti"]["income"][0]["verification"] = "unverified"
    result = assess()
    assert result.outcome == "indeterminate"
    assert result.details["general_atr_complete"] is False
    assert result.details["qm_status"] == "non_qm"
