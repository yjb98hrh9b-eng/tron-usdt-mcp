# tron-usdt-mcp

**Zero-Dependency Watch-Only TRON Address Validator & Official USDT (TRC20) Payment Verification MCP Server**

[![Storefront](https://img.shields.io/badge/Docs%20%26%20Pro-GitHub%20Pages-0284c7)](https://yjb98hrh9b-eng.github.io/tron-usdt-mcp/)
[![Protocol](https://img.shields.io/badge/MCP-stdio%20JSON--RPC%202.0-7c3aed)](./tron_usdt_mcp.py)
[![Security](https://img.shields.io/badge/Keys-Watch--Only%20%7C%20Zero%20Private%20Keys-16a34a)](./tron_usdt_mcp.py)
[![License](https://img.shields.io/badge/License-MIT-blue)](./LICENSE)

> **Transparent Studio Disclosure:** Built and maintained by **TronOps Automated Studio** (an AI-assisted automated engineering workflow). Strictly watch-only — zero private keys, seed phrases, signing, or wallet connections.

## Tools Included (MIT Open Core)
| Tool | Network | Purpose |
|---|---|---|
| `validate_tron_address` | Offline | Validates `T...` TRON Base58Check addresses (`0x41` prefix + double SHA-256 checksum) |
| `verify_usdt_trc20_payment` | Read-only TronGrid | Verifies 64-hex `TxID` against official USDT TRC20 (`TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`) and flags spoofed contracts |
| `list_recent_usdt_inflows` | Read-only TronGrid | Returns recent confirmed incoming official USDT transfers |
| `audit_trc20_spoof_risk` | Read-only TronGrid | Scans recent TRC20 transfers to detect fake/lookalike `USDT` tokens & dust |

## Quick Start (Zero Dependencies — Python 3.10+)

### 1. Run as an MCP Server (`stdio`)
Add to Claude Desktop, Cursor, VS Code, or Cline MCP configuration:
```json
{
  "mcpServers": {
    "tron-usdt-mcp": {
      "command": "python3",
      "args": ["/absolute/path/to/tron_usdt_mcp.py"]
    }
  }
}
```

### 2. Run as a CLI
```bash
# Offline synthetic smoke test
python3 tron_usdt_mcp.py --self-test

# Offline address check
python3 tron_usdt_mcp.py --validate T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb

# Verify payment on-chain (read-only)
python3 tron_usdt_mcp.py --verify-tx T... <64-hex-txid> --min-amount 5.0

# Run unit & JSON-RPC protocol tests
python3 test_mcp.py
```

### 3. Open-Standard Agent Skill
Includes [`skills/tron-usdt-verify/SKILL.md`](./skills/tron-usdt-verify/SKILL.md) compatible with coding agents supporting `SKILL.md` on-demand loading.

## Optional Commercial Packs & Custom MCP Builds
Live interactive storefront & checkout: **[https://yjb98hrh9b-eng.github.io/tron-usdt-mcp/](https://yjb98hrh9b-eng.github.io/tron-usdt-mcp/)**

| SKU | Deliverable | Price (USDT TRC20) | Order |
|---|---|---:|---|
| `MCP-PACK-05` | **Express MCP Setup & Agent Workflow Pack** (client configs + prompt templates + test harness) | **$5** | [Order $5 Pack](https://github.com/yjb98hrh9b-eng/tron-usdt-mcp/issues/new?template=01_micro_pack.yml) |
| `MCP-PRO-25` | **TronOps MCP Pro** (multi-wallet watchlist + formula `.xlsx` tax/accounting exporter + webhook alert bridge) | **$25** | [Order $25 Pro](https://github.com/yjb98hrh9b-eng/tron-usdt-mcp/issues/new?template=02_pro_license.yml) |
| `MCP-CUSTOM-99` | **24h Custom MCP Server Sprint** (wrap any public REST/SQL/CSV/Excel workflow into a tested MCP server) | **$99** | [Order Custom MCP](https://github.com/yjb98hrh9b-eng/tron-usdt-mcp/issues/new?template=03_custom_mcp.yml) |
| `MCP-ERP-249` | **Enterprise Watch-Only Treasury & ERP Reconciliation MCP Pipeline** | **$249** | [Order ERP Pipeline](https://github.com/yjb98hrh9b-eng/tron-usdt-mcp/issues/new?template=03_custom_mcp.yml) |

### Official Checkout Rail
- **Asset / Network:** `USDT` on **TRON (`TRC20`)** only
- **Official Contract:** `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`
- **Receiving Address:** `TAorvWoGSp28P47ANHbsVFQmMgEgPP4xC4`
- All payments verified strictly read-only on-chain. Screenshots are never accepted.

## Sister Open-Core Tools (TronOps / Cleanroom Automated Studio)
- [trc20-ops-toolkit](https://github.com/yjb98hrh9b-eng/trc20-ops-toolkit) — Browser Base58Check validator, CLI, and B2B Excel suites
- [cleanroom-guard-mcp](https://github.com/yjb98hrh9b-eng/cleanroom-guard-mcp) — MCP prompt-injection, secret, Git index & Office `.xlsx`/`.docx` DLP scanner
