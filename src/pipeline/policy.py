from pathlib import Path
import json

POLICY_PATH = Path(__file__).resolve().parents[1] / "policy" / "invariants.yaml"

def load_policy(path=POLICY_PATH):
    # JSON is a strict subset of YAML, so this policy stays readable without runtime YAML dependencies.
    with open(path, encoding="utf-8") as f:
        return json.load(f)
