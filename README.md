# tron-usdt-mcp
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-yjb98hrh9b-eng-tron-usdt-mcp-cfdeb0c0/badge.svg)](https://www.tensorblock.co/mcp/servers/github-yjb98hrh9b-eng-tron-usdt-mcp-cfdeb0c0)


Validate TRON addresses offline. Transfer verification and token checks use read-only TronGrid requests. No signing or private keys are required.

[Technical documentation](https://yjb98hrh9b-eng.github.io/tron-usdt-mcp/) · [MIT license](LICENSE)

> MIT open-source technical documentation and offline demo only. This GitHub Pages site does not host a storefront, process orders, or facilitate payments. AI-assisted automated engineering workflow.

## Tools Included (MIT)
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

# Set ADDRESS to a public TRON address and TXID to a 64-hex transaction ID.
# Verify transfer on-chain (read-only)
python3 tron_usdt_mcp.py --verify-tx "$ADDRESS" "$TXID"

# Run unit & JSON-RPC protocol tests
python3 test_mcp.py
```

### 3. Open-Standard Agent Skill
Includes [`skills/tron-usdt-verify/SKILL.md`](./skills/tron-usdt-verify/SKILL.md) compatible with coding agents supporting `SKILL.md` on-demand loading.
