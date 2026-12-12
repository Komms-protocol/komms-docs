# Mining on Komms

What a Komms miner provides, how work is measured and what an operator must qualify before serving users.

*Updated 11 December 2026*

> [!NOTE]
> Miner onboarding on Kaspa Testnet 10 is open from 11 December 2026. See [Apply](#apply) before you send funds or register a hotkey. [Network status](../network/network-status.md) records readiness.

## The work

A miner runs a Kaspa node and Komms services. The architecture separates **indexing**, **storage** and **serving** so each capability can be measured. Proving and paid RPC are roadmap work.

The initial incentive stage scores index correctness. Storage and serving receive no score until their own probes and budgets are enabled and qualified. Running extra software is not, by itself, evidence of rewarded work.

Validators compare answers with their own Kaspa nodes and use bounded probes. A miner must provide correct data, persist required state and recover without silently losing accepted work.

## Rewards and costs

Bittensor emissions reward measured work according to validator weights and chain rules. The planned launch programme would separately audit sponsored Kaspa costs and repay accepted claims in alpha from an operator-program pot. Operating repayments have not been established. A probe stipend is also separate from customer demand. See [Incentives and funding](../network/incentives.md).

Miner emissions on subnet 27 are 100% burned today. Emissions, alpha price, claim acceptance and liquidity are variable. Komms does not promise a fixed return, cost coverage or repayment from emissions. Operators need a spending limit, a funded Kaspa wallet and enough resources to remain online while claims are reviewed.

## What turnkey setup must cover

The release package must pin its source and binaries, verify prerequisites and explain every action before starting a spending service. It must support:

- A synced Kaspa node and verified network selection
- Hotkey registration and endpoint publication on the intended Bittensor network
- Explicit activation state, persistent index and broadcast data, and bounded sponsor spending
- Export of auditable sponsored-cost claims without exposing private keys
- Health checks, actionable logs, upgrades, restart and host-loss restoration

A binary being present is not an upgrade check. A fresh database starting successfully is not proof that the previous host's accepted work was restored. Qualification must exercise those cases.

The [operator guide](https://front.komms.app/miner/guide.md) lists the hardware, firewall rules, supported system and exact installation commands. Kaspa node synchronisation can take hours; installation completion is not node readiness.

## Apply

Follow the [operator guide](https://front.komms.app/miner/guide.md) to install miner release 1.0.18 on Kaspa Testnet 10 and sync it. A new miner is admitted without the serve role at first and is promoted to serve after it passes the checks the guide lists.

Run `sudo komms-miner name` and follow the Permanent name section of the
[operator guide](https://front.komms.app/miner/guide.md). Configure Caddy and
confirm HTTPS works once the permanent name points to your server. The
validator checks that endpoint before probation starts.

Anyone can register a hotkey on subnet 27. Admission is automatic: the Komms validator finds your miner from its axon, admits it on probation and promotes it to serve after three consecutive qualifying rounds. Each qualifying round includes index and submit checks and requires every sampled serving check to pass. The dashboard can show `Registered` during probation. Places are limited to 20 miners in total, one new miner per 24 hours and one miner per coldkey, so check the current count on the [miner dashboard](https://miners.komms.app) before you pay for registration. Open your miner's ports 18080, 18081 and 18083 to the Komms validator at 152.53.81.189 only. Port 18083 is for storage checks. The [miner guide](https://front.komms.app/miner/guide.md) shows how. For help, say hello in the [official Komms channel on the Bittensor Discord](https://discord.com/channels/799672011265015819/1537190259748507748). We help you set up a Komms account and continue in an encrypted Komms chat. You never need to share personal contact details, and never post seeds, keys or wallet files. The [subnet website](https://komms.app/subnet) provides the project overview; it is not an installer or registration instruction.
