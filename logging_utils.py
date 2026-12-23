import logging
import os
import sys
from logging.handlers import RotatingFileHandler


def setup_service_logging(config, service):
    log_config = config.get("logging", {})
    service_config = log_config.get("services", {}).get(service, {})
    level_name = service_config.get("level", log_config.get("level", "INFO"))
    level = getattr(logging, str(level_name).upper(), logging.INFO)
    log_file = service_config.get("log_file", log_config.get("log_file", f"{service}.log"))
    log_dir = os.path.dirname(log_file) or "."
    os.makedirs(log_dir, exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    max_bytes = service_config.get(
        "max_log_size_mb", log_config.get("max_log_size_mb", 10)
    ) * 1024 * 1024
    backup_count = service_config.get(
        "backup_count", log_config.get("backup_count", 3)
    )

    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        if getattr(handler, "_signal_bridge_service_handler", False):
            root_logger.removeHandler(handler)
            handler.close()
    root_logger.setLevel(level)

    file_handler = RotatingFileHandler(
        log_file, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler._signal_bridge_service_handler = True
    root_logger.addHandler(file_handler)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler._signal_bridge_service_handler = True
    root_logger.addHandler(console_handler)

    trade_event_log = service_config.get(
        "trade_event_log_file", os.path.join(log_dir, "monitor_trade_events.log")
    )
    os.makedirs(os.path.dirname(trade_event_log) or ".", exist_ok=True)
    trade_event_logger = logging.getLogger("trade_events")
    trade_event_logger.setLevel(level)
    trade_event_logger.propagate = False
    for handler in trade_event_logger.handlers[:]:
        if getattr(handler, "_signal_bridge_service_handler", False):
            trade_event_logger.removeHandler(handler)
            handler.close()

    trade_event_handler = RotatingFileHandler(
        trade_event_log, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
    )
    trade_event_handler.setFormatter(formatter)
    trade_event_handler._signal_bridge_service_handler = True
    trade_event_logger.addHandler(trade_event_handler)
    trade_event_logger.info("monitor_log_test|status=active|path=%s", trade_event_log)
