import csv
import hmac
import io
import os
from datetime import datetime, timezone
from flask import Blueprint, jsonify, request, Response
from backend.agent_store import save_agent_data, get_latest, get_history
from network.network_info import get_network_info
from network.connectivity import check_internet
from network.device_scanner import scan_local_network
from router.router_manager import inspect_router

api = Blueprint("api", __name__)

def _agent_is_fresh(data):
    if not data or not data.get("received_at"):
        return False
    try:
        received = datetime.fromisoformat(data["received_at"])
        age = (datetime.now(timezone.utc) - received).total_seconds()
        return age <= 90
    except (ValueError, TypeError):
        return False

@api.get("/status")
def status():
    latest = get_latest()
    return jsonify({"application": "NetControl", "status": "running",
                    "agent_connected": _agent_is_fresh(latest),
                    "agent_received_at": latest.get("received_at") if latest else None})

@api.get("/agent/data")
def agent_data():
    latest = get_latest()
    if not _agent_is_fresh(latest):
        return jsonify({"connected": False, "message": "Local monitoring agent is not connected. Start the agent on your laptop."}), 503
    return jsonify({"connected": True, **latest})

@api.post("/agent/data")
def receive_agent_data():
    expected = os.environ.get("NETCONTROL_AGENT_TOKEN", "")
    supplied = request.headers.get("Authorization", "")
    if not expected or not hmac.compare_digest(supplied, f"Bearer {expected}"):
        return jsonify({"error": "Unauthorized agent"}), 401
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "A JSON monitoring payload is required"}), 400
    required = ("network", "devices", "connectivity", "performance", "bandwidth")
    if any(key not in payload for key in required):
        return jsonify({"error": "Monitoring payload is incomplete"}), 400
    save_agent_data(payload)
    return jsonify({"accepted": True})

@api.get("/network-info")
def network_info():
    latest = get_latest()
    if _agent_is_fresh(latest):
        return jsonify(latest.get("network", {}))
    return jsonify({"hostname": "Waiting for local agent", "local_ip": "Unavailable",
                    "connection_type": "Local agent not connected", "router_ip": "Unavailable",
                    "subnet_mask": "Unavailable", "dns_server": "Unavailable"})

@api.get("/connectivity")
def connectivity():
    latest = get_latest()
    if _agent_is_fresh(latest):
        return jsonify(latest.get("connectivity", {}))
    return jsonify({"connected": False, "latency_ms": None, "message": "Local agent not connected"})

@api.get("/devices")
def devices():
    latest = get_latest()
    if _agent_is_fresh(latest):
        return jsonify(latest.get("devices", {}))
    return jsonify({"devices": [], "network": None, "warning": "Start the local monitoring agent on your laptop to discover home-network devices.", "scanned_at": None})

@api.get("/router")
def router_details():
    latest = get_latest()
    if _agent_is_fresh(latest):
        return jsonify(latest.get("router", {}))
    return jsonify({"router_ip": "Unavailable", "reachable": False, "open_ports": [],
                    "management_urls": [], "message": "Start the local monitoring agent on your laptop."})

@api.get("/performance")
def performance():
    latest = get_latest()
    if not _agent_is_fresh(latest):
        return jsonify({"connected": False, "message": "Local agent not connected"}), 503
    return jsonify(latest.get("performance", {}))

@api.get("/bandwidth")
def bandwidth():
    latest = get_latest()
    if not _agent_is_fresh(latest):
        return jsonify({"connected": False, "download_mbps": None, "upload_mbps": None}), 503
    return jsonify({"connected": True, **latest.get("bandwidth", {})})

@api.get("/reports")
def reports():
    history = get_history()
    return jsonify({"count": len(history), "history": history})

@api.get("/reports/download")
def download_report():
    history = get_history()
    output = io.StringIO()
    fields = ["received_at", "hostname", "local_ip", "router_ip", "device_count",
              "internet_connected", "latency_ms", "packet_loss_percent", "jitter_ms",
              "download_mbps", "upload_mbps"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for item in history:
        network = item.get("network", {})
        devices = item.get("devices", {}).get("devices", [])
        conn = item.get("connectivity", {})
        perf = item.get("performance", {})
        band = item.get("bandwidth", {})
        writer.writerow({
            "received_at": item.get("received_at"), "hostname": network.get("hostname"),
            "local_ip": network.get("local_ip"), "router_ip": network.get("router_ip"),
            "device_count": len(devices), "internet_connected": conn.get("connected"),
            "latency_ms": conn.get("latency_ms"),
            "packet_loss_percent": perf.get("packet_loss_percent"),
            "jitter_ms": perf.get("jitter_ms"),
            "download_mbps": band.get("download_mbps"), "upload_mbps": band.get("upload_mbps")
        })
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=netcontrol-report.csv"})

@api.get("/alerts")
def alerts_status():
    latest = get_latest()
    if _agent_is_fresh(latest):
        from monitoring.alert_monitor import record_connectivity
        result = latest.get("connectivity", {})
        return jsonify(record_connectivity(result.get("connected", False), result.get("latency_ms")))
    return jsonify({"online": False, "latency_ms": None, "checked_at": None,
                    "events": [], "message": "Local monitoring agent is not connected."})

@api.post("/alerts/clear")
def clear_alerts():
    from monitoring.alert_monitor import clear_events
    clear_events()
    return jsonify({"cleared": True})


@api.get("/browser-test/download")
def browser_test_download():
    # A small uncached payload used by each visitor's browser to estimate
    # throughput between that browser and this NetControl server.
    from flask import make_response
    import secrets
    size = 2 * 1024 * 1024
    response = make_response(secrets.token_bytes(size))
    response.headers["Content-Type"] = "application/octet-stream"
    response.headers["Content-Length"] = str(size)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return response


@api.post("/browser-test/upload")
def browser_test_upload():
    # Consume the visitor's test payload without retaining its contents.
    request.get_data(cache=False)
    response = jsonify({"received": True})
    response.headers["Cache-Control"] = "no-store"
    return response
