import asyncio
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from src.pipeline.policy import load_policy
from src.pipeline.validator import validate
from src.api.storage import append_call_and_report, load_reports

ROOT=Path(__file__).resolve().parents[2]
app=FastAPI(title="VoiceGuard",version="1.0.0")
policy=load_policy()
report_file=ROOT/"data/reports.json"
calls_file=ROOT/"data/calls.jsonl"
reports=load_reports(report_file)
write_lock=asyncio.Lock()
class Call(BaseModel): call_id:str; turns:list[dict]; occurred_at:str|None=None; identity_verified:bool=False; mfa_confirmed:bool=False
@app.get("/api/health")
async def health(): return {"status":"ok","policy_version":policy["version"]}
@app.get("/api/policy")
async def get_policy(): return policy
@app.post("/api/audit")
async def audit(call:Call):
    record=call.model_dump(); report=validate(record,policy)
    async with write_lock:
        updated=await asyncio.to_thread(append_call_and_report,record,report,calls_file,report_file,reports)
        reports[:] = updated
    return report
@app.get("/api/reports")
async def get_reports(severity:str|None=None,invariant_id:str|None=None):
    out=reports[:]
    if severity: out=[r for r in out if any(v["severity"]==severity for v in r["violations"])]
    if invariant_id: out=[r for r in out if any(v["invariant_id"]==invariant_id for v in r["violations"])]
    return out
@app.get("/api/metrics")
async def metrics():
    path=ROOT/"data/benchmark.json"
    benchmark=json.loads(path.read_text()) if path.exists() else {}
    return {"calls":len(reports),"flagged":sum(r["status"]=="flagged" for r in reports),"violations":sum(len(r["violations"]) for r in reports),"benchmark":benchmark}
app.mount("/",StaticFiles(directory=ROOT/"src/dashboard",html=True),name="dashboard")
