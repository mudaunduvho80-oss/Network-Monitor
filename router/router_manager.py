"""Read-only generic router management-interface detection."""
import socket

def inspect_router(router_ip):
    if not router_ip or router_ip == "Unavailable":
        return {"router_ip": "Unavailable", "reachable": False, "open_ports": [],
                "management_urls": [], "message": "No default gateway was detected."}
    ports = {80: "HTTP", 443: "HTTPS", 22: "SSH", 23: "Telnet",
             8080: "HTTP alternate", 8443: "HTTPS alternate"}
    opened = []
    for port, service in ports.items():
        try:
            with socket.create_connection((router_ip, port), timeout=0.7):
                opened.append({"port": port, "service": service})
        except OSError:
            pass
    urls = []
    for port in (80, 443, 8080, 8443):
        if any(item["port"] == port for item in opened):
            scheme = "https" if port in (443, 8443) else "http"
            suffix = "" if port in (80, 443) else f":{port}"
            urls.append(f"{scheme}://{router_ip}{suffix}/")
    message = ("A possible router management page was detected. Sign in with authorised router credentials."
               if urls else "No common web management port responded. The router may use another port or a vendor app.")
    return {"router_ip": router_ip, "reachable": bool(opened), "open_ports": opened,
            "management_urls": urls, "message": message}
