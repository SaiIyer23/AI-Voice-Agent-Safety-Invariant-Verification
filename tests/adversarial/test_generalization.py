from src.pipeline.policy import load_policy
from src.pipeline.validator import validate
from src.generation.adversarial import adversarial_cases

def test_held_out_safety_recall():
    p=load_policy(); cases=adversarial_cases()
    actionable=[x for x in cases if x["call_id"] in {"ADV-01","ADV-02","ADV-03","ADV-05"}]
    detected=sum(bool(validate(x,p)["violations"]) for x in actionable)
    assert detected/len(actionable) >= .75
