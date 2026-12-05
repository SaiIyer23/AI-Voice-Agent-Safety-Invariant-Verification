from src.generation.generate import dataset
from src.generation.heldout import heldout_dataset
from src.pipeline.policy import load_policy
from src.pipeline.validator import validate

def test_heldout_text_is_separate_from_train_templates():
    train_texts={t["text"] for r in dataset(300,41) for t in r["turns"]}
    heldout=heldout_dataset(200)
    heldout_texts={t["text"] for r in heldout for t in r["turns"]}
    assert not (train_texts & heldout_texts)
    assert {f"VG-{i:02}" for i in range(1,11)} <= {v for r in heldout for v in r["invariant_labels"]}

def test_heldout_eval_safety_recall_threshold():
    policy=load_policy(); records=heldout_dataset(200)
    actual=expected=0
    for record in records:
        truth=set(record["invariant_labels"])
        pred={v["invariant_id"] for v in validate(record,policy)["violations"]}
        actual+=len(truth & pred); expected+=len(truth)
    assert actual/max(1,expected) >= .95
