# Security Policy

## Scope

This is a fork of an unaudited algorithmic trading agent that signs on-chain
transactions and calls the Anthropic API. The threat model is dominated by
**key compromise** and **logic bugs that liquidate positions** — not classic
web vulnerabilities.

## Reporting a vulnerability

Please **do not** open public issues for security problems. Instead:

1. Open a GitHub Security Advisory on this repository
   (Security tab → Report a vulnerability), **or**
2. Email the maintainer privately.

You should expect an acknowledgement within 7 days.

## What we consider a vulnerability

- Any code path that could cause `HYPERLIQUID_PRIVATE_KEY` or `ANTHROPIC_API_KEY` to be written to logs, the diary, the HTTP API, or stdout
- Bypass of the risk-manager guardrails (`MAX_POSITION_PCT`, `MAX_LEVERAGE`, `DAILY_LOSS_CIRCUIT_BREAKER_PCT`, `MANDATORY_SL_PCT`)
- Order-execution paths that ignore the configured `HYPERLIQUID_NETWORK` and trade on mainnet when testnet is configured (or vice versa)
- Deserialization or prompt-injection paths where exchange-provided strings reach `eval`, `exec`, `subprocess`, or shell
- Dependency vulnerabilities flagged by GitHub Dependabot or `pip-audit`

## Operational security guidance for users

- Run on **testnet** (`HYPERLIQUID_NETWORK=testnet`) until you trust the configuration
- Use a **dedicated agent (API) wallet** authorized by your main wallet — never paste your main wallet seed into `.env`
- The agent wallet **cannot withdraw funds**; revoke it from the Hyperliquid API screen if anything looks wrong
- Keep `.env` out of version control (this repo's `.gitignore` enforces it; pre-commit additionally runs `gitleaks`)
- Rotate `ANTHROPIC_API_KEY` if you suspect leakage
- Run with the lowest viable `MAX_LEVERAGE` and `MAX_POSITION_PCT` until the strategy is proven on your account

## Out of scope

- Loss of funds caused by market movement, slippage, or strategy underperformance
- Anthropic API outages or rate limiting
- Hyperliquid exchange downtime
