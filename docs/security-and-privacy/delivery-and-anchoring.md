# Message delivery and anchoring

How fast delivery differs from a later, verifiable commitment on Kaspa.

*Updated 13 December 2026*

> [!NOTE]
> This guide describes the public-beta design, not a measured production latency or availability promise. See [Network status](../network/network-status.md).

**Delivery** passes a signed message through relays to recipients. **Anchoring** records a commitment to a batch of message identifiers in a Kaspa transaction. Private message bodies stay off chain.

Delivery can happen before anchoring. A relay's acknowledgement does not establish that a recipient read the message, or that its identifier has been accepted on Kaspa. The launch mechanism has no universal recipient-delivery receipt.

## Reading the states

| State | Meaning |
| --- | --- |
| Sent | The app submitted the message to its relays |
| Received on this device | This device received the envelope; it does not establish delivery to every recipient |
| Anchor pending | The identifier is awaiting an accepted anchor |
| Anchored | The identifier is included in an accepted Kaspa anchor |

Sent and received states reflect activity on your device. Identity and anchoring status come from one session operator's signed replies, not your own node or two independent operators. See [What verification requires](#what-verification-requires).

## Sponsorship and waiting

The base launch policy allows a sponsored anchor on a four-hour gap, with a bounded allowance for additional sponsored spends inside that gap. Membership, key or moderation changes can consume that allowance. They do not all receive an unlimited fee exemption.

If the allowance is exhausted, the app must wait or offer a user-paid transaction through the [wallet](../using-komms/wallet.md). Actual acceptance also depends on node policy, block capacity, fees and connectivity. The four-hour gap is a policy, not a deadline guarantee.

A sponsored batch holds at most 100 identifiers, including any history-segment identifier. Relays also bound unanchored traffic. Reaching a bound can delay further delivery or require an anchor; it does not establish that all pending messages are durable.

A lost device, abandoned pending batch or key superseded before anchoring can leave a delivered message outside canonical history. Keep recovery and [backup](recovery-kit.md) limits in mind.

## Agreed order

The canonical history uses Kaspa's accepted anchor order and the message relationships defined by the protocol. It does not trust device clocks. The app can preserve the order already displayed to a reader; that display order is separate from a later canonical check.

## What verification requires

Each session picks one operator at random for identity and chain answers, switching if it fails. The app checks that each reply is signed by that operator, keeps private messages encrypted between participants, and checks message signatures against the owner key that operator supplied. It does not rebuild chain history, require two operators to agree, or re-prove every refresh.

Separately, a subnet validator probes operator answers against settled chain and identity facts (username, identity and live status). Under the current verification rule, a signed contradiction is a fault that removes that operator's admission for that scoring period. Today this runs on one team-operated testnet validator sampling a small set of settled open identities each period; unsigned, invalid-signature or missing replies count as unavailable rather than faults, and closed identities are not sampled.

Until a fault is recorded, the operator you asked can return a wrong owner key or payment coin, or report an unaccepted batch as accepted. New devices and new conversation members read forward only from when they joined. Fresh checking ends when an author's identity closes; old saved observations are not fresh proof. See [Export your history](../using-komms/export-your-history.md) and [What Komms runs](../network/what-we-run.md).

An accepted Kaspa anchor records a signed commitment in an identity's history. In the app, a signed operator reply identifies who reported that status and owner key; it is not an independent chain proof from your own node. Neither anchoring nor an in-app check proves delivery, which device signed, exact message time, or that the key holder was the rightful owner.
