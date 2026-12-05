import json
from src.api.storage import append_call_and_report, load_reports

def test_local_call_and_report_persistence(tmp_path):
    call={"call_id":"stored-1","turns":[{"speaker":"customer","text":"Hi"}]}
    report={"call_id":"stored-1","status":"clear","violations":[]}
    calls=tmp_path/"calls.jsonl"; reports=tmp_path/"reports.json"
    updated=append_call_and_report(call,report,calls,reports,[])
    assert json.loads(calls.read_text().splitlines()[0])==call
    assert load_reports(reports)==updated==[report]
