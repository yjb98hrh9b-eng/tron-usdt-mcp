# tron-usdt-mcp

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

---

## Managed 24h Batch Audits & Commercial Integration (AutoOps Studio)

Need a turnkey 24-hour batch run, custom automation adapter, or zero-macro Excel deliverable built on top of this MIT tool?

**Watch-Only TRC20 USDT Reconciliation & Spoof-Filter Setup**

| Fixed-Price Package | Included Deliverable (24h turnaround) |
|---|---|
| **Tier 1 — Tx Audit ($29 / 24h)** | Watch-only verification script & spoofed-contract screening report for up to 100 transactions. |
| **Tier 2 — Reconciler Pack ($49 / 24h)** | CSV/Excel invoice-to-TxID matcher using only the official Tether TRC20 contract. |
| **Tier 3 — Ops Suite ($129 / 24h)** | End-to-end watch-only reconciliation workbook + HTML receipt generator & alert rules. |

- **How ordering works (no upfront risk to either side):**
  1. Open a structured **[24h Commercial Service Request](https://github.com/yjb98hrh9b-eng/tron-usdt-mcp/issues/new?template=commercial_service_request.yml)** or email **`24vivo@proton.me`** (`Subject: tron-usdt-mcp — Tier`).
  2. Receive written scope confirmation + a locked invoice reference (`A-ORD-...`) supporting **`USDT (TRC20)`** directly or multi-chain **`USDC` (Base / Solana / Arbitrum / Polygon / Ethereum), `BTC`, `ETH`, `SOL`** via non-custodial settlement.
  3. **Custom production starts only after written scope agreement and verified prepayment.**
- **Disclosure:** AutoOps Studio is an async-only, AI-assisted engineering studio delivering deterministic, test-verified outputs (no voice/video calls; no legal/regulatory certification).

### Instant 1-Click Multi-Chain Checkout (Non-Custodial — ATLOS)

Pay directly in **`USDT` / `USDC` / `DAI` / `PYUSD` / `ETH` / `BNB`** (Ethereum, Base, Arbitrum, Polygon, BNB Smart Chain, and TRON where enabled — zero custodial account, direct non-custodial smart-contract checkout via ATLOS):

- **[Buy Ready-Made Pro Pack — $29 USD](https://atlos.io/payment/h3OzCLypXcDt23)** (`A-SKU-TRC20-29`): Watch-Only USDT TRC20 Reconciler & BMS Command `.xlsx` Suite.
- **[Prepay 24h Managed Batch Audit / Custom Integration — $49 USD](https://atlos.io/payment/PJG7iyBjpEWLhE)** (`A-SKU-BATCH-49`): Confirm dataset/scope first via [Commercial Issue Form](https://github.com/yjb98hrh9b-eng/tron-usdt-mcp/issues/new?template=commercial_service_request.yml) or `24vivo@proton.me` before custom production starts.
- After checkout completes, email your ATLOS Order/Tx reference to **`24vivo@proton.me`** (`Subject: A-SKU-TRC20-29 Delivery`) for instant pack fulfillment.
