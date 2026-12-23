from signal_writer import resolve_signal_paths


def test_resolve_signal_paths_uses_channel_specific_queues():
    config = {
        "output_path": "legacy/signals.txt",
        "processed_path": "legacy/signals.processed.txt",
        "output_paths": {
            "whatsapp": "whatsapp/signals.txt",
            "wechat": "wechat/signals.txt",
        },
        "processed_paths": {
            "whatsapp": "whatsapp/signals.processed.txt",
            "wechat": "wechat/signals.processed.txt",
        },
    }

    assert resolve_signal_paths(config, "whatsapp") == (
        "whatsapp/signals.txt",
        "whatsapp/signals.processed.txt",
    )
    assert resolve_signal_paths(config, "wechat") == (
        "wechat/signals.txt",
        "wechat/signals.processed.txt",
    )


def test_source_specific_processed_path_defaults_beside_queue():
    config = {
        "output_path": "legacy/signals.txt",
        "processed_path": "legacy/signals.processed.txt",
        "output_paths": {"wechat": "wechat/signals.txt"},
    }

    assert resolve_signal_paths(config, "wechat") == (
        "wechat/signals.txt",
        "wechat/signals.processed.txt",
    )


def test_resolve_signal_paths_preserves_legacy_config():
    config = {
        "output_path": "legacy/signals.txt",
        "processed_path": "legacy/archive.txt",
    }

    assert resolve_signal_paths(config, "whatsapp") == (
        "legacy/signals.txt",
        "legacy/archive.txt",
    )
