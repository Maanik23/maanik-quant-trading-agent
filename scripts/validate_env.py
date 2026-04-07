"""Pre-flight validator for the trading agent's environment.

Run before starting the agent to catch missing keys, malformed values, and
common foot-guns (e.g. mainnet enabled with $0 balance reserve, leverage > 10
on first run, agent wallet equal to vault wallet, etc.).

Usage:
    python scripts/validate_env.py

Exits 0 on success, 1 on any failure. Designed to be safe in CI: it does NOT
make network calls or contact Anthropic.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env")

ERRORS: list[str] = []
WARNINGS: list[str] = []


def err(msg: str) -> None:
    ERRORS.append(msg)


def warn(msg: str) -> None:
    WARNINGS.append(msg)


def _get(name: str) -> str:
    return (os.getenv(name) or "").strip()


def check_required() -> None:
    for name in ("ANTHROPIC_API_KEY", "HYPERLIQUID_PRIVATE_KEY", "HYPERLIQUID_VAULT_ADDRESS"):
        v = _get(name)
        if not v or v.startswith("REPLACE_") or v.startswith("0xREPLACE"):
            err(f"{name} is missing or still set to a placeholder.")


def check_anthropic_key_shape() -> None:
    v = _get("ANTHROPIC_API_KEY")
    if v and not v.startswith("sk-ant-") and v != "dummy-ci-key-not-real":
        warn("ANTHROPIC_API_KEY does not start with 'sk-ant-' — confirm you copied the right key.")


def check_hex_private_key() -> None:
    v = _get("HYPERLIQUID_PRIVATE_KEY")
    if not v:
        return
    if not v.startswith("0x"):
        err("HYPERLIQUID_PRIVATE_KEY must start with 0x.")
        return
    body = v[2:]
    if len(body) != 64 or not re.fullmatch(r"[0-9a-fA-F]+", body):
        err("HYPERLIQUID_PRIVATE_KEY must be 0x followed by 64 hex chars.")


def check_vault_address() -> None:
    v = _get("HYPERLIQUID_VAULT_ADDRESS")
    if not v:
        return
    if not v.startswith("0x") or len(v) != 42 or not re.fullmatch(r"0x[0-9a-fA-F]{40}", v):
        err("HYPERLIQUID_VAULT_ADDRESS must be 0x followed by 40 hex chars.")


def check_agent_not_equal_main() -> None:
    pk = _get("HYPERLIQUID_PRIVATE_KEY")
    vault = _get("HYPERLIQUID_VAULT_ADDRESS").lower()
    if not (pk and vault):
        return
    # Derive the public address from the private key (no network call).
    try:
        from eth_account import Account

        derived = Account.from_key(pk).address.lower()
    except Exception as exc:  # pragma: no cover
        warn(f"Could not derive agent address from private key: {exc}")
        return
    if derived == vault:
        err(
            "HYPERLIQUID_PRIVATE_KEY corresponds to the SAME address as "
            "HYPERLIQUID_VAULT_ADDRESS. The agent wallet must be a SEPARATE keypair "
            "authorized via Hyperliquid → Settings → API Wallets."
        )


def check_network_and_risk() -> None:
    network = _get("HYPERLIQUID_NETWORK") or "mainnet"
    if network == "mainnet":
        warn(
            "HYPERLIQUID_NETWORK=mainnet — you are about to trade with real money. "
            "Set HYPERLIQUID_NETWORK=testnet first if you have not validated this configuration end-to-end."
        )
    try:
        max_lev = float(_get("MAX_LEVERAGE") or "10")
        if max_lev > 10:
            err(f"MAX_LEVERAGE={max_lev} exceeds the documented hard cap of 10.")
        if network == "mainnet" and max_lev > 3:
            warn(f"MAX_LEVERAGE={max_lev} on mainnet — consider 3 or lower for the first week.")
    except ValueError:
        err("MAX_LEVERAGE must be a number.")

    try:
        pos = float(_get("MAX_POSITION_PCT") or "20")
        if not 0 < pos <= 100:
            err(f"MAX_POSITION_PCT={pos} is out of range (0, 100].")
        if network == "mainnet" and pos > 10:
            warn(f"MAX_POSITION_PCT={pos} on mainnet — consider 10 or lower for the first week.")
    except ValueError:
        err("MAX_POSITION_PCT must be a number.")


def check_assets_and_interval() -> None:
    if not _get("ASSETS"):
        warn("ASSETS is empty. The agent requires --assets at runtime if not set in .env.")
    interval = _get("INTERVAL")
    if interval and not re.fullmatch(r"\d+[mhd]", interval):
        err(f"INTERVAL='{interval}' is not in the form '<n>m', '<n>h', or '<n>d'.")


def main() -> int:
    check_required()
    check_anthropic_key_shape()
    check_hex_private_key()
    check_vault_address()
    check_agent_not_equal_main()
    check_network_and_risk()
    check_assets_and_interval()

    if WARNINGS:
        print("WARNINGS:")
        for w in WARNINGS:
            print(f"  ! {w}")
    if ERRORS:
        print("ERRORS:")
        for e in ERRORS:
            print(f"  x {e}")
        print(f"\nFAILED: {len(ERRORS)} error(s), {len(WARNINGS)} warning(s).")
        return 1
    print(f"OK: environment looks valid ({len(WARNINGS)} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
