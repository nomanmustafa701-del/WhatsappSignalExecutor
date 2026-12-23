import json
import os


def deep_merge(base, overlay):
    merged = dict(base)
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(config_path="config.json", extra_config_paths=None):
    merged = {}
    paths = [config_path]
    if extra_config_paths:
        paths.extend(extra_config_paths)

    for path in paths:
        if not path or not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as handle:
            merged = deep_merge(merged, json.load(handle))
    return merged


def load_service_config(service, service_config_path=None):
    if service not in ("whatsapp", "wechat"):
        raise ValueError(f"Unknown monitor service: {service}")

    if service_config_path is None:
        service_config_path = f"config.{service}.json"
    service_config_path = os.path.abspath(service_config_path)
    config_directory = os.path.dirname(service_config_path)
    base_config_path = os.path.join(config_directory, "config.json")
    if not os.path.isfile(base_config_path):
        raise FileNotFoundError(f"Shared configuration not found: {base_config_path}")
    if not os.path.isfile(service_config_path):
        raise FileNotFoundError(f"Service configuration not found: {service_config_path}")

    return load_config(base_config_path, [service_config_path])
