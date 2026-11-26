import logging
from pathlib import Path

from scripts.config_loader import load_config
from scripts.monitor import check_server
from scripts.report import write_reports
from scripts.api_client import send_report

def configure_logging():
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        filename="logs/monitoring.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    return logging.getLogger("infra-monitor")

def main():
    logger = configure_logging()
    config = load_config()
    results = []

    for server in config["servers"]:
        print(f"Checking {server['name']} ({server['host']}) ...")
        result = check_server(server, config, logger)
        results.append(result)
        print(
            f"  Connectivity: {result['connectivity']} | "
            f"Disk: {result['root_disk_percent']}% | Status: {result['status']}"
        )

    json_path, csv_path, report = write_reports(results)
    print(f"\nJSON report: {json_path}")
    print(f"CSV report:  {csv_path}")

    try:
        print(send_report(report))
    except Exception:
        logger.exception("REST API report submission failed")
        print("API submission failed. See logs/monitoring.log")

if __name__ == "__main__":
    main()
