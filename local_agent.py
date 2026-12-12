"""Run this program on the Windows laptop that is connected to the home router."""
import os
import platform
import statistics
import subprocess
import time
from datetime import datetime, timezone

import requests
from network.network_info import get_network_info
from network.device_scanner import scan_local_network
from network.connectivity import check_internet
from router.router_manager import inspect_router

CLOUD_URL = os.environ.get("NETCONTROL_URL", "").rstrip("/")
TOKEN = os.environ.get("NETCONTROL_AGENT_TOKEN", "")
INTERVAL_SECONDS = int(os.environ.get("NETCONTROL_AGENT_INTERVAL", "30"))
SPEEDTEST_INTERVAL = int(os.environ.get("NETCONTROL_SPEEDTEST_INTERVAL", "900"))
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

def measure_quality():
    target = "1.1.1.1"
    command = (["ping", "-n", "1", "-w", "1500", target] if platform.system() == "Windows"
               else ["ping", "-c", "1", "-W", "2", target])
    samples = []
    attempts = 10
    for _ in range(attempts):
        started = time.perf_counter()
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=3,
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if result.returncode == 0:
                output = result.stdout
                import re
                match = re.search(r"(?:time|time<)[=<]\s*([\d.]+)\s*ms", output, re.I)
                if match:
                    samples.append(float(match.group(1)))
                else:
                    samples.append((time.perf_counter() - started) * 1000)
        except (OSError, subprocess.SubprocessError):
            pass
        time.sleep(0.15)
    loss = round((attempts - len(samples)) / attempts * 100, 1)
    jitter = round(statistics.mean(abs(b-a) for a, b in zip(samples, samples[1:])), 2) if len(samples) > 1 else None
    latency = round(statistics.mean(samples), 2) if samples else None
    return {"packet_loss_percent": loss, "jitter_ms": jitter, "latency_ms": latency,
            "samples_received": len(samples), "samples_sent": attempts,
            "target": target, "measured_at": datetime.now(timezone.utc).isoformat()}

def run_speedtest():
    try:
        import speedtest
        tester = speedtest.Speedtest(secure=True)
        tester.get_best_server()
        download = round(tester.download() / 1_000_000, 2)
        upload = round(tester.upload() / 1_000_000, 2)
        return {"download_mbps": download, "upload_mbps": upload,
                "measured_at": datetime.now(timezone.utc).isoformat(), "error": None}
    except Exception as exc:
        return {"download_mbps": None, "upload_mbps": None,
                "measured_at": datetime.now(timezone.utc).isoformat(),
                "error": str(exc)[:240]}

def main():
    if not CLOUD_URL or not TOKEN:
        raise SystemExit("Set NETCONTROL_URL and NETCONTROL_AGENT_TOKEN before starting the agent.")
    endpoint = f"{CLOUD_URL}/api/agent/data"
    print("NetControl local agent started.")
    print(f"Sending monitoring data to {CLOUD_URL}")
    last_speedtest = 0
    bandwidth = {"download_mbps": None, "upload_mbps": None, "error": "Waiting for first speed test"}
    while True:
        try:
            network = get_network_info()
            devices = scan_local_network(network.get("local_ip"), network.get("subnet_mask"))
            connectivity = check_internet()
            performance = measure_quality()
            if time.time() - last_speedtest >= SPEEDTEST_INTERVAL:
                print("Running internet speed test...")
                bandwidth = run_speedtest()
                last_speedtest = time.time()
            router = inspect_router(network.get("router_ip"))
            payload = {"network": network, "devices": devices, "connectivity": connectivity,
                       "performance": performance, "bandwidth": bandwidth, "router": router,
                       "agent": {"hostname": platform.node(), "sent_at": datetime.now(timezone.utc).isoformat()}}
            response = requests.post(endpoint, json=payload, headers=HEADERS, timeout=30)
            response.raise_for_status()
            print(f"Data sent. Devices responding: {len(devices.get('devices', []))}; "
                  f"packet loss: {performance.get('packet_loss_percent')}%; "
                  f"download: {bandwidth.get('download_mbps')} Mbps")
        except KeyboardInterrupt:
            print("NetControl local agent stopped.")
            break
        except Exception as exc:
            print(f"Agent error: {exc}")
        time.sleep(INTERVAL_SECONDS)

if __name__ == "__main__":
    main()
