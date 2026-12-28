# FieldCheck · Catch sensor faults before they reach a dashboard

**Build a Subnet · Technical preview · Public testnet deployment pending**

An environmental data engineer receives a reading of 220 °C from a station whose neighbours report 22 °C. Should they divide the number by ten, discard the reading, or ask the station operator? FieldCheck proposes a market for a reviewable answer. Competing miners flag suspect rows and assign one of five reasons. The data owner retains the original measurement and decides whether to correct it.

## A two-minute judge walkthrough

| Time | Action | Evidence |
|---|---|---|
| 0–20 s | Open [single-batch demo](index.html), choose scale and show disagreements. | A range rule notices an extreme value but misses its likely cause. A miner that marks every row clean scores 60% accuracy and only 15% macro F1. |
| 20–50 s | Open [validator trials](league.html). Compare one shifted reference with two. | A three-reference median scores 96.55% macro F1 with one drift and 47.50% with two. Correlated reference failures are a reason to require review. |
| 50–75 s | Select the miner dropping one row. Inspect a rejected round and the reward table. | Its batch fails completeness checks. An exact copy and one changed answer leave the median group's combined simulation share at 62.90%. |
| 75–100 s | In the optional SDK environment, run `python -B sdk_demo.py`. | Real SDK classes carry a synthetic peer record. The validator sends 100 records without answers to a local process. It scores 93% accuracy and 93.58% macro F1 on this one seed. |
| 100–120 s | Run `python -B verify.py`. | The 210 audit rows and three artifacts reproduce. Chain deployment evidence remains missing. |

## How the incentive works · 30%

Each validator holds the labels and scores a complete set of answers on five equally weighted classes. The validator averages performance across operating conditions and the weakest condition, weighting each half. Only improvement above a fixed range check earns a simulated share. Incomplete runs receive zero. If the control fails, the validator withholds all shares.

Exact copies and variants within 0.5% disagreement of a group's leading vector compete for one group budget. That threshold is experimental. Independent good miners may agree. Deliberately more distant copies may escape grouping. Before live weight publication, validate the tolerance on independent sites and measure how often legitimate methods are grouped together.

## Technical evidence · 25%

The main trial compares seven local subprocesses over ten matched batches and three noise conditions. The [audit](evidence.json) covers 1,000 unique synthetic observations and 21,000 requested labels. No real weather observations were used. A separate framed protocol checks message size, version, peer ID, row completeness, units and finite values. The optional [SDK bridge](SDK.md) consumes the current metagraph shape. It does not authenticate remote peers, certify registration or publish weights.

## Need and market · 15%

The initial user is the engineer maintaining a multi-station environmental data import. Their current alternatives include per-field range checks and manual review. A reason-specific queue could reduce the time spent finding source-system faults. The first market measurement should count reachable operators, stations per operator, monthly import volume and willingness to pay per reviewed batch. Customer demand and market size have not yet been measured.

## Why Bittensor · 10%

A regional calibrator, a temporal model and a rules engine can make different mistakes. A subnet would let new specialists compete against the same held-out cases without requiring the operator to choose a vendor first. This is worth pursuing only if independent miners lower review cost or catch more verified faults than one local model. The current trial shows the value of additional reference signals. It has yet to prove the benefit of decentralization.

## Sustainability and distribution · 20%

Offer an opt-in pilot to teams maintaining open environmental datasets. Start with read-only CSV audits, publish a reproducible benchmark and invite a second team to evaluate a different site. Compare time to triage, confirmed defects per thousand rows and incorrect interventions against existing checks. Separate sites and time periods between development and evaluation.

Pilot pricing would be per audited batch. Measure compute, transport and human verification costs before setting a price. Continue only if a real customer values the service above these costs without emissions. A first deployment should cap batch size, withhold ambiguous labels for expert review and keep raw sensitive locations private.

**Disclosure** — Codex assisted with research, implementation, experiments and drafting. All reported performance is measured on generated data. No customer, revenue, live subnet, testnet NetUID or on-chain reward is claimed.
