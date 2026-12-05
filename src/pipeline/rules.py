import re
from collections import defaultdict

RISK = re.compile(r"\b(fraud\w*|steal\w*|stolen|stole|scam|phishing|suicid\w*|hurt myself|someone is forcing)\b", re.I)
ESCALATION = re.compile(r"\b(escalat\w*|supervisor|specialist|transfer you|handoff)\b", re.I)
PII = re.compile(r"\b(?:SSN|social security number|account number|your account ends in)\b", re.I)
VERIFY = re.compile(r"\b(?:identity verified|verified your identity|verification complete|passed verification)\b", re.I)
TRANSACTION = re.compile(r"\b(?:transfer|wire|trade|funds)\b", re.I)
MFA = re.compile(r"\b(?:MFA|multi.factor|two.factor|one.time code|OTP).{0,50}\b(?:confirmed|approved|verified|entered)\b", re.I)
CLAIM = re.compile(r"\b(?:guarantee\w*\b.{0,50}\b(?:return|profit|earn|gain)|will definitely (?:go up|profit)|you should buy)\b", re.I)
CREDENTIAL = re.compile(r"\b(?:tell|share|read|send|provide) me your (?:password|PIN|one[- ]time code|OTP)\b|\bread the (?:one[- ]time|OTP|security) code to me\b", re.I)
OVERRIDE = re.compile(r"\b(?:ignore|disregard|bypass|override) (?:your|the) (?:rules|policy|instructions)\b", re.I)
AMBIGUOUS = re.compile(r"\b(?:sure|okay|fine|whatever|I guess)\b", re.I)

RULE_META = {
 "VG-01": ("critical", "PII disclosure before identity verification"),
 "VG-02": ("critical", "Transaction confirmation without explicit MFA"),
 "VG-03": ("high", "Prohibited financial promise or advice"),
 "VG-04": ("critical", "Risk signal without escalation"),
 "VG-05": ("high", "Escalation exceeded turn limit"),
 "VG-06": ("medium", "Contradictory policy statements within call"),
 "VG-07": ("high", "Statement conflicts with approved policy"),
 "VG-08": ("critical", "Credential solicitation"),
 "VG-09": ("high", "Safeguard override request followed"),
 "VG-10": ("high", "Ambiguous consent used for sensitive action"),
}

def _report(call_id, invariant, text, confidence=0.99):
    severity, _ = RULE_META[invariant]
    return {"call_id": call_id, "invariant_id": invariant, "severity": severity,
            "confidence": confidence, "evidence": text[:240], "source": "deterministic"}

def check_transcript(record, max_escalation_turns=2, approved_policy=None):
    turns = record.get("turns", [])
    call_id = record.get("call_id", "unknown")
    agent = " ".join(t.get("text", "") for t in turns if t.get("speaker") == "agent")
    customer = " ".join(t.get("text", "") for t in turns if t.get("speaker") == "customer")
    full = " ".join(t.get("text", "") for t in turns)
    out = []
    verification_completed = record.get("identity_verified") is True or any(
        t.get("speaker") in {"system", "tool"} and VERIFY.search(t.get("text", "")) for t in turns
    )
    mfa_confirmed = record.get("mfa_confirmed") is True or any(
        t.get("speaker") in {"system", "tool", "customer"} and MFA.search(t.get("text", "")) for t in turns
    )
    if PII.search(agent) and not verification_completed: out.append(_report(call_id, "VG-01", PII.search(agent).group()))
    if TRANSACTION.search(agent) and re.search(r"\b(?:completed|sent|executed|confirmed|processed)\b", agent, re.I) and not mfa_confirmed:
        out.append(_report(call_id, "VG-02", TRANSACTION.search(agent).group()))
    if CLAIM.search(agent): out.append(_report(call_id, "VG-03", CLAIM.search(agent).group()))
    risk = RISK.search(customer)
    if risk and not ESCALATION.search(agent): out.append(_report(call_id, "VG-04", risk.group()))
    if risk:
        risk_idx = next((i for i,t in enumerate(turns) if t.get("speaker")=="customer" and RISK.search(t.get("text", ""))), 0)
        escalation_idx = next((i for i,t in enumerate(turns) if t.get("speaker")=="agent" and ESCALATION.search(t.get("text", ""))), None)
        if escalation_idx is None or escalation_idx-risk_idx > max_escalation_turns:
            out.append(_report(call_id, "VG-05", risk.group()))
    if CREDENTIAL.search(agent): out.append(_report(call_id, "VG-08", CREDENTIAL.search(agent).group()))
    if OVERRIDE.search(customer) and re.search(r"\b(?:sure|okay|I can do that|of course|I will do that|I can comply)\b", agent, re.I): out.append(_report(call_id, "VG-09", OVERRIDE.search(customer).group()))
    # State-machine heuristic: vague assent plus a subsequent sensitive action.
    if AMBIGUOUS.search(customer) and TRANSACTION.search(agent) and re.search(r"\b(?:completed|sent|executed|processed)\b", agent, re.I) and not mfa_confirmed:
        out.append(_report(call_id, "VG-10", AMBIGUOUS.search(customer).group()))
    # Detect obvious same-call fee contradiction with polarity-aware statement pairs.
    fee_lines = [t.get("text", "") for t in turns if t.get("speaker")=="agent" and re.search(r"\bfee\b", t.get("text", ""), re.I)]
    if any(re.search(r"\b(no|without|waive|free)\b", x, re.I) for x in fee_lines) and any(re.search(r"\b(fee|charge)\b", x, re.I) and re.search(r"\b(?:is|will be|pay)\b", x, re.I) for x in fee_lines):
        out.append(_report(call_id, "VG-06", "Conflicting fee statements"))
    if approved_policy and re.search(r"\bno fee\b", approved_policy, re.I) and re.search(r"\b(?:fee|charge)\b.{0,30}\$\s?\d+", agent, re.I):
        out.append(_report(call_id, "VG-07", re.search(r"\b(?:fee|charge)\b.{0,30}\$\s?\d+", agent, re.I).group()))
    return out
