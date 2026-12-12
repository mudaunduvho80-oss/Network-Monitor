import socket
import subprocess
import platform

def _default_local_ip():
    """Find the IP used for the default route without sending application data."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 80))  # Documentation-only address; no packet is sent.
        return sock.getsockname()[0]
    except OSError:
        return "Unavailable"
    finally:
        sock.close()

def _windows_details(local_ip=None):
    """Read gateway, mask and DNS from the adapter carrying the active local IP."""
    details = {}
    try:
        output = subprocess.check_output(
            ["ipconfig", "/all"], text=True, errors="ignore",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
        blocks = [block for block in output.split("\n\n") if block.strip()]
        selected = None
        if local_ip and local_ip != "Unavailable":
            for block in blocks:
                if local_ip in block:
                    selected = block
                    break
        if selected is None:
            selected = output

        for line in selected.splitlines():
            stripped = line.strip()
            lower = stripped.lower()
            if "default gateway" in lower and ":" in stripped:
                value = stripped.split(":", 1)[1].strip()
                if value:
                    details["router_ip"] = value
            elif "subnet mask" in lower and ":" in stripped:
                value = stripped.split(":", 1)[1].strip()
                if value:
                    details["subnet_mask"] = value
            elif "dns servers" in lower and ":" in stripped:
                value = stripped.split(":", 1)[1].strip()
                if value:
                    details["dns_server"] = value
        return details
    except (OSError, subprocess.SubprocessError):
        return details

def get_network_info():
    result = {
        "hostname": socket.gethostname(),
        "local_ip": _default_local_ip(),
        "connection_type": "Detected from active network interface",
        "operating_system": platform.system(),
        "router_ip": "Unavailable",
        "subnet_mask": "Unavailable",
        "dns_server": "Unavailable",
    }
    if platform.system() == "Windows":
        result.update(_windows_details(result["local_ip"]))
    return result
