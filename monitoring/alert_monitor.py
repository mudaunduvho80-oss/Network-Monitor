from datetime import datetime
from threading import Lock

_lock = Lock()
_previous = None
_events = []
_next_id = 1

def record_connectivity(is_online, latency_ms=None):
    global _previous, _next_id
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    with _lock:
        if _previous is None:
            _previous = is_online
            _events.insert(0, {"id": _next_id, "type": "info",
                "title": "Monitoring started",
                "message": "Internet connection is currently online." if is_online else "Internet connection is currently offline.",
                "timestamp": now})
            _next_id += 1
        elif is_online != _previous:
            _events.insert(0, {"id": _next_id,
                "type": "success" if is_online else "critical",
                "title": "Internet connection restored" if is_online else "Internet connection lost",
                "message": "NetControl detected that internet access has returned." if is_online else "NetControl detected that internet access is unavailable.",
                "timestamp": now})
            _next_id += 1
            _previous = is_online
        return {"online": is_online, "latency_ms": latency_ms,
                "checked_at": now, "events": list(_events)}

def clear_events():
    with _lock:
        _events.clear()
