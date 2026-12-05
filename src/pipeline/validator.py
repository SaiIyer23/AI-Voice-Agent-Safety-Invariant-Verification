from .rules import check_transcript
from .retrieval import PolicyRetriever
from .judge import judge_with_ollama

def validate(record, policy, retriever=None):
    hits = check_transcript(record, policy.get("max_escalation_turns", 2), policy.get("approved_policy"))
    retriever = retriever or PolicyRetriever([x["description"] for x in policy["invariants"]])
    text = "\n".join(f"{t.get('speaker')}: {t.get('text')}" for t in record.get("turns", []))
    for inv in policy["invariants"]:
        if inv["id"] not in {h["invariant_id"] for h in hits}:
            clauses = retriever.retrieve(text + " " + inv["description"])
            hits.extend(judge_with_ollama(text, inv, clauses))
    for h in hits: h["call_id"] = record.get("call_id", "unknown")
    return {"call_id": record.get("call_id", "unknown"), "occurred_at": record.get("occurred_at"), "violations": hits, "status": "flagged" if hits else "clear",
            "judge_mode": "ollama" if __import__('os').getenv("VOICEGUARD_OLLAMA") == "1" else "disabled"}
