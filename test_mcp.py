"""Deterministic offline unit & MCP JSON-RPC protocol tests for tron-usdt-mcp.

Uses synthetic TRON address T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb exclusively.
"""

from __future__ import annotations

import json
import unittest

import tron_usdt_mcp as srv

SYNTH_ADDR = "T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb"
VALID_TXID = "a" * 64
SPOOF_TXID = "b" * 64
UNDERPAID_TXID = "c" * 64


def _mock_fetcher(_url: str) -> dict:
    return {
        "success": True,
        "data": [
            {
                "transaction_id": VALID_TXID,
                "block_timestamp": 1798050000000,
                "from": "TLyqzVGLV1srkB7dToTAEqgDSfPtXRJZYH",
                "to": SYNTH_ADDR,
                "value": "25000000",
                "type": "Transfer",
                "token_info": {
                    "symbol": "USDT",
                    "address": srv.OFFICIAL_USDT_TRC20_CONTRACT,
                    "decimals": 6,
                    "name": "Tether USD",
                },
            },
            {
                "transaction_id": SPOOF_TXID,
                "block_timestamp": 1798050100000,
                "from": "TLyqzVGLV1srkB7dToTAEqgDSfPtXRJZYH",
                "to": SYNTH_ADDR,
                "value": "999000000",
                "type": "Transfer",
                "token_info": {
                    "symbol": "USDT",
                    "address": "TXYZfakeContractAddress11111111111",
                    "decimals": 6,
                    "name": "Fake Tether USD",
                },
            },
            {
                "transaction_id": UNDERPAID_TXID,
                "block_timestamp": 1798050200000,
                "from": "TLyqzVGLV1srkB7dToTAEqgDSfPtXRJZYH",
                "to": SYNTH_ADDR,
                "value": "4500000",
                "type": "Transfer",
                "token_info": {
                    "symbol": "USDT",
                    "address": srv.OFFICIAL_USDT_TRC20_CONTRACT,
                    "decimals": 6,
                    "name": "Tether USD",
                },
            },
        ],
    }


class TestTronUsdtMcp(unittest.TestCase):
    def test_validate_address_valid_and_bad_checksum(self) -> None:
        ok = srv.validate_tron_address(SYNTH_ADDR)
        self.assertTrue(ok["valid"])
        self.assertEqual(ok["version_hex"], "0x41")
        bad = srv.validate_tron_address(SYNTH_ADDR[:-1] + ("A" if SYNTH_ADDR[-1] != "A" else "B"))
        self.assertFalse(bad["valid"])
        self.assertIn("checksum", bad["reason"].lower())
        non_t = srv.validate_tron_address("0x1234567890abcdef")
        self.assertFalse(non_t["valid"])

    def test_jsonrpc_initialize_and_tools_list(self) -> None:
        init = srv.handle_jsonrpc_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}})
        assert init is not None
        self.assertEqual(init["result"]["serverInfo"]["name"], "tron-usdt-mcp")
        notif = srv.handle_jsonrpc_message({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.assertIsNone(notif)
        tl = srv.handle_jsonrpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        assert tl is not None
        names = [t["name"] for t in tl["result"]["tools"]]
        self.assertEqual(len(names), 4)
        self.assertIn("verify_usdt_trc20_payment", names)

    def test_verify_official_payment(self) -> None:
        msg = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "verify_usdt_trc20_payment",
                "arguments": {"address": SYNTH_ADDR, "txid": VALID_TXID, "min_amount_usdt": 25.0},
            },
        }
        resp = srv.handle_jsonrpc_message(msg, fetcher=_mock_fetcher)
        assert resp is not None
        self.assertFalse(resp["result"]["isError"])
        body = json.loads(resp["result"]["content"][0]["text"])
        self.assertTrue(body["verified"])
        self.assertFalse(body["spoof_detected"])
        self.assertEqual(body["amount_usdt"], "25.000000")

    def test_reject_spoofed_contract_and_underpayment(self) -> None:
        spoof = srv.verify_usdt_trc20_payment(SYNTH_ADDR, SPOOF_TXID, 1.0, fetcher=_mock_fetcher)
        self.assertFalse(spoof["verified"])
        self.assertTrue(spoof["spoof_detected"])
        under = srv.verify_usdt_trc20_payment(SYNTH_ADDR, UNDERPAID_TXID, 5.0, fetcher=_mock_fetcher)
        self.assertFalse(under["verified"])
        self.assertEqual(under["reason"], "AMOUNT_BELOW_EXPECTED_MINIMUM")

    def test_inflows_and_spoof_audit(self) -> None:
        inflows = srv.list_recent_usdt_inflows(SYNTH_ADDR, limit=10, fetcher=_mock_fetcher)
        self.assertTrue(inflows["ok"])
        self.assertEqual(inflows["count"], 2)
        audit = srv.audit_trc20_spoof_risk(SYNTH_ADDR, limit=10, fetcher=_mock_fetcher)
        self.assertEqual(audit["official_usdt_count"], 2)
        self.assertEqual(audit["other_trc20_count"], 1)
        self.assertEqual(len(audit["suspicious_usdt_lookalikes"]), 1)

    def test_invalid_txid_and_unknown_method(self) -> None:
        bad_tx = srv.verify_usdt_trc20_payment(SYNTH_ADDR, "not-a-txid", 1.0, fetcher=_mock_fetcher)
        self.assertFalse(bad_tx["ok"])
        unk = srv.handle_jsonrpc_message({"jsonrpc": "2.0", "id": 9, "method": "nope/method"})
        assert unk is not None
        self.assertEqual(unk["error"]["code"], -32601)


if __name__ == "__main__":
    unittest.main()
