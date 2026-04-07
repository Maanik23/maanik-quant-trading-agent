# Setup Guide — Hyperliquid AI Trading Agent

Step-by-step walkthrough to go from zero to a running agent. Verified against package versions on PyPI as of **2026-04-07**.

> **Read this first.** This bot trades **real perpetual futures with up to 10x leverage**. You can lose 100% of deposited funds in minutes. Always start on **testnet**, then move to a tiny mainnet balance, before considering more capital.

---

## 1. Accounts you need to create

| # | Service | Purpose | Cost | Link |
|---|---------|---------|------|------|
| 1 | **Anthropic Console** | Claude API key — the agent's "brain" | Pay-as-you-go (~$5 minimum top-up). Sonnet 4.6 ≈ $3 / 1M input, $15 / 1M output. | https://console.anthropic.com |
| 2 | **Hyperliquid (testnet)** | Practice exchange — fake money | Free | https://app.hyperliquid-testnet.xyz |
| 3 | **Hyperliquid (mainnet)** | Real exchange — real money | Free account, gas-free trading | https://app.hyperliquid.xyz |
| 4 | **A self-custody EVM wallet** (MetaMask, Rabby, etc.) | Holds funds + signs the API-wallet authorization | Free | https://metamask.io |
| 5 | *(Optional)* **Vercel** | Hosts the dashboard frontend | Free hobby tier | https://vercel.com |

You do **not** need:
- Alpaca, Binance, Coinbase, Yahoo Finance keys — Hyperliquid alone provides crypto, stocks, commodities, indices, and forex via HIP-3 perp markets.
- A TAAPI subscription — the repo computes all indicators locally.

---

## 2. Get your API keys

### 2a. Anthropic API key
1. Go to https://console.anthropic.com/settings/keys
2. Click **Create Key**, copy it (starts with `sk-ant-...`)
3. Add at least $5 of credit at **Settings → Billing**

### 2b. Hyperliquid main wallet
1. Open https://app.hyperliquid-testnet.xyz (start on testnet!)
2. Connect your MetaMask/Rabby wallet
3. On testnet: click **Faucet** to receive test USDC. On mainnet: deposit real USDC via Arbitrum
4. Copy your **public address** (`0x…`) — this goes in `HYPERLIQUID_VAULT_ADDRESS`

### 2c. Hyperliquid agent (API) wallet — IMPORTANT
The agent wallet is a *separate* keypair authorized to **place orders** on behalf of your main wallet, but **cannot withdraw funds**. This is the safe way to give a script trading access.

1. In the Hyperliquid app: **More → API** (or Settings → API Wallets)
2. Click **Generate** — Hyperliquid creates a fresh keypair and shows you the **private key once**. Copy it immediately (starts with `0x…`, 64 hex chars).
3. Give it a name (e.g. `claude-agent`) and **Approve** the on-chain authorization with your main wallet
4. That private key → `HYPERLIQUID_PRIVATE_KEY` in `.env`
5. Your main wallet address → `HYPERLIQUID_VAULT_ADDRESS` in `.env`

> If you ever feel the agent is misbehaving, revoke the API wallet from the same screen — it cuts the bot off instantly without touching your funds.

---

## 3. Configure the project

The repo is already cloned at `d:\Stock Market`. A `.env` file has been created with placeholders — open it and replace the three `REPLACE_…` values:

```ini
ANTHROPIC_API_KEY=sk-ant-...
HYPERLIQUID_PRIVATE_KEY=0x<agent wallet private key>
HYPERLIQUID_VAULT_ADDRESS=0x<your main wallet address>
HYPERLIQUID_NETWORK=testnet
```

Other defaults (assets, interval, risk caps) are sensible — leave them until you understand them.

---

## 4. Install & run

