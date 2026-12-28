# FieldCheck · pre-deployment checks

Run from this directory. No credentials or connections are needed.

    python3 -B preflight.py
    python3 -B preflight.py --strict

Both commands reproduce the two HTML reports, the JSON audit and a one-round subprocess demo. If installed, the optional Bittensor SDK also processes a synthetic snapshot. Strict mode returns 2 when blocking evidence is absent. A successful ordinary run means that the checks ran. Only a reviewer can confirm a deployment. A changed artifact, failed subprocess or inconsistent SDK result fails the command.

## Evidence handling

[HackQuest](https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon) requires a live testnet subnet and Testnet NetUID for Build a Subnet, an open repository and working prototype, a video or live walkthrough, and a project overview and market pitch. See [JUDGES.md](JUDGES.md) for the pitch. The submission deadline is January 19, 2027 at 23:59 UTC+8.

The supplied files intentionally describe an **offline prototype**. Only populate them from independently observed public data. No password, wallet file, account address, private endpoint or access token belongs here.

- deployment.json records the network alias, real positive NetUID, observed active state and four public evidence links. An initial registration by itself cannot establish running status.
- public_checks.json records the public repository and walkthrough URLs, observed NetUID, observation time with time zone, block ordering, active and emission flags, distinct peer UIDs, validator permit, accepted responses and observed weight block. The extra engineering checks are internal confidence checks, not additional organizer requirements.
- A URL shape check is conservative and offline. It rejects query strings and common private or placeholder locations. It cannot determine name resolution, reachability, ownership, or whether a page actually contains relevant evidence. Confirm all submitted links signed out.
- The tool never reports a verified live result. HOLD indicates missing evidence. MANUAL_REVIEW means the supplied metadata passed local consistency checks only. Manually check that the registered subnet belongs to the team, serves the demonstrated code and remains live at submission.

## Resources checked December 28, 2026

1. The official [chain error guide](https://www.bittensor.com/docs/errors/disabled) restricts the built-in faucet to local chains compiled with the feature. [Local development](https://www.bittensor.com/docs/guides/local-development) can provide local assets, which cannot establish an entry on the public test network.
2. The [RaoFoundation testnet template](https://github.com/RaoFoundation/bittensor-subnet-template/blob/main/docs/running_on_testnet.md) points to the [Bittensor Discord channel](https://discord.com/channels/799672011265015819/830068283314929684) for requests. Availability, amounts and processing time remain unconfirmed. The public [HackQuest faucet page](https://www.hackquest.io/faucets) does not establish an allocation for this event.
3. Before any future deployment, confirm that the network is [public test](https://www.bittensor.com/docs/concepts/network), not local or finney. Check the current registration cost and chain rate limit. Get explicit authorization for any transaction. Confirm a real registration record and active status after the chain's activation delay. [Running a subnet](https://www.bittensor.com/docs/guides/subnets) distinguishes activation from emissions. Emissions alone are not proof of live status.
4. Validate peer connectivity, credentials, permit and response integrity independently. Confirm an accepted weight update for the correct subnet and block context. Store only redacted, public evidence. The bundled demonstration sends no requests outside the computer.

## Internal review against the published rubric

| Criterion | Weight | Reproducible evidence | What would strengthen the entry |
|---|---:|---|---|
| Incentive design | 30% | Clone comparison, malformed submissions, baseline withholding | Independent peer behaviors, tolerance sensitivity and hidden field cases |
| Technical execution | 25% | Typed SDK fixture, seven subprocesses and reproducible reports | Live endpoint, owner activation, authenticated responses, weight evidence |
| Market relevance | 15% | Environmental import use case and range-check baseline | Genuine operator feedback and actual review costs |
| Suitability for Bittensor | 10% | Same task and permutation controls | Compare independently built models against a single local engine |
| Scalability | 10% | Bounded local frames and measured case count | Real throughput, load profile, delivery costs and capacity limits |
| Go-to-market | 10% | Pilot design, target users and batch pricing hypothesis | Named consenting pilot or verified demand evidence |

No synthetic score is a prediction of the judges' score. No external deployment, funding or user adoption is claimed.

## Public testnet observation · 28 December 2026

A separate opt-in test read used the official SDK 11.3.18. It did not use a wallet. [Observed JSON](testnet-observation.json) records the response fields at finalized block 8,760,386 (14:41 UTC). A prior check at block 8,760,381 also reported the same registration cost.

| Public measurement | Value at that block |
|---|---:|
| Subnet registration cost | 1.000000000 test TAO |
| NetworkMinLockCost | 1,000,000,000 rao |
| StartCallDelay | 0 blocks |
| NetworkRateLimit | 720 blocks |
| TotalNetworks | 810 |

The [registration-cost read](https://www.bittensor.com/docs/query/subnet-registration-cost) is dynamic. This point-in-time quote excludes transaction fees, miner and validator registration, any stake requirements and hosting. A zero delay still requires separate activation. A rate-limit parameter is not a countdown or a confirmation that a new subnet can register. The network count does not identify an available NetUID. No subnet was registered.

Reproduce the read with the optional SDK environment. Without the flag the script exits offline. All unit tests remain offline.

    python -B testnet_read.py --live

The endpoint is fixed to the [public test endpoint](https://www.bittensor.com/docs/concepts/network). The script rejects any other resolved endpoint, disables alternate endpoints, pins the cost and storage reads to the same finalized height and prints JSON on success. It neither opens a wallet nor signs or sends transactions. Recheck near deployment. Once a real NetUID exists the [subnet start schedule](https://www.bittensor.com/docs/query/subnet-start-schedule) is the relevant per-subnet check.
