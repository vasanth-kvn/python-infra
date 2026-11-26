import logging
import socket
import subprocess
from datetime import datetime, timezone

import paramiko

def ping_host(host):
    """Quick ICMP check. Some networks block ping, so SSH is the definitive check."""
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", "2", host],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=4,
        )
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False

def get_disk_usage(server, timeout=8):
    """Connect using SSH system host keys and return root filesystem usage percent."""
    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys()
    # Reject unknown host keys. Add verified target keys to ~/.ssh/known_hosts first.
    ssh.set_missing_host_key_policy(paramiko.RejectPolicy())

    try:
        ssh.connect(
            hostname=server["host"],
            port=int(server.get("port", 22)),
            username=server["username"],
            key_filename=server["key_file"],
            timeout=timeout,
            banner_timeout=timeout,
            auth_timeout=timeout,
            look_for_keys=False,
            allow_agent=False,
        )
        _stdin, stdout, stderr = ssh.exec_command("df -P /", timeout=timeout)
        output = stdout.read().decode("utf-8", errors="replace").strip()
        error = stderr.read().decode("utf-8", errors="replace").strip()
        exit_code = stdout.channel.recv_exit_status()

        if exit_code != 0:
            raise RuntimeError(error or f"df command exited with status {exit_code}")

        lines = output.splitlines()
        if len(lines) < 2:
            raise ValueError(f"Unexpected df output: {output!r}")

        # POSIX df -P columns: filesystem, blocks, used, available, capacity, mountpoint
        usage = int(lines[-1].split()[4].rstrip("%"))
        if not 0 <= usage <= 100:
            raise ValueError(f"Unexpected disk percentage: {usage}")
        return usage
    finally:
        ssh.close()

def check_server(server, config, logger=None):
    logger = logger or logging.getLogger(__name__)
    result = {
        "name": server["name"],
        "host": server["host"],
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "ping": "ONLINE" if ping_host(server["host"]) else "NO_RESPONSE",
        "connectivity": "UNKNOWN",
        "root_disk_percent": None,
        "status": "ERROR",
        "error": None,
    }

    try:
        disk = get_disk_usage(server, config.get("ssh_timeout_seconds", 8))
        result["connectivity"] = "ONLINE"
        result["root_disk_percent"] = disk

        if disk >= config["disk_critical_percent"]:
            result["status"] = "CRITICAL"
        elif disk >= config["disk_warning_percent"]:
            result["status"] = "WARNING"
        else:
            result["status"] = "HEALTHY"
    except (paramiko.SSHException, socket.error, OSError, ValueError, RuntimeError) as exc:
        result["connectivity"] = "OFFLINE" if isinstance(
            exc, (paramiko.SSHException, socket.error, TimeoutError)
        ) else "ERROR"
        result["status"] = result["connectivity"]
        result["error"] = str(exc)
        logger.exception("Monitoring failed for %s (%s)", server["name"], server["host"])
    except Exception as exc:
        result["connectivity"] = "ERROR"
        result["status"] = "ERROR"
        result["error"] = str(exc)
        logger.exception("Unexpected error for %s (%s)", server["name"], server["host"])

    return result
