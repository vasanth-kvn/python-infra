import json
from pathlib import Path

def load_config(path="config/servers.json"):
    config_path = Path(path)
    with config_path.open(encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config.get("servers"), list):
        raise ValueError("'servers' must be a list in the JSON configuration")

    for index, server in enumerate(config["servers"], start=1):
        for required in ("name", "host", "username", "key_file"):
            if not server.get(required):
                raise ValueError(f"Server #{index} is missing '{required}'")

    warning = int(config.get("disk_warning_percent", 80))
    critical = int(config.get("disk_critical_percent", 90))
    if not 0 <= warning < critical <= 100:
        raise ValueError("Disk thresholds must satisfy 0 <= warning < critical <= 100")

    config["disk_warning_percent"] = warning
    config["disk_critical_percent"] = critical
    return config
