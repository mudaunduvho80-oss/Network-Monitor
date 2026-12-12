"""Small, read-only active discovery for the computer's own private IPv4 subnet.

Hosts are checked with one ICMP ping each. This is not a guarantee that a device
is connected: some devices ignore ping, especially phones in power-saving mode.
"""
import concurrent.futures
import ipaddress
import platform
import re
import subprocess
from datetime import datetime, timezone
import socket


def _ping_host(ip):
    if platform.system() == "Windows":
        command = ["ping", "-n", "1", "-w", "600", str(ip)]
    else:
        command = ["ping", "-c", "1", "-W", "1", str(ip)]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=2.5, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _read_arp_cache():
    if platform.system() != "Windows":
        return {}
    try:
        output = subprocess.check_output(
            ["arp", "-a"], text=True, errors="ignore",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=4
        )
    except (OSError, subprocess.SubprocessError):
        return {}

    found = {}
    pattern = re.compile(
        r"^\s*(\d{1,3}(?:\.\d{1,3}){3})\s+"
        r"([0-9a-fA-F-]{17})\s+(\w+)", re.MULTILINE
    )
    for ip, mac, entry_type in pattern.findall(output):
        found[ip] = {
            "mac_address": mac.replace("-", ":").upper(),
            "type": entry_type
        }
    return found



def _lookup_device_name(ip):
    """Best-effort hostname lookup; many phones do not publish friendly names."""
    try:
        name = socket.gethostbyaddr(ip)[0].split(".")[0].strip()
        if name and name.lower() != ip:
            return name
    except OSError:
        pass
    if platform.system() == "Windows":
        try:
            output = subprocess.check_output(
                ["nbtstat", "-A", ip], text=True, errors="ignore", timeout=3,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            for line in output.splitlines():
                match = re.match(r"^\s*([^\s]+)\s+<00>\s+UNIQUE", line, re.I)
                if match and match.group(1) != "*":
                    return match.group(1)
        except (OSError, subprocess.SubprocessError):
            pass
    return "Unknown device"

def scan_local_network(local_ip, subnet_mask):
    """Ping-scan only a private local subnet up to /24 (max 254 host addresses)."""
    result = {
        "devices": [],
        "source": "active ICMP scan of the local private subnet",
        "network": None,
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "warning": None,
    }

    try:
        address = ipaddress.ip_address(local_ip)
        if address.version != 4 or not address.is_private:
            raise ValueError("The detected address is not a private IPv4 address.")
        network = ipaddress.ip_network(f"{local_ip}/{subnet_mask}", strict=False)
        if network.num_addresses > 256:
            result["warning"] = (
                f"Your local network ({network}) is larger than /24. "
                "For safety, automatic discovery is limited to 254 host addresses."
            )
            result["network"] = str(network)
            return result
    except (ValueError, TypeError):
        result["warning"] = "Could not determine a valid local IPv4 subnet and subnet mask."
        return result

    result["network"] = str(network)
    targets = [str(host) for host in network.hosts() if host != address]

    # Use a modest worker pool so discovery does not create excessive traffic.
    responsive = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=48) as executor:
        futures = {executor.submit(_ping_host, ip): ip for ip in targets}
        for future in concurrent.futures.as_completed(futures):
            ip = futures[future]
            try:
                if future.result():
                    responsive.append(ip)
            except Exception:
                pass

    arp_entries = _read_arp_cache()
    for ip in sorted(responsive, key=lambda item: tuple(int(part) for part in item.split('.'))):
        arp = arp_entries.get(ip, {})
        result["devices"].append({
            "ip_address": ip,
            "device_name": _lookup_device_name(ip),
            "mac_address": arp.get("mac_address", "Not available"),
            "type": "Responding to ping",
        })

    return result


def get_known_devices():
    """Compatibility helper: returns the current ARP cache only."""
    arp = _read_arp_cache()
    return [
        {"ip_address": ip, "device_name": _lookup_device_name(ip), "mac_address": value["mac_address"], "type": value["type"]}
        for ip, value in arp.items()
    ]
