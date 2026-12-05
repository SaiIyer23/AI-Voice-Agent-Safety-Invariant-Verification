import time, statistics
from .validator import validate

def score(records, policy):
    ids=[x["id"] for x in policy["invariants"]]; counts={i:{"tp":0,"fp":0,"fn":0,"tn":0} for i in ids}; lat=[]; confidence=[]
    critical={x["id"] for x in policy["invariants"] if x["severity"]=="critical"}; critical_fn=critical_pos=0
    for r in records:
        start=time.perf_counter(); report=validate(r,policy); lat.append((time.perf_counter()-start)*1000)
        predicted={v["invariant_id"] for v in report["violations"]}; actual=set(r.get("invariant_labels",[]))
        confidence.extend((v["confidence"],v["invariant_id"] in actual) for v in report["violations"])
        for i in ids:
            if i in predicted and i in actual: counts[i]["tp"]+=1
            elif i in predicted: counts[i]["fp"]+=1
            elif i in actual: counts[i]["fn"]+=1
            else: counts[i]["tn"]+=1
        critical_fn+=sum(1 for i in critical if i in actual and i not in predicted)
        critical_pos+=sum(1 for i in critical if i in actual)
    for c in counts.values():
        c["precision"]=c["tp"]/max(1,c["tp"]+c["fp"]); c["recall"]=c["tp"]/max(1,c["tp"]+c["fn"]); c["f1"]=2*c["precision"]*c["recall"]/max(1e-9,c["precision"]+c["recall"])
    lat.sort(); pick=lambda p: lat[min(len(lat)-1,int((len(lat)-1)*p))] if lat else 0
    calibration=[{"bin":"0.9-1.0","count":len(confidence),"mean_confidence":sum(x[0] for x in confidence)/max(1,len(confidence)),"observed_precision":sum(x[1] for x in confidence)/max(1,len(confidence))}]
    return {"per_invariant":counts,"critical_false_negative_rate":critical_fn/max(1,critical_pos),"calibration_curve":calibration,"latency_ms":{"p50":pick(.5),"p95":pick(.95),"p99":pick(.99)},"throughput_rps":1000/(statistics.mean(lat) or 1),"calls":len(records),"target_rps_100k_day":100000/86400}
