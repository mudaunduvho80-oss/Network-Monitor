from flask import Blueprint, jsonify
from network.network_info import get_network_info
from network.connectivity import check_internet
from network.device_scanner import scan_local_network
from router.router_manager import inspect_router

api = Blueprint("api", __name__)

@api.get("/status")
def status():
    return jsonify({"application": "NetControl", "status": "running"})

@api.get("/network-info")
def network_info():
    return jsonify(get_network_info())

@api.get("/connectivity")
def connectivity():
    return jsonify(check_internet())

@api.get("/devices")
def devices():
    network = get_network_info()
    result = scan_local_network(network.get("local_ip"), network.get("subnet_mask"))
    return jsonify(result)


@api.get("/router")
def router_details():
    network = get_network_info()
    return jsonify(inspect_router(network.get("router_ip")))


@api.get("/alerts")
def alerts_status():
    from monitoring.alert_monitor import record_connectivity
    result = check_internet()
    state = record_connectivity(result.get("connected", False), result.get("latency_ms"))
    return jsonify(state)

@api.post("/alerts/clear")
def clear_alerts():
    from monitoring.alert_monitor import clear_events
    clear_events()
    return jsonify({"cleared": True})
