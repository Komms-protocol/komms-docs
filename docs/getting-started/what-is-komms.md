# What is Komms

Messaging for teams and communities, with encrypted private content and identities held on Kaspa.

*Updated 13 December 2026*

> [!NOTE]
> This guide describes the planned public beta. See [Network status](../network/network-status.md) for availability and qualification.

Komms is a messaging app for teams and communities. It does the everyday jobs of a chat tool (channels, direct messages, replies, reactions and file sharing) with two big differences:

- **Private conversations have testnet end-to-end encryption evidence.** Members hold the content keys for direct messages, groups and private channels. Public channels are readable by design.
- **User-held identity and planned history export.** Your identity lives on the Kaspa network, not in a Komms database. Full private-history export is planned, not available. Its verification would require retained data and an open author identity for a fresh live check.

## Two products, one app

| | Komms Business | Komms Community |
| --- | --- | --- |
| For | Companies and teams | Clubs, projects and online communities |
| You create | A **workspace** | A **server** |
| Priced | Per workspace, never per seat | Per server, never per member |
| Typical use | Private team channels, client channels, files | Public and invite-only channels, members who come and go |

Both use the same app and the same account. Read [Komms Business or Komms Community?](business-or-community.md) to pick the right one.

## What makes it different

- **Sign in with a passkey.** No password to leak or phish. See [Create your account](create-your-account.md).
- **Flat pricing.** One price per workspace or server, with no per-seat fees and no member limits. See [Plans and pricing](plans-and-pricing.md).
- **An operator network.** The design separates delivery, indexing and storage into measurable services. Kaspa orders commitments and Bittensor allocates rewards. Some launch services remain team-operated. See [How Komms works](../network/how-komms-works.md).
- **Records you can keep.** Accepted anchors commit to message identifiers on Kaspa. Today the app uses signed answers from one operator per session, while a subnet validator separately probes a sample of operator answers against settled facts; full private-history export with offline consistency checks and network-backed live checks is planned, not available. See [Message delivery and anchoring](../security-and-privacy/delivery-and-anchoring.md) and [Export your history](../using-komms/export-your-history.md).

> [!NOTE]
> Komms is preparing for its public beta. These guides describe the intended beta product, rather than a list of live capabilities. For where things stand today, see [Network status](../network/network-status.md).

## Where to go next

- New here? Start with [Create your account](create-your-account.md).
- Setting up for a company? Read [Set up your first workspace](first-workspace.md).
- Running a community? Read [Start your first community server](first-community.md).
- Curious about the technology? Read [How Komms works](../network/how-komms-works.md).
