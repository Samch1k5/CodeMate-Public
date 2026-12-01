import asyncio

import pytest
from pydantic import SecretStr, ValidationError


def test_settings_read_credentials_from_environment(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "123456789:" + "A" * 35)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-anthropic-key")
    monkeypatch.setenv("PAYMENT_TOKEN", "test-payment-token")
    from Data.config_reader import Settings
    settings = Settings(_env_file=None)
    assert isinstance(settings.bot_token, SecretStr)
    assert settings.bot_token.get_secret_value() == "123456789:" + "A" * 35
    assert settings.anthropic_api_key.get_secret_value() == "test-anthropic-key"


def test_settings_require_all_credentials(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "123456789:" + "A" * 35)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-key")
    monkeypatch.setenv("PAYMENT_TOKEN", "test-payment-token")
    from Data.config_reader import Settings
    for key in ("BOT_TOKEN", "ANTHROPIC_API_KEY", "PAYMENT_TOKEN"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_database_initialization_creates_schema_and_seed_data(monkeypatch, tmp_path):
    import importlib

    monkeypatch.setenv("BOT_TOKEN", "123456789:" + "A" * 35)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-key")
    monkeypatch.setenv("PAYMENT_TOKEN", "test-payment-token")
    module = importlib.import_module("Utils.database_manager")
    manager = module.DatabaseManager(db_name=str(tmp_path / "test.db"))

    async def check_database():
        await manager.initialize()
        await manager.initialize()
        user_table = await manager.get_table_info("users")
        function_rows = await manager.get_table_info("functions")
        assert user_table == []
        assert {row[0] for row in function_rows} == set(module.FUNCTIONS_CALLBACK_LIST)
        assert len(function_rows) == len(module.FUNCTIONS_CALLBACK_LIST)

    asyncio.run(check_database())


def test_application_imports_without_network(monkeypatch, tmp_path):
    import os
    import subprocess
    import sys
    from pathlib import Path

    env = os.environ.copy()
    env.update(BOT_TOKEN="123456789:" + "A" * 35,
               ANTHROPIC_API_KEY="test-anthropic-key", PAYMENT_TOKEN="test-payment-token")
    env["PYTHONPATH"] = str(Path(__file__).resolve().parent)
    subprocess.run([sys.executable, "-c", "import main"], cwd=tmp_path,
                   env=env, check=True, timeout=30)
