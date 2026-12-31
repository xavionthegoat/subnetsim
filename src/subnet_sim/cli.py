"""CLI: subnet-sim demo | run scenario.json [--html report.html]"""
from __future__ import annotations
import argparse, json, sys
from .engine import Miner, Validator, Scenario, run_scenario, detect_anomalies, demo_scenario
from .report import render_html

def load(path: str) -> Scenario:
    d = json.load(open(path))
    return Scenario(
        miners=[Miner(m["uid"], m["quality"], m.get("owner", "")) for m in d["miners"]],
        validators=[Validator(v["uid"], v["stake"], v.get("kind", "honest"),
                              v.get("target"), v.get("noise", 0.05)) for v in d["validators"]],
        temperature=d.get("temperature", 1.0), seed=d.get("seed", 7),
        emission_pool=d.get("emission_pool", 1000.0))

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="subnet-sim",
        description="Stress-test a Bittensor subnet incentive mechanism locally.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo", help="run the built-in adversarial demo scenario")
    d.add_argument("--html", help="also write an HTML report here")
    r = sub.add_parser("run", help="run a scenario JSON file")
    r.add_argument("scenario"); r.add_argument("--html"); r.add_argument("--rounds", type=int, default=5)
    a = p.parse_args(argv)
    sc = demo_scenario() if a.cmd == "demo" else load(a.scenario)
    result = run_scenario(sc, rounds=getattr(a, "rounds", 5))
    findings = detect_anomalies(sc, result)
    print(f"{'uid':>4} {'quality':>8} {'rank':>8} {'emission':>10}  owner")
    for m in sorted(result["miners"], key=lambda x: -x["emission"]):
        print(f"{m['uid']:>4} {m['quality']:>8.2f} {m['rank']:>8.4f} {m['emission']:>10.2f}  {m['owner']}")
    print(f"\nfairness_gap={result['fairness_gap']:.4f}  (0 = emissions track true quality)")
    print(f"anomalies: {len(findings)}")
    for f in findings:
        print(" -", json.dumps(f))
    if a.html:
        open(a.html, "w").write(render_html(sc, result, findings))
        print(f"HTML report -> {a.html}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