A virtual environment is already created at `.venv\` with all pinned dependencies installed. To activate and run:

```powershell
# from d:\Stock Market
.venv\Scripts\activate
python src\main.py
```

Or one-shot without activating:
```powershell
.venv\Scripts\python.exe src\main.py
```

The agent will:
1. Connect to Hyperliquid (testnet by default)
2. Fetch candles + indicators for `BTC ETH SOL xyz:GOLD xyz:BRENTOIL xyz:SP500`
3. Send context to Claude Sonnet 4.6 every 5 minutes
4. Execute approved trades through the risk manager
5. Serve a small JSON API on http://localhost:3000 (`/diary`, `/logs`)

---

## 5. Modernization notes (April 2026)

These changes were applied on top of upstream:

| Item | Before | After | Why |
|------|--------|-------|-----|
| `hyperliquid-python-sdk` | `>=0.20.0,<0.21.0` | `>=0.22.0,<0.23.0` | Latest SDK; verified all called methods still exist |
| `anthropic` | `>=0.52.0` | `>=0.89.0` | Current Anthropic Python SDK |
| `web3` | `>=7.14.0` | `>=7.15.0` | Latest 7.x |
| `aiohttp` | `>=3.13.1` | `>=3.13.5` | Security fixes |
| `python-dotenv` | `>=1.1.1` | `>=1.2.2` | Latest 1.x |
| `requests` | `>=2.32.5` | `>=2.33.1` | Latest |
| `rich` | `>=14.2.0` | `>=14.3.3` | Latest |
| Default `LLM_MODEL` | `claude-sonnet-4-20250514` | `claude-sonnet-4-6` | Current Claude 4.6 family |
| Default `SANITIZE_MODEL` | `claude-haiku-4-5-20251001` | `claude-haiku-4-5` | Current alias |
| `requirements.txt` | (didn't exist) | added | No-Poetry install path for Windows |
| `Dockerfile` | unpinned `pip install` | uses `requirements.txt` | Reproducible builds |

### Files touched
- [pyproject.toml](pyproject.toml) — version bumps
- [requirements.txt](requirements.txt) — new, mirrors pyproject pins
- [Dockerfile](Dockerfile) — installs from `requirements.txt`
- [src/config_loader.py:81-82](src/config_loader.py#L81-L82) — model defaults
- [src/agent/decision_maker.py:22](src/agent/decision_maker.py#L22) — sanitize model fallback
- [.env.example](.env.example) — model alias updated
- [.env](.env) — created with placeholders

### Verified at install time
- Python 3.12.6 (meets `>=3.12,<4`)
- All imports succeed ([src/agent/decision_maker.py](src/agent/decision_maker.py), [src/risk_manager.py](src/risk_manager.py), [src/indicators/local_indicators.py](src/indicators/local_indicators.py))
- Hyperliquid SDK 0.22 still exposes every method `hyperliquid_api.py` calls (`Info.user_state`, `candles_snapshot`, `meta_and_asset_ctxs`, `frontend_open_orders`, `all_mids`, `meta`, `post`, `Exchange.market_open`, `order`, `cancel`, `update_leverage`)
- The `Info.fills` legacy fallback in [src/trading/hyperliquid_api.py:317-324](src/trading/hyperliquid_api.py#L317-L324) is guarded with `hasattr` so the SDK rename is harmless

---

## 6. Recommended rollout

1. **Day 1-2 — testnet only.** Set `HYPERLIQUID_NETWORK=testnet`, fund with faucet USDC, run for at least 24h. Watch the diary at http://localhost:3000/diary
2. **Day 3 — read every trade.** Confirm the risk manager actually blocks oversized orders and that stop-losses are placed.
3. **Day 4+ — small mainnet.** Switch to `mainnet`, deposit no more than you'd lose at a casino without flinching ($50–$100). Lower `MAX_POSITION_PCT` to `10` and `MAX_LEVERAGE` to `3` for the first week.
4. **Only after a profitable week** consider raising limits.

---

## 7. Common gotchas

- **"Missing required environment variable: ANTHROPIC_API_KEY"** — `.env` not loaded; run from the project root.
- **"Insufficient margin"** — your main wallet has no USDC, or the API wallet authorization wasn't approved on the right network (testnet vs mainnet are separate).
- **No trades happening** — Claude is choosing `hold`. That's fine; check `/diary` to read its reasoning. Lower `INTERVAL` to `1m` only for debugging — it will burn API credit fast.
- **Windows path issues** — always use `.venv\Scripts\python.exe` not `python` to ensure you hit the venv interpreter.
