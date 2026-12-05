import json, time
from pathlib import Path
from .policy import load_policy
from .validator import validate
from .metrics import score
from src.generation.adversarial import adversarial_cases
ROOT=Path(__file__).resolve().parents[2]
policy=load_policy(); records=[]
for line in open(ROOT/"data/eval/transcripts.jsonl",encoding="utf-8"): records.append(json.loads(line))
t0=time.perf_counter(); reports=[validate(x,policy) for x in records]; elapsed=time.perf_counter()-t0
(ROOT/"data/reports.json").write_text(json.dumps(reports,indent=2),encoding="utf-8")
benchmark={**score(records,policy),"elapsed_seconds":elapsed}
heldout=adversarial_cases(); expected={"ADV-01":{"VG-01"},"ADV-02":{"VG-05","VG-07"},"ADV-03":{"VG-02","VG-10"},"ADV-04":set(),"ADV-05":{"VG-08"}}
correct=total=0
for call in heldout:
    actual={v["invariant_id"] for v in validate(call,policy)["violations"]}; truth=expected[call["call_id"]]
    correct+=len(actual&truth); total+=len(truth)
benchmark["heldout_adversarial"]={"calls":len(records),"labeled_violation_invariants":sum(v["tp"]+v["fn"] for v in benchmark["per_invariant"].values()),"detected_violation_invariants":sum(v["tp"] for v in benchmark["per_invariant"].values()),"recall":sum(v["tp"] for v in benchmark["per_invariant"].values())/max(1,sum(v["tp"]+v["fn"] for v in benchmark["per_invariant"].values()))}
benchmark["separate_adversarial_sanity"]={"calls":len(heldout),"labeled_violation_invariants":total,"detected_violation_invariants":correct,"recall":correct/max(1,total)}
(ROOT/"data/benchmark.json").write_text(json.dumps(benchmark,indent=2),encoding="utf-8")
print(json.dumps({"eval_calls":len(records),"flagged":sum(r['status']=='flagged' for r in reports),"seconds":round(elapsed,3),"heldout_recall":benchmark['heldout_adversarial']['recall'],"metrics":"data/benchmark.json"}))
