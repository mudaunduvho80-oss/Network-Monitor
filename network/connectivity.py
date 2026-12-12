import platform
import subprocess
import time

def check_internet():
    target = "1.1.1.1"
    command = ["ping", "-n", "1", "-w", "2000", target] if platform.system() == "Windows" else ["ping", "-c", "1", "-W", "2", target]
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            command, capture_output=True, text=True,
            timeout=4, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
        elapsed = round((time.perf_counter() - started) * 1000, 1)
        return {
            "connected": completed.returncode == 0,
            "latency_ms": elapsed if completed.returncode == 0 else None,
            "target": target
        }
    except (OSError, subprocess.SubprocessError):
        return {"connected": False, "latency_ms": None, "target": target}
