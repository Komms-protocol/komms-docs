"""Follow the Komms validator's revealed weights on Bittensor Finney SN27."""
import os
import sys

sys.dont_write_bytecode = True
os.environ.update(PYTHONDONTWRITEBYTECODE="1", READ_ONLY="1", NO_CACHE="1", BT_NO_PARSE_CLI_ARGS="true")
for setting in ("DEBUG", "TRACE", "INFO", "RECORD_LOG", "LOGGING_DIR", "ENABLE_THIRD_PARTY_LOGGERS"):
    os.environ.pop(f"BT_LOGGING_{setting}", None)

import argparse
import asyncio
import json
from pathlib import Path
import tempfile
import uuid

import bittensor as bt
from bittensor.utils.weight_utils import convert_and_normalize_weights_and_uids

NETUID = 27
VERSION_KEY = 27_000_000
FINNEY_GENESIS = "0x2f0555cc76fc2840a25a6ea3b9637146806f1f44b090c175ffde2a7e5ab36c03"
SOURCE_UID = 106
FALLBACK_UID = 203
MAX_AGE = 2_880


class Refused(Exception):
    pass


async def storage(chain, head, key, *params):
    value = await chain.query_subtensor(key, params=list(params), block_hash=head)
    return getattr(value, "value", value)


async def plan(chain, runner):
    genesis = await chain.substrate.rpc_request("chain_getBlockHash", [0])
    if genesis.get("result") != FINNEY_GENESIS:
        raise Refused("endpoint is not Finney")
    head = await chain.substrate.get_chain_finalised_head()
    minimum_key = await storage(chain, head, "WeightsVersionKey", NETUID)
    if minimum_key > VERSION_KEY:
        raise Refused(f"SN27 requires weights version key {minimum_key}. Update the Komms light validator.")
    uid = await chain.get_uid_for_hotkey_on_subnet(runner, NETUID, block_hash=head)
    if uid is None:
        raise Refused("runner hotkey is not registered on SN27")
    if uid == SOURCE_UID:
        raise Refused("runner is UID 106 and cannot follow itself")

    permits = await storage(chain, head, "ValidatorPermit", NETUID)
    if not permits or uid >= len(permits) or permits[uid] is not True:
        raise Refused("runner hotkey has no validator permit on SN27")

    height = await chain.substrate.get_block_number(head)
    row = await storage(chain, head, "Weights", NETUID, SOURCE_UID)
    updates = await storage(chain, head, "LastUpdate", NETUID)
    if row is None:
        raise Refused("source weights unavailable")
    last_update = updates[SOURCE_UID]
    fallback = not row or height - last_update > MAX_AGE
    uids, weights = map(list, zip(*([(FALLBACK_UID, 65535)] if fallback else row), strict=True))
    encoded_uids, encoded_weights = convert_and_normalize_weights_and_uids(uids, weights)
    preview = dict(netuid=NETUID, version_key=VERSION_KEY, runner=runner,
                   mode="fallback" if fallback else "copy", uids=encoded_uids, weights=encoded_weights,
                   finalized_block=height, finalized_hash=head, source_last_update=last_update)
    return preview, uids, weights


def write_receipt(path, record):
    # Commit the receipt before submission and replace it atomically on readback.
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".receipt-")
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(record, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        Path(temporary).unlink(missing_ok=True)


async def submit(chain, wallet, uids, weights):
    response = await asyncio.wait_for(chain.set_weights(
        wallet=wallet, netuid=NETUID, uids=uids, weights=weights, version_key=VERSION_KEY,
        max_attempts=1, mev_protection=False, wait_for_inclusion=True, wait_for_finalization=True,
    ), timeout=240)
    receipt = response.extrinsic_receipt
    if receipt is None:
        return dict(outcome="not known")
    result = dict(outcome="not known", block_hash=receipt.block_hash, extrinsic_hash=receipt.extrinsic_hash)
    if receipt.finalized is not True or not receipt.block_hash:
        return result

    events = await receipt.triggered_events
    terminals = [event["event_id"] for item in events if (event := item["event"])["module_id"] == "System"
                 and event["event_id"] in ("ExtrinsicSuccess", "ExtrinsicFailed")]
    if terminals == ["ExtrinsicSuccess"]:
        result["outcome"] = "commitment finalized"
    elif terminals == ["ExtrinsicFailed"]:
        result["outcome"] = "commitment failed"
    return result


async def run(args):
    if args.network != "finney" or args.netuid != NETUID:
        raise Refused("only Finney SN27 is supported")
    if args.apply and not (args.wallet and args.hotkey):
        raise Refused("--apply requires --wallet and --hotkey")

    async with bt.AsyncSubtensor(network="finney") as chain:
        preview, uids, weights = await plan(chain, args.runner)
        if not args.apply:
            print(json.dumps(preview))
            return 0

        wallet = bt.Wallet(name=args.wallet, hotkey=args.hotkey, path=str(args.wallet_path.expanduser()))
        if wallet.hotkey.ss58_address != args.runner:
            raise Refused("wallet hotkey does not match the runner address")

        directory = args.receipts.expanduser()
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        path = directory / f"{uuid.uuid4().hex}.json"
        record = dict(preview, outcome="not known")
        write_receipt(path, record)
        print(json.dumps(dict(preview, receipt=str(path))), flush=True)
        try:
            result = await submit(chain, wallet, uids, weights)
        except Exception as error:
            result = dict(outcome="not known", error=type(error).__name__)
        record.update(result)
        print(record["outcome"], flush=True)
        write_receipt(path, record)
        return {"commitment finalized": 0, "commitment failed": 1, "not known": 10}[record["outcome"]]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", required=True, help="public SS58 hotkey address")
    parser.add_argument("--network", default="finney")
    parser.add_argument("--netuid", type=int, default=NETUID)
    parser.add_argument("--apply", action="store_true", help="sign and submit one weight set")
    parser.add_argument("--wallet")
    parser.add_argument("--hotkey")
    parser.add_argument("--wallet-path", type=Path, default=Path("~/.bittensor/wallets"))
    parser.add_argument("--receipts", type=Path, default=Path("~/.local/state/komms-light-validator"))
    try:
        return asyncio.run(run(parser.parse_args(argv)))
    except Refused as error:
        print(f"Refused: {error}", file=sys.stderr)
    except Exception as error:
        print(f"Validator error: {type(error).__name__}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
