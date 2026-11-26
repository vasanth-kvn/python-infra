# Python Infrastructure Automation

A practical DevOps project that checks multiple Linux servers, collects root disk utilization over SSH, creates JSON/CSV health reports, and optionally sends reports to a REST API.

## Features

- Reads server configuration from JSON.
- Performs a basic ICMP ping check.
- Connects to each Linux host using Paramiko SSH.
- Collects root filesystem usage using `df -P /`.
- Classifies hosts as `HEALTHY`, `WARNING`, `CRITICAL`, `OFFLINE`, or `ERROR`.
- Generates JSON and CSV reports.
- Writes logs to `logs/monitoring.log`.
- Optionally posts report JSON to an API.

## Requirements

- Python 3.9+
- Linux monitoring machine with network access to target servers.
- SSH access to target servers.
- Verified SSH host keys installed in the monitoring user's `~/.ssh/known_hosts`.

## Setup

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip iputils-ping
unzip python-infrastructure-automation.zip
cd python-infrastructure-automation

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configure servers

Edit `config/servers.json`. Replace example IPs, usernames and key paths. Do not commit private keys or real credentials.

Example:

```json
{
  "disk_warning_percent": 80,
  "disk_critical_percent": 90,
  "ssh_timeout_seconds": 8,
  "servers": [
    {
      "name": "web-server",
      "host": "10.0.1.10",
      "port": 22,
      "username": "ubuntu",
      "key_file": "/home/ubuntu/.ssh/devops-key.pem"
    }
  ]
}
```

## Prepare SSH host-key verification

From the monitoring host, obtain the host key fingerprint through a trusted channel and verify it with your server administrator. Then add the verified key to `~/.ssh/known_hosts`. Do not blindly trust an unverified key. The script rejects unknown host keys.

Ensure the private key is readable only by its owner:

```bash
chmod 600 /home/ubuntu/.ssh/devops-key.pem
```

The target account needs permission to run `df -P /`. Allow TCP port 22 from the monitoring host in firewalls/security groups.

## Run

```bash
.venv/bin/python main.py
```

Reports are written to:

- `reports/health_report.json`
- `reports/health_report.csv`

Logs are written to `logs/monitoring.log`.

## Optional REST API

Set an API URL and optional bearer token in the environment. Use a trusted HTTPS endpoint.

```bash
export HEALTH_API_URL="https://your-api.example.com/health"
export HEALTH_API_TOKEN="replace-with-secret"
.venv/bin/python main.py
```

If `HEALTH_API_URL` is not set, API submission is skipped. Never hard-code tokens or commit them to Git.

## Schedule with cron

Use absolute paths. Example (runs every five minutes):

```cron
*/5 * * * * cd /home/ubuntu/python-infrastructure-automation && /home/ubuntu/python-infrastructure-automation/.venv/bin/python main.py >> /home/ubuntu/python-infrastructure-automation/logs/cron.log 2>&1
```

## Important notes

- Ping is not definitive: ICMP may be blocked. SSH is the actual monitoring check.
- Disk monitoring currently checks only the root filesystem (`/`).
- For production, add retries/backoff, alerting, tests, log rotation, secrets management and stronger report/API access controls.
- Run this first against test hosts. The sample IPs are placeholders and will not work until replaced.

## Suggested GitHub repository contents

Commit the source code, README, requirements and sample configuration. Do not commit `.venv`, private keys, API tokens, generated reports containing infrastructure details, or sensitive logs.
