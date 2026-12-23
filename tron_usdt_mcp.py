#!/usr/bin/env python3
"""tron-usdt-mcp: Zero-dependency watch-only TRON & USDT (TRC20) MCP server + CLI.

Security posture:
- Strictly watch-only / read-only public TronGrid queries.
- Zero private keys, zero seed phrases, zero transaction signing, zero wallet connections.
- Pins official Tether USD TRC20 contract: TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Callable

SERVER_NAME = "tron-usdt-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2024-11-05"
OFFICIAL_USDT_TRC20_CONTRACT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"
TRONGRID_BASE_URL = "https://api.trongrid.io"
BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
TXID_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _b58decode_25(address: str) -> bytes | None:
    if not isinstance(address, str) or not address.startswith("T") or not (33 <= len(address) <= 35):
        return None
    val = 0
    for ch in address:
        idx = BASE58_ALPHABET.find(ch)
        if idx < 0:
            return None
        val = val * 58 + idx
    try:
        raw = val.to_bytes(25, byteorder="big")
    except OverflowError:
        return None
    return raw


def validate_tron_address(address: str) -> dict[str, Any]:
    """Validate a TRON Base58Check address (0x41 version byte + double SHA-256 checksum)."""
    addr = str(address or "").strip()
    raw = _b58decode_25(addr)
    if raw is None:
        return {
            "address": addr,
            "valid": False,
            "reason": "Invalid length, prefix (must start with T), or Base58 character.",
        }
    if raw[0] != 0x41:
        return {
            "address": addr,
            "valid": False,
            "reason": f"Invalid TRON version byte: 0x{raw[0]:02x} (expected 0x41).",
        }
    payload, checksum = raw[:21], raw[21:]
    expected = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    if checksum != expected:
        return {
            "address": addr,
            "valid": False,
            "reason": "Double SHA-256 checksum mismatch.",
        }
    return {
        "address": addr,
        "valid": True,
        "version_hex": "0x41",
        "account_hex": payload.hex(),
        "network": "TRON",
        "standard": "TRC20",
        "official_usdt_contract": OFFICIAL_USDT_TRC20_CONTRACT,
    }


def _default_fetcher(url: str, timeout: int = 15) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": f"{SERVER_NAME}/{SERVER_VERSION} (read-only)",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_trc20_transfers(
    address: str,
    limit: int = 20,
    only_to: bool = True,
    contract_address: str | None = OFFICIAL_USDT_TRC20_CONTRACT,
    fetcher: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    chk = validate_tron_address(address)
    if not chk["valid"]:
        return {"ok": False, "error": f"INVALID_ADDRESS: {chk['reason']}"}
    safe_limit = max(1, min(int(limit), 100))
    params: dict[str, str] = {"limit": str(safe_limit)}
    if only_to:
        params["only_to"] = "true"
    if contract_address:
        params["contract_address"] = contract_address
    url = f"{TRONGRID_BASE_URL}/v1/accounts/{urllib.parse.quote(chk['address'], safe='')}/transactions/trc20?{urllib.parse.urlencode(params)}"
    fn = fetcher or _default_fetcher
    try:
        payload = fn(url)
    except urllib.error.HTTPError as exc:
        return {"ok": False, "error": f"TRONGRID_HTTP_{exc.code}: {exc.reason}"}
    except Exception as exc:
        return {"ok": False, "error": f"TRONGRID_FETCH_ERROR: {str(exc)[:180]}"}
    if not isinstance(payload, dict) or not payload.get("success", False):
        return {"ok": False, "error": "TRONGRID_UNSUCCESSFUL_RESPONSE"}
    return {"ok": True, "address": chk["address"], "url": url, "data": payload.get("data", [])}


def _parse_amount(value_str: Any, decimals: int) -> Decimal:
    try:
        return (Decimal(str(value_str)) / (Decimal(10) ** int(decimals))).normalize()
    except Exception:
        return Decimal("0")


def _ms_to_utc(ms: Any) -> str:
    try:
        return datetime.fromtimestamp(int(ms) / 1000.0, tz=timezone.utc).isoformat()
    except Exception:
        return ""


def list_recent_usdt_inflows(
    address: str,
    limit: int = 20,
    fetcher: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """List recent incoming transfers strictly matching the official USDT TRC20 contract."""
    res = _fetch_trc20_transfers(
        address=address,
        limit=limit,
        only_to=True,
        contract_address=OFFICIAL_USDT_TRC20_CONTRACT,
        fetcher=fetcher,
    )
    if not res["ok"]:
        return res
    items = []
    for row in res["data"]:
        tok = row.get("token_info") or {}
        contract = str(tok.get("address") or "")
        if contract != OFFICIAL_USDT_TRC20_CONTRACT:
            continue
        if str(row.get("to") or "") != res["address"]:
            continue
        decimals = int(tok.get("decimals", 6))
        amt = _parse_amount(row.get("value", "0"), decimals)
        items.append({
            "txid": str(row.get("transaction_id") or ""),
            "timestamp_utc": _ms_to_utc(row.get("block_timestamp")),
            "block_timestamp_ms": int(row.get("block_timestamp") or 0),
            "from": str(row.get("from") or ""),
            "to": str(row.get("to") or ""),
            "amount_usdt": f"{amt:.6f}",
            "token_contract": contract,
            "symbol": str(tok.get("symbol") or "USDT"),
            "type": str(row.get("type") or "Transfer"),
        })
    return {
        "ok": True,
        "address": res["address"],
        "official_usdt_contract": OFFICIAL_USDT_TRC20_CONTRACT,
        "count": len(items),
        "inflows": items,
        "note": "Read-only TronGrid query; zero private keys used.",
    }


def verify_usdt_trc20_payment(
    address: str,
    txid: str,
    min_amount_usdt: float = 0.0,
    fetcher: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Verify whether a 64-hex TxID delivered official USDT TRC20 to `address`."""
    tid = str(txid or "").strip().lower()
    if not TXID_RE.match(tid):
        return {"ok": False, "verified": False, "error": "INVALID_TXID: expected 64 hex characters."}
    chk = validate_tron_address(address)
    if not chk["valid"]:
        return {"ok": False, "verified": False, "error": f"INVALID_ADDRESS: {chk['reason']}"}
    min_dec = Decimal(str(max(0.0, float(min_amount_usdt))))

    # Fetch unfiltered incoming transfers so spoofed/fake USDT contracts can be flagged clearly.
    res = _fetch_trc20_transfers(
        address=chk["address"],
        limit=100,
        only_to=True,
        contract_address=None,
        fetcher=fetcher,
    )
    if not res["ok"]:
        return {"ok": False, "verified": False, "error": res["error"]}

    matches = [row for row in res["data"] if str(row.get("transaction_id") or "").lower() == tid]
    if not matches:
        return {
            "ok": True,
            "verified": False,
            "txid": tid,
            "address": chk["address"],
            "reason": "TXID_NOT_FOUND_IN_RECENT_100_INCOMING_TRC20_TRANSFERS",
        }

    row = matches[0]
    tok = row.get("token_info") or {}
    contract = str(tok.get("address") or "")
    symbol = str(tok.get("symbol") or "")
    decimals = int(tok.get("decimals", 6))
    amt = _parse_amount(row.get("value", "0"), decimals)
    to_addr = str(row.get("to") or "")

    if contract != OFFICIAL_USDT_TRC20_CONTRACT:
        return {
            "ok": True,
            "verified": False,
            "spoof_detected": True,
            "txid": tid,
            "symbol": symbol,
            "token_contract": contract,
            "expected_contract": OFFICIAL_USDT_TRC20_CONTRACT,
            "reason": "SPOOF_OR_NON_USDT_CONTRACT: contract does not match official Tether USD TRC20.",
        }
    if to_addr != chk["address"]:
        return {
            "ok": True,
            "verified": False,
            "txid": tid,
            "to": to_addr,
            "expected_to": chk["address"],
            "reason": "DESTINATION_MISMATCH",
        }
    if amt < min_dec:
        return {
            "ok": True,
            "verified": False,
            "txid": tid,
            "amount_usdt": f"{amt:.6f}",
            "min_required_usdt": f"{min_dec:.6f}",
            "reason": "AMOUNT_BELOW_EXPECTED_MINIMUM",
        }
    return {
        "ok": True,
        "verified": True,
        "spoof_detected": False,
        "txid": tid,
        "timestamp_utc": _ms_to_utc(row.get("block_timestamp")),
        "from": str(row.get("from") or ""),
        "to": to_addr,
        "token_contract": contract,
        "symbol": "USDT",
        "amount_usdt": f"{amt:.6f}",
        "min_required_usdt": f"{min_dec:.6f}",
        "network": "TRON/TRC20",
    }


