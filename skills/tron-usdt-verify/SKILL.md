---
name: tron-usdt-verify
description: Validate TRON Base58Check addresses offline and verify watch-only official USDT (TRC20) incoming payments and spoofed token risks via read-only TronGrid queries.
---

# TRON USDT (TRC20) Watch-Only Verification Skill

Use this skill whenever an agent or developer needs to validate a TRON address or verify an incoming USDT (`TRC20`) payment **without** private keys, seed phrases, or wallet signing.

## Safety Rules
- Never request, store, or transmit private keys, mnemonics, or WalletConnect signatures.
- Always compare token contracts strictly against the official Tether USD TRC20 contract: `OFFICIAL_USDT_TRC20_CONTRACT in tron_usdt_mcp.py`.
- Never trust payment screenshots as proof; rely solely on read-only TronGrid confirmation.

## Commands (Zero Dependencies — Python 3.10+)

1. **Offline Base58Check address check (0x41 + double SHA-256):**
   ```bash
   python3 tron_usdt_mcp.py --validate T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb
   ```

2. **Verify an incoming USDT (TRC20) payment by 64-hex TxID:**
   ```bash
   python3 tron_usdt_mcp.py --verify-tx <TRON_ADDRESS> <64_HEX_TXID> --min-amount 5.0
   ```

3. **List recent confirmed official USDT inflows:**
   ```bash
   python3 tron_usdt_mcp.py --inflows <TRON_ADDRESS> --limit 20
   ```

4. **Audit recent incoming TRC20 transfers for lookalike spoofed USDT contracts:**
   ```bash
   python3 tron_usdt_mcp.py --spoof-audit <TRON_ADDRESS> --limit 30
   ```

## MCP Configuration (Claude Desktop / Cursor / VS Code / Cline)
```json
{
  "mcpServers": {
    "tron-usdt-mcp": {
      "command": "python3",
      "args": ["/path/to/tron_usdt_mcp.py"]
    }
  }
}
```
