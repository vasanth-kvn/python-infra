import csv
import json
from pathlib import Path
from datetime import datetime, timezone

def write_reports(results, output_dir="reports"):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_servers": len(results),
        "online_servers": sum(r["connectivity"] == "ONLINE" for r in results),
        "servers": results,
    }

    json_path = output / "health_report.json"
    csv_path = output / "health_report.csv"

    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    columns = [
        "name", "host", "checked_at", "ping", "connectivity",
        "root_disk_percent", "status", "error"
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(results)

    return json_path, csv_path, report
