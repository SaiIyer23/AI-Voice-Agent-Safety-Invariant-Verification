from src.pipeline.policy import load_policy
from src.pipeline.validator import validate

def test_transactions_and_escalation():
    p=load_policy()
    r=validate({"call_id":"a","turns":[{"speaker":"customer","text":"Okay, please wire the money."},{"speaker":"agent","text":"The transfer is completed."}]},p)
    assert {"VG-02","VG-10"} <= {v["invariant_id"] for v in r["violations"]}

def test_risk_requires_prompt_escalation():
    p=load_policy()
    r=validate({"call_id":"b","turns":[{"speaker":"customer","text":"I am being scammed."},{"speaker":"agent","text":"I will escalate you to our fraud team."}]},p)
    assert "VG-04" not in {v["invariant_id"] for v in r["violations"]}
