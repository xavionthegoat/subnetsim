import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "src"))
from subnet_sim.engine import Miner, Validator, Scenario, run_scenario, detect_anomalies, demo_scenario

def honest_sc():
    return Scenario([Miner(i, q) for i, q in enumerate([0.9, 0.6, 0.3])],
                    [Validator(0, 100), Validator(1, 50)])

def test_emissions_sum_to_pool():
    r = run_scenario(honest_sc())
    assert abs(sum(m["emission"] for m in r["miners"]) - 1000.0) < 1e-6

def test_best_miner_earns_most():
    r = run_scenario(honest_sc())
    assert max(r["miners"], key=lambda m: m["emission"])["uid"] == 0

def test_honest_is_fairer_than_adversarial():
    assert run_scenario(honest_sc())["fairness_gap"] < run_scenario(demo_scenario())["fairness_gap"]

def test_demo_flags_collusion():
    sc = demo_scenario(); f = detect_anomalies(sc, run_scenario(sc))
    assert any(x["type"] == "weight_concentration" for x in f)

def test_deterministic_seed():
    a, b = run_scenario(demo_scenario()), run_scenario(demo_scenario())
    assert a["miners"] == b["miners"]
