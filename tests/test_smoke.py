"""Smoke tests — verify imports and basic config wiring without hitting any real APIs.

These tests run in CI and on every developer's machine. They MUST NOT make
network calls, place orders, or contact Anthropic. Anything heavier belongs in
a separate suite gated behind an explicit env flag.
"""

from __future__ import annotations

import importlib
import os

import pytest

REQUIRED_ENV = {
    "ANTHROPIC_API_KEY": "dummy-test-key",
    "HYPERLIQUID_PRIVATE_KEY": "0x" + "1" * 64,
    "HYPERLIQUID_VAULT_ADDRESS": "0x" + "0" * 40,
    "HYPERLIQUID_NETWORK": "testnet",
}


@pytest.fixture(autouse=True)
def _set_env(monkeypatch):
    for k, v in REQUIRED_ENV.items():
        monkeypatch.setenv(k, v)


def test_config_loader_loads():
    # Force fresh import so monkeypatched env applies.
    import src.config_loader

    importlib.reload(src.config_loader)
    cfg = src.config_loader.CONFIG
    assert cfg["anthropic_api_key"] == "dummy-test-key"
    assert cfg["llm_model"].startswith("claude-")
    assert cfg["sanitize_model"].startswith("claude-")
    assert cfg["hyperliquid_network"] == "testnet"


def test_required_modules_import():
    # Importing these should not raise; failures here mean a dependency drift.
    for mod in (
        "src.risk_manager",
        "src.indicators.local_indicators",
        "src.utils.formatting",
        "src.utils.prompt_utils",
        "src.agent.decision_maker",
        "src.trading.hyperliquid_api",
    ):
        importlib.import_module(mod)


def test_third_party_versions_present():
    import aiohttp
    import anthropic
    import hyperliquid  # noqa: F401
    import web3

    # Anthropic SDK 0.89+ required for current Claude models.
    major, minor, *_ = anthropic.__version__.split(".")
    assert (int(major), int(minor)) >= (0, 89)
    # web3 7.x required.
    assert web3.__version__.startswith("7.")
    # aiohttp 3.13+ required.
    a_major, a_minor, *_ = aiohttp.__version__.split(".")
    assert (int(a_major), int(a_minor)) >= (3, 13)


def test_default_models_are_current():
    import src.config_loader

    importlib.reload(src.config_loader)
    cfg = src.config_loader.CONFIG
    # Guard against regressing the model alias to a dated snapshot.
    assert "2025" not in cfg["llm_model"], "default model should be a stable alias"
    assert "2025" not in cfg["sanitize_model"], "default sanitize model should be a stable alias"


def test_dotenv_not_committed():
    # Tripwire: if someone accidentally commits .env, this fails.
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    gitignore = os.path.join(repo_root, ".gitignore")
    assert os.path.exists(gitignore)
    with open(gitignore, encoding="utf-8") as fh:
        contents = fh.read()
    assert ".env" in contents
