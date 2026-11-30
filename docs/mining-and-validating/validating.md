# Validating on Komms

How validators check service and what independent operation must demonstrate.

*Updated 29 November 2026*

> [!NOTE]
> General validator onboarding is not open yet. The initial mechanism and operator package still need qualification. See [Network status](../network/network-status.md).

## Validator responsibilities

Validators derive a chain view from their own Kaspa node, probe miner capabilities, audit sponsored costs and publish Bittensor weights. They do not serve ordinary user requests.

The initial scoring stage is index-only. Storage, serving and later proving require their own qualified probes before receiving credit. Claims of measured work need reproducible inputs, probe results and the resulting weights.

A cost auditor must compare a claim with node-derived transactions, fees, eligibility and limits. The claimant's own ledger is not sufficient independent evidence.

## Independence and influence

Independent validation requires a second, independently operated validator that scores miners itself. None operates yet. Running the light validator is not that: it copies the Komms validator's weights, so it spreads one validator's scoring across more stake. When an independent validator arrives, a miner's reward rests on more than one operator's measurements. Common-control declarations and separate hosts help review ownership, but neither proves independence by itself.

A validator must not score a miner that shares its keys or its reward group, and the Komms validator gives such a miner no weight. Some admitted miners are run personally by people who work on Komms, on their own keys and separate hosts. The Komms validator scores those by the same rules as every other admitted miner, with no reserved share and no cap. That is common control, and it remains a limit until an independent validator scores the same miners. Operating keys, node access, administration and scoring must be separated in practice. Bittensor's stake and weight rules still determine each validator's influence; adding a second validator does not guarantee balanced power or prevent collusion.

## Before publishing weights

The release must identify the intended network and subnet, reproduce scores from recorded inputs, bound sponsorship and stipend budgets, handle unavailable or dishonest miners and show how operators recover after interruption. Weight publication must be explicitly enabled after those checks; ordinary installation should not publish it.

## Light validator for subnet 27

Validators already registered on Bittensor mainnet subnet 27 can run the [Komms light validator](../../tools/light-validator/README.md) in place of a weight job that puts all weight on UID 203. Once a round it reads the weights last revealed by the Komms validator (UID 106) and sets the same weights with the operator's own hotkey. It runs no Kaspa node, keeps no index and probes no miner. Its default mode is a dry run that prints the exact weight set, opens no wallet and writes no files.

The light validator does not score miners and is not independent validation. Every validator that runs it copies one validator's row, so the Komms validator's measurements decide those weights. If the Komms validator's last commit is more than 2,880 blocks old, about eight rounds, the program sets UID 203 at 100%. The program's README lists its other limits.

Some admitted miners are run personally by people who work on Komms and are scored by the same rules as every other admitted miner, as set out under [Independence and influence](#independence-and-influence). Independent scoring needs outside validators running the full operator package, which is not open yet.

## Get involved

Contact [info@komms.app](mailto:info@komms.app) with your validator experience and proposed independent operating arrangement. Do not send private key material. Read [Incentives and funding](../network/incentives.md) and [What Komms runs](../network/what-we-run.md) before committing resources.
