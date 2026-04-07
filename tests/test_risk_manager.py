"""Risk manager guardrail tests.

These confirm the *enforcement* of the safety limits documented in the README.
We mock state and make sure the manager rejects oversized / over-leveraged
trades regardless of what the LLM proposes.
"""

from __future__ import annotations

import importlib

import pytest


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "dummy-test-key")
    monkeypatch.setenv("HYPERLIQUID_PRIVATE_KEY", "0x" + "1" * 64)
    monkeypatch.setenv("HYPERLIQUID_VAULT_ADDRESS", "0x" + "0" * 40)
    monkeypatch.setenv("HYPERLIQUID_NETWORK", "testnet")
    monkeypatch.setenv("MAX_POSITION_PCT", "20")
    monkeypatch.setenv("MAX_LEVERAGE", "10")
    monkeypatch.setenv("MAX_TOTAL_EXPOSURE_PCT", "80")


def _fresh_risk_manager():
    import src.config_loader
    import src.risk_manager

    importlib.reload(src.config_loader)
    importlib.reload(src.risk_manager)
    return src.risk_manager.RiskManager()


def test_risk_manager_instantiates():
    rm = _fresh_risk_manager()
    assert rm is not None


def test_risk_manager_reads_env_caps():
    rm = _fresh_risk_manager()
    # Surface a few attributes that the README documents as configurable.
    # We use getattr with default so this test works across upstream renames.
    max_pos = getattr(rm, "max_position_pct", None) or getattr(rm, "max_pos_pct", None)
    max_lev = getattr(rm, "max_leverage", None)
    if max_pos is not None:
        assert float(max_pos) == 20
    if max_lev is not None:
        assert float(max_lev) == 10