def audit_trc20_spoof_risk(
    address: str,
    limit: int = 30,
    fetcher: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compare all recent incoming TRC20 tokens against official USDT contract to flag spoofs/dust."""
    res = _fetch_trc20_transfers(
        address=address,
        limit=limit,
        only_to=True,
        contract_address=None,
        fetcher=fetcher,
    )
    if not res["ok"]:
        return res
    official = 0
    non_official = []
    suspicious_usdt_lookalikes = []
    for row in res["data"]:
        tok = row.get("token_info") or {}
        contract = str(tok.get("address") or "")
        symbol = str(tok.get("symbol") or "")
        name = str(tok.get("name") or "")
        decimals = int(tok.get("decimals", 6))
        amt = _parse_amount(row.get("value", "0"), decimals)
        if contract == OFFICIAL_USDT_TRC20_CONTRACT:
            official += 1
            continue
        item = {
            "txid": str(row.get("transaction_id") or ""),
            "symbol": symbol,
            "name": name,
            "contract": contract,
            "amount": f"{amt:.6f}",
            "timestamp_utc": _ms_to_utc(row.get("block_timestamp")),
        }
        non_official.append(item)
        if "usd" in symbol.lower() or "tether" in name.lower():
            suspicious_usdt_lookalikes.append(item)
    return {
        "ok": True,
        "address": res["address"],
        "official_usdt_contract": OFFICIAL_USDT_TRC20_CONTRACT,
        "scanned_count": len(res["data"]),
        "official_usdt_count": official,
        "other_trc20_count": len(non_official),
        "suspicious_usdt_lookalikes": suspicious_usdt_lookalikes,
        "other_tokens_sample": non_official[:15],
    }


TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "name": "validate_tron_address",
        "description": "Validate a TRON address offline using Base58Check (0x41 version byte + double SHA-256 checksum). Zero network calls.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "address": {"type": "string", "description": "TRON Base58Check address starting with 'T'."},
            },
            "required": ["address"],
        },
    },
    {
        "name": "verify_usdt_trc20_payment",
        "description": "Verify read-only via TronGrid whether a 64-hex TxID sent official USDT (TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t) to the destination address. Flags spoofed contracts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "address": {"type": "string", "description": "Expected destination TRON address."},
                "txid": {"type": "string", "description": "64-character hexadecimal TRON transaction hash."},
                "min_amount_usdt": {"type": "number", "description": "Minimum expected USDT amount.", "default": 0},
            },
            "required": ["address", "txid"],
        },
    },
    {
        "name": "list_recent_usdt_inflows",
        "description": "List recent incoming official USDT (TRC20) transfers for a watch-only TRON address via public TronGrid.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "address": {"type": "string", "description": "Watch-only TRON address."},
                "limit": {"type": "integer", "description": "Max records (1-100).", "default": 20},
            },
            "required": ["address"],
        },
    },
    {
        "name": "audit_trc20_spoof_risk",
        "description": "Scan recent incoming TRC20 transfers to detect fake/lookalike USDT contracts and unsolicited dust tokens.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "address": {"type": "string", "description": "Watch-only TRON address."},
                "limit": {"type": "integer", "description": "Max records (1-100).", "default": 30},
            },
            "required": ["address"],
        },
    },
]


def handle_tool_call(
    name: str,
    arguments: dict[str, Any] | None,
    fetcher: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    args = arguments or {}
    if name == "validate_tron_address":
        return validate_tron_address(str(args.get("address", "")))
    if name == "verify_usdt_trc20_payment":
        return verify_usdt_trc20_payment(
            address=str(args.get("address", "")),
            txid=str(args.get("txid", "")),
            min_amount_usdt=float(args.get("min_amount_usdt", 0.0)),
            fetcher=fetcher,
        )
    if name == "list_recent_usdt_inflows":
        return list_recent_usdt_inflows(
            address=str(args.get("address", "")),
            limit=int(args.get("limit", 20)),
            fetcher=fetcher,
        )
    if name == "audit_trc20_spoof_risk":
        return audit_trc20_spoof_risk(
            address=str(args.get("address", "")),
            limit=int(args.get("limit", 30)),
            fetcher=fetcher,
        )
    raise ValueError(f"Unknown tool: {name}")


def handle_jsonrpc_message(
    msg: dict[str, Any],
    fetcher: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized" or msg_id is None:
        return None
    if method == "initialize":
        req_proto = params.get("protocolVersion") or PROTOCOL_VERSION
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": req_proto,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS_SCHEMA}}
    if method == "tools/call":
        t_name = str(params.get("name") or "")
        t_args = params.get("arguments") or {}
        try:
            data = handle_tool_call(t_name, t_args, fetcher=fetcher)
            is_err = isinstance(data, dict) and data.get("ok") is False
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(data, indent=2)}],
                    "isError": is_err,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": f"Tool execution error: {exc}"}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> None:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_jsonrpc_message(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


def main() -> None:
    parser = argparse.ArgumentParser(description="Watch-only TRON & USDT (TRC20) MCP server + CLI")
    parser.add_argument("--cli", action="store_true", help="Run single CLI command instead of stdio MCP server")
    parser.add_argument("--validate", help="Validate TRON Base58Check address offline")
    parser.add_argument("--verify-tx", nargs=2, metavar=("ADDRESS", "TXID"), help="Verify incoming USDT TRC20 TxID")
    parser.add_argument("--min-amount", type=float, default=0.0, help="Minimum expected USDT for --verify-tx")
    parser.add_argument("--inflows", help="List recent incoming official USDT TRC20 transfers")
    parser.add_argument("--spoof-audit", help="Scan recent incoming TRC20 transfers for lookalike spoofs")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--self-test", action="store_true", help="Run offline deterministic smoke test")
    args = parser.parse_args()

    if args.self_test:
        res = validate_tron_address("T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb")
        print(json.dumps({"self_test_ok": res["valid"], "result": res}, indent=2))
        sys.exit(0 if res["valid"] else 1)
    if args.validate:
        res = validate_tron_address(args.validate)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["valid"] else 1)
    if args.verify_tx:
        res = verify_usdt_trc20_payment(args.verify_tx[0], args.verify_tx[1], args.min_amount)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res.get("verified") else 1)
    if args.inflows:
        res = list_recent_usdt_inflows(args.inflows, args.limit)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res.get("ok") else 1)
    if args.spoof_audit:
        res = audit_trc20_spoof_risk(args.spoof_audit, args.limit)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res.get("ok") else 1)

    if args.cli:
        parser.print_help()
        sys.exit(0)

    serve_stdio()


if __name__ == "__main__":
    main()
