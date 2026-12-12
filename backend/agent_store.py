from collections import deque
from datetime import datetime, timezone
from threading import Lock

_lock = Lock()
_latest = None
_history = deque(maxlen=500)

def save_agent_data(payload):
    global _latest
    received = datetime.now(timezone.utc).isoformat()
    snapshot = dict(payload)
    snapshot["received_at"] = received
    with _lock:
        _latest = snapshot
        _history.append(snapshot)
    return snapshot

def get_latest():
    with _lock:
        return dict(_latest) if _latest else None

def get_history():
    with _lock:
        return [dict(item) for item in _history]
