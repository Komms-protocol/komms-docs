from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import light_validator as lv
from bittensor.core.extrinsics.asyncex import weights as sdk_weights

RUNNER = "5E2LP6EnZ54m3wS8s1yPvD5c3xo71kQroBw7aUVK32TKeZ5u"
HEAD = "0x" + "a" * 64
INCLUDED = "0x" + "b" * 64
EXTRINSIC = "0x" + "c" * 64


class ChainReceipt:
    block_hash = INCLUDED
    extrinsic_hash = EXTRINSIC

    def __init__(self, result):
        self.result = result
        self.finalized = result != "unfinalized"

    @property
    async def is_success(self):
        return self.result == "success"

    @property
    async def error_message(self):
        return {"type": "System", "name": "BadOrigin", "docs": ["fixture"]}

    @property
    async def total_fee_amount(self):
        return 0

    @property
    async def triggered_events(self):
        event = {"success": "ExtrinsicSuccess", "failure": "ExtrinsicFailed",
                 "unfinalized": "ExtrinsicSuccess"}.get(self.result)
        return [{"event": {"module_id": "System", "event_id": event}}] if event else []


class Chain:
    set_weights = lv.bt.AsyncSubtensor.set_weights
    sign_and_send_extrinsic = lv.bt.AsyncSubtensor.sign_and_send_extrinsic

    def __init__(self):
        self.substrate = self
        self.genesis = lv.FINNEY_GENESIS
        self.runner_uid = 4
        self.permit = True
        self.row = [(7, 300), (11, 100)]
        self.age = 2880
        self.minimum_key = 200
        self.result = "success"
        self.submissions = []
        self.calls = []
        self.receipts = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    async def rpc_request(self, method, args):
        assert (method, args) == ("chain_getBlockHash", [0])
        return {"result": self.genesis}

    async def get_chain_finalised_head(self):
        return HEAD

    async def get_block_number(self, block_hash):
        assert block_hash == HEAD
        return 5000

    async def get_uid_for_hotkey_on_subnet(self, runner, netuid, *, block_hash=None):
        assert (runner, netuid) == (RUNNER, 27)
        assert block_hash in (HEAD, None)
        return self.runner_uid

    async def query_subtensor(self, name, params, *, block_hash):
        assert params[0] == 27 and block_hash == HEAD
        if name == "Weights":
            assert params == [27, 106]
            return SimpleNamespace(value=self.row)
        assert params == [27]
        if name == "LastUpdate":
            return SimpleNamespace(value=[0] * 106 + [5000 - self.age])
        if name == "ValidatorPermit":
            return SimpleNamespace(value=[self.permit] * 107)
        if name == "WeightsVersionKey":
            return SimpleNamespace(value=self.minimum_key)
        raise AssertionError(name)

    async def commit_reveal_enabled(self, *, netuid):
        assert netuid == 27
        return True

    async def blocks_since_last_update(self, netuid, uid):
        return 360

    async def weights_rate_limit(self, netuid):
        return 100

    @property
    async def block(self):
        return 5001

    async def get_subnet_hyperparameters(self, netuid, *, block):
        return SimpleNamespace(commit_reveal_period=2)

    async def get_epoch_schedule_state(self, netuid, *, block):
        return SimpleNamespace(last_epoch_block=4800, pending_epoch_at=0, subnet_epoch_index=13,
                               tempo=360, blocks_since_last_step=201, current_block=5001)

    async def compose_call(self, **data):
        self.calls.append(data)
        return data

    async def get_account_next_index(self, address):
        assert address == RUNNER
        return 1

    async def create_signed_extrinsic(self, **kwargs):
        return "fixture signed bytes"

    async def submit_extrinsic(self, **kwargs):
        path, = self.receipts.glob("*.json")
        self.submissions.append((kwargs, json.loads(path.read_text())))
        return ChainReceipt(self.result)


class LightValidatorTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.receipts = Path(self.folder.name) / "receipts"
        self.chain = Chain()
        self.chain.receipts = self.receipts

    def call(self, *args, apply=False, address=RUNNER):
        stdout, stderr = io.StringIO(), io.StringIO()
        command = ["--runner", RUNNER, "--receipts", str(self.receipts), *args]
        if apply:
            command += ["--apply", "--wallet", "local", "--hotkey", "validator"]
        hotkey = SimpleNamespace(ss58_address=address, public_key=b"fixture")
        with patch.object(lv.bt, "AsyncSubtensor", return_value=self.chain) as connect, \
                patch.object(lv.bt, "Wallet", return_value=SimpleNamespace(hotkey=hotkey)) as wallet, \
                patch.object(sdk_weights.ExtrinsicResponse, "unlock_wallet", return_value=SimpleNamespace(success=True)), \
                patch.object(sdk_weights, "get_encrypted_commit_v2", return_value=(b"ciphertext", 800)) as encode, \
                redirect_stdout(stdout), redirect_stderr(stderr):
            code = lv.main(command)
        return SimpleNamespace(code=code, output=stdout.getvalue(), error=stderr.getvalue(),
                               connect=connect, wallet=wallet, encode=encode)

    def test_empty_and_stale_rows_use_full_fallback(self):
        for row, age in (([], 1), ([(7, 65535)], 2881)):
            with self.subTest(row=row, age=age):
                self.chain.row, self.chain.age = row, age
                call = self.call()
                self.assertEqual(call.code, 0, call.error)
                decision = json.loads(call.output)
                self.assertEqual((decision["mode"], decision["uids"], decision["weights"]),
                                 ("fallback", [203], [65535]))
                call.wallet.assert_not_called()

    def test_fresh_multi_uid_row_copies_proportions_at_age_boundary(self):
        self.chain.minimum_key = 27_000_000
        call = self.call()
        self.assertEqual(call.code, 0, call.error)
        decision = json.loads(call.output)
        self.assertEqual((decision["mode"], decision["uids"], decision["weights"]),
                         ("copy", [7, 11], [65535, 21845]))
        self.assertEqual((decision["netuid"], decision["version_key"], decision["runner"]),
                         (27, 27_000_000, RUNNER))
        call.wallet.assert_not_called()
        self.assertFalse(self.receipts.exists())

    def assert_apply_result(self, sdk_result, outcome, exit_code):
        self.chain.result = sdk_result
        call = self.call(apply=True)
        self.assertEqual(call.code, exit_code, call.error)
        self.assertEqual(call.output.splitlines()[-1], outcome)
        self.assertEqual(len(self.chain.submissions), 1)
        arguments, provisional = self.chain.submissions[0]
        self.assertTrue(arguments["wait_for_finalization"])
        self.assertEqual(provisional["outcome"], "not known")
        self.assertEqual(provisional["weights"], call.encode.call_args.kwargs["weights"])
        self.assertEqual(provisional["uids"], call.encode.call_args.kwargs["uids"])
        self.assertEqual(call.encode.call_args.kwargs["version_key"], 27_000_000)
        self.assertEqual(self.chain.calls[0]["call_function"], "commit_timelocked_mechanism_weights")
        path, = self.receipts.glob("*.json")
        receipt = json.loads(path.read_bytes())
        self.assertEqual((receipt["outcome"], receipt["extrinsic_hash"], receipt["block_hash"]),
                         (outcome, EXTRINSIC, INCLUDED))

    def test_finalized_commitment_completes_receipt(self):
        self.assert_apply_result("success", "commitment finalized", 0)

    def test_failed_commitment_completes_receipt_and_never_retries(self):
        self.assert_apply_result("failure", "commitment failed", 1)

    def test_absent_dispatch_event_is_not_known(self):
        self.assert_apply_result("missing event", "not known", 10)

    def test_unfinalized_event_is_not_known(self):
        self.assert_apply_result("unfinalized", "not known", 10)

    def test_wrong_network_and_netuid_refuse_before_connecting(self):
        for flag, value in (("--network", "test"), ("--netuid", "26")):
            with self.subTest(flag=flag):
                call = self.call(flag, value, apply=True)
                self.assertEqual(call.code, 1)
                self.assertEqual(call.error, "Refused: only Finney SN27 is supported\n")
                call.connect.assert_not_called()
                call.wallet.assert_not_called()

    def test_wrong_genesis_refuses(self):
        self.chain.genesis = "0x" + "1" * 64
        call = self.call(apply=True)
        self.assertEqual((call.code, call.error), (1, "Refused: endpoint is not Finney\n"))
        call.wallet.assert_not_called()

    def test_higher_required_version_key_refuses_before_wallet_or_receipt(self):
        self.chain.minimum_key = 27_000_001
        for apply in (False, True):
            with self.subTest(apply=apply):
                call = self.call(apply=apply)
                self.assertEqual((call.code, call.output), (1, ""))
                self.assertEqual(call.error, "Refused: SN27 requires weights version key 27000001. "
                                 "Update the Komms light validator.\n")
                call.wallet.assert_not_called()
                self.assertFalse(self.chain.submissions)
                self.assertFalse(self.receipts.exists())

    def test_unregistered_runner_refuses(self):
        self.chain.runner_uid = None
        call = self.call(apply=True)
        self.assertEqual((call.code, call.error), (1, "Refused: runner hotkey is not registered on SN27\n"))
        call.wallet.assert_not_called()

    def test_runner_without_permit_refuses(self):
        self.chain.permit = False
        call = self.call(apply=True)
        self.assertEqual((call.code, call.error), (1, "Refused: runner hotkey has no validator permit on SN27\n"))
        call.wallet.assert_not_called()

    def test_source_as_runner_refuses(self):
        self.chain.runner_uid = 106
        call = self.call(apply=True)
        self.assertEqual((call.code, call.error), (1, "Refused: runner is UID 106 and cannot follow itself\n"))
        call.wallet.assert_not_called()

    def test_wallet_mismatch_refuses_without_submission(self):
        call = self.call(apply=True, address="another hotkey")
        self.assertEqual((call.code, call.error), (1, "Refused: wallet hotkey does not match the runner address\n"))
        self.assertFalse(self.chain.submissions)
        self.assertFalse(self.receipts.exists())

    def test_dry_run_with_real_sdk_import_opens_no_wallet_and_writes_nothing(self):
        child = """
import sys, os
from unittest.mock import patch

writes = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
def prohibit(event, args):
    if event == "open" and args[2] & writes:
        raise AssertionError(f"unexpected write: {args[0]}")
    if event in {"os.mkdir", "os.remove", "os.rename", "os.rmdir", "tempfile.mkstemp", "socket.connect"}:
        raise AssertionError(event)
sys.addaudithook(prohibit)
from test_light_validator import lv, Chain, RUNNER
lv.bt.AsyncSubtensor(network="finney")
with patch.object(lv.bt, "AsyncSubtensor", return_value=Chain()), \\
     patch.object(lv.bt, "Wallet", side_effect=AssertionError("wallet opened")):
    sys.exit(lv.main(["--runner", RUNNER, "--receipts", sys.argv[1]]))
"""
        env = os.environ | {"HOME": self.folder.name, "XDG_CACHE_HOME": self.folder.name,
                            "READ_ONLY": "0", "NO_CACHE": "0", "BT_LOGGING_RECORD_LOG": "1",
                            "BT_LOGGING_LOGGING_DIR": self.folder.name}
        actual = subprocess.run([sys.executable, "-B", "-c", child, str(self.receipts)],
                                cwd=Path(__file__).resolve().parent, env=env,
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(actual.returncode, 0, actual.stderr)
        self.assertEqual(json.loads(actual.stdout)["mode"], "copy")
        self.assertEqual(list(Path(self.folder.name).iterdir()), [])
