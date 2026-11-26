import os
import requests

def send_report(report):
    """POST report JSON when HEALTH_API_URL is configured; otherwise skip safely."""
    url = os.getenv("HEALTH_API_URL")
    if not url:
        return "SKIPPED: HEALTH_API_URL is not configured"

    token = os.getenv("HEALTH_API_TOKEN")
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.post(url, json=report, headers=headers, timeout=10)
    response.raise_for_status()
    return f"SUCCESS: API returned HTTP {response.status_code}"
