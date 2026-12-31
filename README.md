# SubnetSim — incentive-mechanism stress tester for Bittensor subnets

Subnet owners usually discover weight-copying, collusion and Sybil capture
*after* launch, when emissions are already leaking. SubnetSim lets you
simulate miners and validators locally — including adversarial ones — and
see who actually gets paid before you deploy.

Built for the **2026 Bittensor Global Hackathon, Track 2: Tools and
Infrastructure** (testing frameworks). All code is new, written during the
hackathon; no pre-existing project.

## Quick start (zero dependencies, Python ≥ 3.10)

```bash
PYTHONPATH=src python3 -m subnet_sim.cli demo --html report.html
PYTHONPATH=src python3 -m subnet_sim.cli run examples/collusion.json
# or: pip install . && subnet-sim demo
```

The demo pits 8 honest miners and a 3-miner Sybil cluster against honest,
weight-copying, colluding and lazy validators. A quality-0.35 miner backed
by a colluding validator jumps to #4 in emissions — and the detector flags
the concentration.

## What it does

- **Adversary archetypes**: honest, weight-copier (mirrors last round's
  consensus), colluding (funnels weight to one miner), lazy (uniform),
  Sybil clusters (one owner, many miners).
- **Simplified Yuma-style consensus**: stake-weighted aggregation with
  per-validator influence clipping, rank → emission shares with a tunable
  temperature, multi-round evolution (copiers chase consensus).
- **Fairness gap**: distance between emission shares and true-quality
  shares — one number for "is my mechanism paying for quality?"
- **Anomaly detection**: near-identical weight vectors (copying), >60%
  single-miner weight concentration (collusion), one owner taking >35%
  of emissions via ≥3 miners (Sybil capture).
- **Reports**: terminal table, JSON findings, self-contained HTML report.
- **Deterministic**: seeded RNG — same scenario, same result, CI-friendly.

## Scenario format

See `examples/collusion.json`: miners (`uid`, true `quality`, optional
`owner`), validators (`uid`, `stake`, `kind`, optional `target`/`noise`),
plus `temperature`, `seed`, `emission_pool`.

## Tests

```bash
PYTHONPATH=src:tests python3 -c "import test_engine as t; [getattr(t,n)() for n in dir(t) if n.startswith('test_')]"
# or: python3 -m pytest tests -q
```

5 tests: emission conservation, best-miner-wins, honest fairer than
adversarial, collusion flagged, seed determinism.

## Honest limitations

This is a transparent, simplified model for pre-launch mechanism design —
not a replica of on-chain Yuma consensus (no bonds, dividends, or tempo
mechanics yet), and it does not connect to a live subnet. Roadmap: bond/
dividend modelling, importing real metagraph weights, parameter sweeps
over temperature and clipping thresholds.

## Who it's for / go-to-market

New subnet teams (the hackathon's Track 1 cohort is the first audience),
validator operators auditing weight behaviour, and mechanism designers who
want a regression test for incentive changes. Free open-source core;
hosted scenario library and metagraph import as the paid layer later.

MIT licensed.
