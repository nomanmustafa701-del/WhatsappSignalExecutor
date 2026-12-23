import logging

from logging_utils import setup_service_logging


def test_service_logs_and_trade_events_use_separate_directories(tmp_path):
    log_config = {
        "level": "INFO",
        "max_log_size_mb": 1,
        "backup_count": 1,
        "services": {
            "whatsapp": {"log_file": str(tmp_path / "whatsapp" / "signal_bridge.log")},
            "wechat": {"log_file": str(tmp_path / "wechat" / "wechat_monitor.log")},
        },
    }
    root_logger = logging.getLogger()
    trade_event_logger = logging.getLogger("trade_events")
    root_level = root_logger.level
    trade_event_level = trade_event_logger.level
    trade_event_propagate = trade_event_logger.propagate

    try:
        setup_service_logging({"logging": log_config}, "whatsapp")
        logging.getLogger("test.whatsapp").info("whatsapp-only")
        trade_event_logger.info("whatsapp-event")

        setup_service_logging({"logging": log_config}, "wechat")
        logging.getLogger("test.wechat").info("wechat-only")
        trade_event_logger.info("wechat-event")

        for handler in root_logger.handlers + trade_event_logger.handlers:
            handler.flush()

        whatsapp_log = (tmp_path / "whatsapp" / "signal_bridge.log").read_text(
            encoding="utf-8"
        )
        whatsapp_events = (
            tmp_path / "whatsapp" / "monitor_trade_events.log"
        ).read_text(encoding="utf-8")
        wechat_log = (tmp_path / "wechat" / "wechat_monitor.log").read_text(
            encoding="utf-8"
        )
        wechat_events = (
            tmp_path / "wechat" / "monitor_trade_events.log"
        ).read_text(encoding="utf-8")

        assert "whatsapp-only" in whatsapp_log
        assert "wechat-only" not in whatsapp_log
        assert "whatsapp-event" in whatsapp_events
        assert "wechat-event" not in whatsapp_events
        assert "wechat-only" in wechat_log
        assert "whatsapp-only" not in wechat_log
        assert "wechat-event" in wechat_events
        assert "whatsapp-event" not in wechat_events
    finally:
        for logger in (root_logger, trade_event_logger):
            for handler in logger.handlers[:]:
                if getattr(handler, "_signal_bridge_service_handler", False):
                    logger.removeHandler(handler)
                    handler.close()
        root_logger.setLevel(root_level)
        trade_event_logger.setLevel(trade_event_level)
        trade_event_logger.propagate = trade_event_propagate
