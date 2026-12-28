# FieldCheck • sensor quality lab

[2026 Bittensor Global Hackathon](https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon) · Build a Subnet candidate. Offline prototype. All sensor observations are synthetic. The separately archived [public network quote](testnet-observation.json) is an anonymous read, not a deployment. An [optional Bittensor SDK bridge](SDK.md) uses synthetic records. No wallet, live testnet peers, NetUID, public deployment or rewards. See [judging and market summary](JUDGES.md).

[Watch the 61-second walkthrough (MP4, English captions, silent)](https://thankcoom.github.io/fieldcheck-subnet/demo.mp4) · [Open the interactive demo](https://thankcoom.github.io/fieldcheck-subnet/) · [Compare simulated miners](https://thankcoom.github.io/fieldcheck-subnet/league.html)

## Try it

Open index.html without installing anything. From this directory, Python 3.9+ reproduces the report without third-party dependencies.

    python3 -B -m unittest -v
    python3 -B fieldcheck.py --seed 28 --size 40

Change the seed to generate an independent synthetic batch. The command replaces index.html in the current folder. Choose a reference class and toggle disagreements. The paired value is an independent reference thermometer reading. Truth identifies the injected condition and stays outside the miner input. Red cells mark missed classifications.

## What the evaluator measures

The buyer is an environmental data team importing mixed field logs. The proposed commodity is a review queue of suspect readings with explicit reason codes. An operator can investigate a missing value, Fahrenheit unit, tenfold scale error or conflicting sensor before editing an observation. No source value is silently changed.

The validator generates paired Celsius records with a small difference, then injects one known defect into selected rows. Every simulated miner sees the same inputs. Require exactly one permitted label per ID. Reject missing, repeated, malformed and extra IDs. The F1 for a class equals twice its correct count divided by its predicted count plus actual count. Average the five scores equally. This makes ignoring every rare defect a poor strategy even when most rows are clean.

| Seed 28 · 40 records | Accuracy | Macro F1 |
|---|---:|---:|
| Always clean | 60% | 15.0% |
| Range check | 70% | 38.5% |
| Paired sensor | 100% | 100% |

**Failure case.** Shift only the reference by +5 °C and repeat. The paired method scores 40% macro F1. These simple heuristics know the generator's assumptions. A perfect score here says nothing about unseen field data. No live model, field accuracy, customer adoption or validator economics have been demonstrated.

## Path to a competitive subnet

A data team could compare a rules engine, time-series model and independent regional calibrators on identical blind batches. Each should beat the existing local rule on real held-out faults before distributed inference earns a role. The next study would separate sites and dates, inject mixed faults and include difficult clean examples. A technical pilot would measure review time and false alarms per thousand records against the team's current process. A paid batch audit is a possible revenue model, subject to genuine pilot evidence.

Public seeds and the visible generator are for reproducibility. They are unsuitable for private incentives. For an actual subnet use fresh validator-held reference batches, compare errors across validators, bound response time and size, and track repeated unusual error patterns for human investigation. Equal answers alone would not establish collusion. The prototype runs trusted local subprocesses. It does not authenticate callers, deduplicate identities, sandbox untrusted code, publish weights or prevent validators from leaking labels.

**Disclosure.** Codex assisted with research, code, copy and offline tests. Synthetic fixtures were created for this project. The original software and documentation are shared under the [MIT License](LICENSE). No on-chain rewards or production performance are claimed.

## Reproducible validator trial

Start with [league.html](league.html) and switch the peer or seed to inspect individual outcomes. The smaller [single-batch exercise](index.html) uses one clean reference and a different threshold, so compare only the runs within each experiment. Verify the supplied artifacts without rewriting them.

    python3 -B verify.py
    python3 -B -m unittest -v

To regenerate the default reports from this directory run the following commands in order.

    python3 -B fieldcheck.py
    python3 -B league.py
    python3 -B presentation.py

The Python validator invokes seven copies of the bundled miner program as separate subprocesses. Each reads JSON lines on standard input and returns one response per round. The validator checks the round and complete answer set, remaps per-peer row aliases, then scores in canonical order. Each response has a 64 KiB validation limit and each process has a 10-second timeout for the whole trial. Output is buffered before validation. Only run these trusted bundled examples. This is not a sandbox for external submissions.

**Protocol** — A request has a round string and a list of rows. Each row includes a peer-specific ID, three reference temperatures in °C, the sensor reading and its reported unit. A response has the same round identifier and a list of [row ID, label] pairs. Expected labels stay in the validator. Public deterministic aliases catch stale and misrouted messages but provide no authentication or secrecy.

**Matched experiment** — Seeds 300 through 309 produce 10 independent batches of 100 synthetic readings. Each batch is reused under three reference conditions. Add independent uniform noise of ±1.8 °C to each reference, then offset zero, one or two references by +5 °C. Each record is evaluated repeatedly. There are 1,000 distinct source readings, 3,000 scenario rows, 210 peer-round records and 21,000 requested labels. Repeated scenarios are correlated. The model and evaluation assumptions were designed together. This is a mechanism demonstration, not a clinical or environmental accuracy estimate.

| Policy | No shift | One shifted | Two shifted | Utility |
|---|---:|---:|---:|---:|
| Always clean | 15.00% | 15.00% | 15.00% | 15.00% |
| Range check | 38.45% | 38.45% | 38.45% | 38.45% |
| One reference | 95.32% | 45.35% | 45.35% | 53.68% |
| Median of three | 99.04% | 96.55% | 47.50% | 64.27% |

**Incentives** — Utility equally weights mean performance across scenarios and the worst scenario mean. An incomplete run is excluded. A failed range control or no improvement leaves the entire budget unallocated. For each eligible peer, measure positive utility above the range control. Sort peers by utility, then by name. Pool each output vector with the first existing group leader within 0.5% mismatched labels. Each group's budget is proportional to its largest advantage. Members split it in proportion to their own advantages. These are local research shares only. They have not been accepted by Bittensor consensus.

**Ablation** — Re-run with only the first four peers. The median policy receives 62.90% of the illustrative budget. Add another exact median policy, a variant changing one answer in the entire evaluation, and a peer skipping a row every round. The three matching peers jointly receive 62.90% and the incomplete peer zero. These results are checked by the report generator and unit tests. The example does not prove resistance to arbitrary identities or strategic behavior. This grouping can dilute genuine independent implementations and is sensitive to threshold selection. Strict completeness also penalizes network faults. Before live use, compare multiple tolerance settings and independently reviewed field cases. Leave weight publication disabled until these tradeoffs are resolved.

**Operational boundary** — deployment.json holds empty deployment metadata. verify.py reports missing evidence even when local tests pass. It cannot attest to a live deployment. Never put secrets or private endpoint URLs there.

## Review before deployment

See [deployment checks](DEPLOYMENT.md) for the published judging criteria, eligibility evidence, and limitations. Run `python3 -B preflight.py` for a credential-free review. The current HOLD state is intentional. This preview contains no chain registration. It is intended for local evaluation only.
