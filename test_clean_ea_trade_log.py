from datetime import date
import json

import clean_ea_trade_log


def test_clean_log_keeps_cutoff_date_and_newer_rows(tmp_path):
    log_path = tmp_path / "ea_trade_log.txt"
    original = (
        b"2026.11.24 23:59:59 | old\n"
        b"2026.11.25 00:00:00 | cutoff\n"
        b"2026.11.28 10:00:00 | current\n"
        b"unrecognized log line\n"
    )
    log_path.write_bytes(original)

    result = clean_ea_trade_log.clean_log_file(
        log_path,
        days=3,
        execution_date=date(2026, 11, 28),
    )

    assert log_path.read_bytes() == (
        b"2026.11.25 00:00:00 | cutoff\n"
        b"2026.11.28 10:00:00 | current\n"
        b"unrecognized log line\n"
    )
    assert result["cutoff"] == date(2026, 11, 25)
    assert result["removed"] == 1
    assert result["kept"] == 3
    assert result["undated"] == 1
    assert result["backup"].read_bytes() == original


def test_clean_log_preserves_utf8_bom_when_first_row_is_kept(tmp_path):
    log_path = tmp_path / "ea_trade_log.txt"
    first_row = b"\xef\xbb\xbf2026.11.28 10:00:00 | current\n"
    log_path.write_bytes(first_row + b"2026.11.24 10:00:00 | old\n")

    result = clean_ea_trade_log.clean_log_file(
        log_path,
        days=3,
        execution_date=date(2026, 11, 28),
    )

    assert log_path.read_bytes() == first_row
    assert result["removed"] == 1


def test_default_log_path_uses_selected_monitor_config(tmp_path, monkeypatch):
    monkeypatch.setattr(clean_ea_trade_log, "ROOT", tmp_path)
    whatsapp_dir = tmp_path / "MT5-Instance-2" / "MQL5" / "Files"
    wechat_dir = tmp_path / "MT5-Instance-3" / "MQL5" / "Files"
    base_config = {"signal_file": {"max_signals_in_file": 100}}
    (tmp_path / "config.json").write_text(json.dumps(base_config), encoding="utf-8")
    (tmp_path / "config.whatsapp.json").write_text(
        json.dumps({"signal_file": {"output_path": str(whatsapp_dir / "signals.txt")}}),
        encoding="utf-8",
    )
    (tmp_path / "config.wechat.json").write_text(
        json.dumps({"signal_file": {"output_path": str(wechat_dir / "signals.txt")}}),
        encoding="utf-8",
    )

    assert clean_ea_trade_log.default_log_path("whatsapp") == (
        whatsapp_dir / "ea_trade_log.txt"
    )
    assert clean_ea_trade_log.default_log_path("wechat") == (
        wechat_dir / "ea_trade_log.txt"
    )
