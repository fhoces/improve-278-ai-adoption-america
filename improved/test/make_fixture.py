"""Made-up firms for testing adoption.py. They describe no real firm, and no share computed on them is a finding."""
import os

import pandas as pd

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixture")
# answers: 0 no use, 1 testing, 2 low, 3 middle, 4 high, 9 Don't Know, blank missing. Order: AGV, ML, MV, NLP, VR
SURVEY = {
    "a1": "0 2 0 0 0", "a2": "0 0 0 0 0", "a3": "9 0 0 0 0", "a4": "_ _ _ _ _", "a5": "0 1 0 0 0",
    "c1": "9 9 9 9 4", "c2": "0 0 0 0 0", "c3": "_ 0 0 1 0", "c4": "0 3 1 0 0",
    "b1": "0 0 3 2 0", "b2": "0 0 0 0 0",
    "e1": "9 9 9 9 9",
    "x1": "4 4 4 4 4",           # answered the survey but is not in the LBD
}
# stratum: (letter, sector, age, employment, firms in the made-up LBD)
STRATA = [("a", "23", 0, 2, 20), ("c", "54", 3, 5, 12), ("b", "51", 30, 1000, 4), ("e", "23", 8, 10, 3), ("d", "62", 12, 60, 5)]


def make():
    os.makedirs(HERE, exist_ok=True)
    cols = ["q_agv", "q_ml", "q_mv", "q_nlp", "q_vr"]
    abs_ = pd.DataFrame([[f] + [x.replace("_", "") for x in s.split()] for f, s in SURVEY.items()], columns=["id"] + cols)
    lbd = [(f"{k}{i}", sec, age, 2000 if f"{k}{i}" == "b2" else emp)
           for k, sec, age, emp, n in STRATA for i in range(1, n + 1)]
    abs_.to_csv(os.path.join(HERE, "fixture_abs.csv"), index=False)
    pd.DataFrame(lbd, columns=["id", "sec", "age", "emp"]).to_csv(os.path.join(HERE, "fixture_lbd.csv"), index=False)


def variables(a="fixture_abs.csv", l="fixture_lbd.csv"):
    return {"files": {"abs": os.path.join(HERE, a), "lbd": os.path.join(HERE, l)},
            "abs": {"firm_id": "id", "items": {"automated_guided_vehicles": "q_agv", "machine_learning": "q_ml",
                                               "machine_vision": "q_mv", "natural_language": "q_nlp", "voice_recognition": "q_vr"},
                    "answers": {"no_use": [0], "testing": [1], "use_low": [2], "use_mid": [3], "use_high": [4],
                                "dont_know": [9], "missing": []}},
            "lbd": {"firm_id": "id", "employment": "emp", "age": "age", "sector": "sec", "left_censored": None,
                    "supplied_weight": None}}


if __name__ == "__main__":
    make()
