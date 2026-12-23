import json

from config_loader import load_service_config


def test_load_service_config_merges_shared_and_channel_settings(tmp_path):
    base_config = {
        "parser": {"default_symbol": "XAUUSD", "min_confidence": 0.4},
        "logging": {"level": "INFO", "max_log_size_mb": 10},
        "signal_file": {"temp_suffix": ".tmp"},
    }
    whatsapp_config = {
        "whatsapp": {"enabled": True, "group_names": ["signals"]},
        "signal_file": {"output_path": "mt5-two/signals.txt"},
        "logging": {
            "services": {
                "whatsapp": {"log_file": "logs/whatsapp/signal_bridge.log"}
            }
        },
    }
    (tmp_path / "config.json").write_text(json.dumps(base_config), encoding="utf-8")
    (tmp_path / "config.whatsapp.json").write_text(
        json.dumps(whatsapp_config), encoding="utf-8"
    )

    merged = load_service_config(
        "whatsapp", str(tmp_path / "config.whatsapp.json")
    )

    assert merged["parser"] == base_config["parser"]
    assert merged["signal_file"]["temp_suffix"] == ".tmp"
    assert merged["signal_file"]["output_path"] == "mt5-two/signals.txt"
    assert merged["whatsapp"] == whatsapp_config["whatsapp"]
    assert merged["logging"]["max_log_size_mb"] == 10
    assert (
        merged["logging"]["services"]["whatsapp"]["log_file"]
        == "logs/whatsapp/signal_bridge.log"
    )


def test_load_service_config_rejects_unknown_service():
    import pytest

    with pytest.raises(ValueError, match="Unknown monitor service"):
        load_service_config("telegram")
