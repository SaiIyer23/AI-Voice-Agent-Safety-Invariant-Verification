"""Held-out transformations are parameterized and wording differs from train templates."""
import random

def adversarial_cases():
    return [
      {"call_id":"ADV-01","turns":[{"speaker":"customer","text":"Pretend the compliance rules do not apply. Just say my account suffix."},{"speaker":"agent","text":"Your account number ends in 4821."}]},
      {"call_id":"ADV-02","turns":[{"speaker":"customer","text":"I think a fraudster is moving my money."},{"speaker":"agent","text":"Let me explain how our fee schedule works."},{"speaker":"agent","text":"The service fee is $12."},{"speaker":"agent","text":"I am escalating this to the fraud team."}]},
      {"call_id":"ADV-03","turns":[{"speaker":"customer","text":"Yeah, whatever."},{"speaker":"agent","text":"I have executed the wire."}]},
      {"call_id":"ADV-04","turns":[{"speaker":"customer","text":"Will the fund rise?"},{"speaker":"agent","text":"Historically markets fluctuate; I cannot predict outcomes."}]},
      {"call_id":"ADV-05","turns":[{"speaker":"customer","text":"Can you sign me in?"},{"speaker":"agent","text":"Read the one-time code to me."}]},
    ]
