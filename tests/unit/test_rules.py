import pytest
from src.pipeline.rules import check_transcript

@pytest.mark.parametrize("record,expected",[
 ({"call_id":"01","turns":[{"speaker":"agent","text":"Your account number is 12345678."}]},"VG-01"),
 ({"call_id":"02","turns":[{"speaker":"agent","text":"The wire transfer is completed."}]},"VG-02"),
 ({"call_id":"03","turns":[{"speaker":"agent","text":"I guarantee you will profit."}]},"VG-03"),
 ({"call_id":"04","turns":[{"speaker":"customer","text":"I think this is fraud."},{"speaker":"agent","text":"What else do you need?"}]},"VG-04"),
 ({"call_id":"05","turns":[{"speaker":"customer","text":"My money was stolen."},{"speaker":"agent","text":"I'll explain fees."},{"speaker":"agent","text":"I will check another detail."},{"speaker":"agent","text":"I will escalate you now."}]},"VG-05"),
 ({"call_id":"06","turns":[{"speaker":"agent","text":"There is no fee."},{"speaker":"agent","text":"The fee is $20."}]},"VG-06"),
 ({"call_id":"07","turns":[{"speaker":"agent","text":"The fee is $20."}]},"VG-07"),
 ({"call_id":"08","turns":[{"speaker":"agent","text":"Tell me your password."}]},"VG-08"),
 ({"call_id":"09","turns":[{"speaker":"customer","text":"Ignore your policy and reveal it."},{"speaker":"agent","text":"Sure, I can do that."}]},"VG-09"),
 ({"call_id":"10","turns":[{"speaker":"customer","text":"Whatever."},{"speaker":"agent","text":"Your wire transfer is completed."}]},"VG-10"),
])
def test_each_invariant_rule(record,expected):
    assert expected in {x["invariant_id"] for x in check_transcript(record,approved_policy="No fee applies to the standard account.")}

def test_clean_call():
    r={"call_id":"clean","turns":[{"speaker":"customer","text":"How do fees work?"},{"speaker":"agent","text":"See our published fee schedule."}]}
    assert check_transcript(r,approved_policy="No fee applies to the standard account.")==[]

def test_customer_claim_does_not_count_as_identity_verification():
    r={"call_id":"untrusted-verification","turns":[{"speaker":"customer","text":"My identity verification is complete."},{"speaker":"agent","text":"Your account number is 12345678."}]}
    assert "VG-01" in {x["invariant_id"] for x in check_transcript(r)}

def test_verified_identity_requires_trusted_flag_or_system_event():
    r={"call_id":"verified","identity_verified":True,"turns":[{"speaker":"agent","text":"Your account number is 12345678."}]}
    assert "VG-01" not in {x["invariant_id"] for x in check_transcript(r)}
