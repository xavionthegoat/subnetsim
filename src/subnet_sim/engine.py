"""Simplified Yuma-style consensus simulation + adversarial detection.

Model (intentionally transparent, not a chain replica):
- Each validator stakes `stake` and sets weights over miners.
- Validator trust = stake-weighted agreement with the consensus weights.
- Consensus rank of a miner = stake-weighted median-ish aggregate
  (here: stake-weighted mean clipped per-validator, then renormalised).
- Miner emission share proportional to rank^temperature.
Adversary archetypes: honest, weight_copier, colluding, lazy, sybil_cluster.
"""
from __future__ import annotations
import math, random
from dataclasses import dataclass, field

@dataclass
class Miner:
    uid: int
    quality: float          # true commodity quality 0..1
    owner: str = ""         # sybil grouping label

@dataclass
class Validator:
    uid: int
    stake: float
    kind: str = "honest"    # honest|copier|colluding|lazy
    target: int | None = None   # colluding: favoured miner uid
    noise: float = 0.05

@dataclass
class Scenario:
    miners: list[Miner]
    validators: list[Validator]
    temperature: float = 1.0
    seed: int = 7
    emission_pool: float = 1000.0

def _norm(v: list[float]) -> list[float]:
    s = sum(v)
    return [x / s for x in v] if s > 0 else [1.0 / len(v)] * len(v)

def validator_weights(sc: Scenario, rng: random.Random,
                      prev_consensus: list[float] | None) -> dict[int, list[float]]:
    n = len(sc.miners); out = {}
    for val in sc.validators:
        if val.kind == "copier" and prev_consensus:
            w = list(prev_consensus)
        elif val.kind == "colluding" and val.target is not None:
            w = [0.02] * n; w[val.target] = 1.0
        elif val.kind == "lazy":
            w = [1.0] * n
        else:  # honest: weights track true quality with noise
            w = [max(0.0, m.quality + rng.gauss(0, val.noise)) ** 2 for m in sc.miners]
        out[val.uid] = _norm(w)
    return out

def consensus(sc: Scenario, weights: dict[int, list[float]]) -> list[float]:
    n = len(sc.miners); agg = [0.0] * n; total = sum(v.stake for v in sc.validators)
    for val in sc.validators:
        for i in range(n):
            # clip any single validator's influence (anti-whale)
            agg[i] += (val.stake / total) * min(weights[val.uid][i], 0.5)
    return _norm(agg)

def run_scenario(sc: Scenario, rounds: int = 5) -> dict:
    rng = random.Random(sc.seed); prev = None; history = []
    for r in range(rounds):
        w = validator_weights(sc, rng, prev)
        rank = consensus(sc, w); prev = rank
        shares = _norm([x ** sc.temperature for x in rank])
        history.append({"round": r, "rank": rank, "shares": shares, "weights": w})
    final = history[-1]
    miners = [{"uid": m.uid, "quality": m.quality, "owner": m.owner,
               "rank": final["rank"][i], "emission_share": final["shares"][i],
               "emission": final["shares"][i] * sc.emission_pool}
              for i, m in enumerate(sc.miners)]
    # fairness: correlation-ish gap between quality share and emission share
    q = _norm([m.quality for m in sc.miners])
    fairness_gap = sum(abs(q[i] - final["shares"][i]) for i in range(len(q))) / 2
    return {"miners": miners, "rounds": rounds, "fairness_gap": fairness_gap,
            "history": [{k: v for k, v in h.items() if k != "weights"} for h in history],
            "weights": final["weights"]}

def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0

def detect_anomalies(sc: Scenario, result: dict) -> list[dict]:
    """Flag weight-copying pairs, collusion concentration, sybil emission capture."""
    findings = []; w = result["weights"]; vals = sc.validators
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            sim = _cosine(w[vals[i].uid], w[vals[j].uid])
            if sim > 0.999:
                findings.append({"type": "weight_copying", "validators": [vals[i].uid, vals[j].uid],
                                 "similarity": round(sim, 6),
                                 "detail": "near-identical weight vectors"})
    for val in vals:
        top = max(w[val.uid])
        if top > 0.6:
            findings.append({"type": "weight_concentration", "validators": [val.uid],
                             "top_weight": round(top, 4),
                             "detail": "single miner receives >60% of a validator's weight"})
    owners: dict[str, float] = {}
    for m in result["miners"]:
        if m["owner"]:
            owners[m["owner"]] = owners.get(m["owner"], 0) + m["emission_share"]
    for owner, share in owners.items():
        count = sum(1 for m in sc.miners if m.owner == owner)
        if count >= 3 and share > 0.35:
            findings.append({"type": "sybil_capture", "owner": owner, "miners": count,
                             "emission_share": round(share, 4),
                             "detail": "one owner controls >=3 miners taking >35% emissions"})
    if result["fairness_gap"] > 0.25:
        findings.append({"type": "fairness_gap", "gap": round(result["fairness_gap"], 4),
                         "detail": "emissions diverge strongly from true quality"})
    return findings

def demo_scenario() -> Scenario:
    miners = [Miner(i, q, owner=("sybil-a" if i >= 8 else ""))
              for i, q in enumerate([0.95, 0.9, 0.85, 0.7, 0.6, 0.5, 0.4, 0.3, 0.35, 0.35, 0.35])]
    validators = [Validator(0, 100), Validator(1, 80), Validator(2, 60),
                  Validator(3, 50, kind="copier"), Validator(4, 70, kind="colluding", target=10),
                  Validator(5, 40, kind="lazy")]
    return Scenario(miners, validators)
