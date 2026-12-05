"""Small local JSON persistence for the single-node demo."""
import json
import os
from pathlib import Path


def load_reports(path):
    path=Path(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def append_call_and_report(call, report, calls_path, reports_path, reports):
    """Append the raw call as JSONL and atomically replace the report snapshot."""
    calls_path, reports_path=Path(calls_path),Path(reports_path)
    calls_path.parent.mkdir(parents=True,exist_ok=True)
    reports_path.parent.mkdir(parents=True,exist_ok=True)
    with calls_path.open("a",encoding="utf-8") as f:
        f.write(json.dumps(call,ensure_ascii=False)+"\n")
        f.flush(); os.fsync(f.fileno())
    updated=[*reports,report]
    temp=reports_path.with_suffix(reports_path.suffix+".tmp")
    with temp.open("w",encoding="utf-8") as f:
        json.dump(updated,f,ensure_ascii=False,indent=2)
        f.flush(); os.fsync(f.fileno())
    os.replace(temp,reports_path)
    return updated
