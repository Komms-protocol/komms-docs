# Export your history

The planned full private-history export and its verification limits.

*Updated 13 December 2026*

> [!NOTE]
> Full private-history export is planned, not available. Current public-channel JSON export is not a complete private-history archive. The rest of this guide describes the intended export design. See [Network status](../network/network-status.md) for availability.

Once released, full private-history export is intended to be available on every plan, including during a paid plan's read-only period. An export contains only what your device can retrieve; it cannot recreate missing messages, expired files or unavailable keys.

## What's in an export

- Messages and files available to your device
- Identity and anchor records needed to check those messages
- Each item's recorded verification result and its observation context

## Offline and fresh checks

Full private-history export and its checker are planned, not available. When built, some consistency checks are intended to work offline on the included signatures and records, while fresh checks of account authority will still require network access while the author's identity remains open.

Offline checks can test signatures and consistency against the included records only; they cannot establish today's live identity state or detect every omission from an archive. Any fresh check of live authority or anchoring depends on the network evidence available at the time. For how the app checks live answers today, see [Message delivery and anchoring](../security-and-privacy/delivery-and-anchoring.md).

Closing an identity ends fresh live-identity checks. A result recorded before closure remains an earlier observation, not proof of current state. Full private-history export is not available, so do not close an identity in reliance on that planned feature. See [Close your account](close-your-account.md).

Neither offline record checks nor fresh network checks prove delivery, exact send time, physical device or rightful key ownership.

## Backups and keys

History-backup keys derive from the device's master seed. A recovery kit contains a separate recovery secret. Recovery of identity control onto a new master seed is planned, not shipped; the kit cannot decrypt old history by itself. Restoring an old backup requires its archive key and retained data. See [Your recovery kit](../security-and-privacy/recovery-kit.md).

Workspace and server backup policies govern which conversation data clients back up. When full export is released, keep a separate export for important records and protect it: a readable export can disclose conversation content to whoever receives it.

## Limits

An export cannot recover files already deleted after a plan lapse, messages no device of yours received, or records no longer available from storage. It also cannot erase copies held by other people.
