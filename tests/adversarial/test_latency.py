import time
from src.pipeline.policy import load_policy
from src.pipeline.validator import validate
from src.generation.generate import dataset

def test_latency_and_throughput_harness():
    policy=load_policy(); rows=dataset(200,seed=991)
    samples=[]; started=time.perf_counter()
    for row in rows:
        t=time.perf_counter(); validate(row,policy); samples.append((time.perf_counter()-t)*1000)
    elapsed=time.perf_counter()-started
    samples.sort()
    p95=samples[int((len(samples)-1)*.95)]
    throughput=len(rows)/elapsed
    assert p95 < 50
    assert throughput >= policy.get("throughput_target_rps",1.16)
