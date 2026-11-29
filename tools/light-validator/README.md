# Komms light validator

Each invocation copies the revealed weights of UID 106 on Bittensor Finney
SN27. An empty row or a last commit more than 2,880 blocks old uses UID 203
at 100%. UID 106 cannot run this follower. The runner must have a validator
permit. The command uses weights version key 27,000,000 and refuses to run if
the subnet requires a higher key. Update the program if it reports that refusal.

## Run one round

Use Python 3.12 or 3.13 from this directory.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python light_validator.py --runner PUBLIC_HOTKEY
```

The default prints the runner, subnet, version key, target UIDs, encoded u16
weights and whether they came from the source or fallback. It opens no wallet
and writes no files. To submit once, use your own existing wallet and hotkey.

```sh
.venv/bin/python light_validator.py --runner PUBLIC_HOTKEY --apply \
  --wallet my-wallet --hotkey my-hotkey
```

The receipt is written under `~/.local/state/komms-light-validator/` before
submission and updated afterwards. Use `--receipts` to choose another directory.
Exit 0 means a dry run succeeded or the commitment was accepted on the finalized
chain. Exit 1 means a refusal, local error or finalized commitment failure.
Exit 10 means the submission outcome is not known.

## Example timer

Run as the unprivileged user who owns the wallet. Replace the paths and names.
At Finney's 12-second target, a 360-block round is about 72 minutes.

```ini
# ~/.config/systemd/user/komms-light-validator.service
[Service]
Type=oneshot
WorkingDirectory=%h/komms-light-validator
ExecStart=%h/komms-light-validator/.venv/bin/python %h/komms-light-validator/light_validator.py --runner PUBLIC_HOTKEY --apply --wallet my-wallet --hotkey my-hotkey
TimeoutStartSec=5min
```

```ini
# ~/.config/systemd/user/komms-light-validator.timer
[Timer]
OnBootSec=1min
OnUnitActiveSec=72min

[Install]
WantedBy=timers.target
```

## Limits

The timer follows wall-clock time. Each invocation makes a fresh decision from
finalized state. Freshness is measured from the Komms validator's last commit.
The 2,880-block window is eight rounds. Each miner admission restarts the Komms
validator, which needs four clean rounds before it commits again. The longer
window avoids switching to UID 203 during those routine restarts.

If the Komms validator keeps committing while its reveals fail, this program
keeps copying its last revealed row. The subnet owner watches for that.
Exit 0 on `--apply` means the commitment was accepted. The weights take effect
when the commitment is successfully revealed about two rounds later.

The command makes one SDK attempt per run. The SDK transport can resend the same
signed bytes on reconnect. The command trusts the endpoint's finality reports.
It assumes UIDs 106 and 203 stay assigned to Komms and the subnet owner.
The SDK uses u16 rounding and omits zero-weight entries. An interruption can
leave a provisional receipt.
