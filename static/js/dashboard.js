async function measureBrowserConnection() {
  const status = document.getElementById("internet-status");
  setText("internet-status", "Testing...");
  setText("download-speed", "Testing...");
  setText("upload-speed", "Testing...");
  const samples = [];
  let failures = 0;
  for (let i = 0; i < 5; i++) {
    const started = performance.now();
    try {
      const response = await fetch(`/api/status?probe=${Date.now()}-${i}`, { cache: "no-store" });
      if (!response.ok) throw new Error("Probe failed");
      await response.json();
      samples.push(performance.now() - started);
    } catch (_) { failures++; }
  }
  const latency = samples.length ? samples.reduce((a, b) => a + b, 0) / samples.length : null;
  const jitter = samples.length > 1 ? samples.slice(1).reduce((sum, v, i) => sum + Math.abs(v - samples[i]), 0) / (samples.length - 1) : null;
  setText("internet-status", latency == null ? "Unavailable" : "Connected");
  setText("ping-value", latency == null ? "—" : `${latency.toFixed(0)} ms`);
  setText("packet-loss", `${(failures / 5 * 100).toFixed(0)}%`);
  setText("jitter-value", jitter == null ? "—" : `${jitter.toFixed(1)} ms`);

  async function speedTest(path, method) {
    const started = performance.now();
    let response;
    if (method === "download") {
      response = await fetch(`/api/browser-test/download?test=${Date.now()}`, { cache: "no-store" });
      if (!response.ok) throw new Error("Download test failed");
      const data = await response.arrayBuffer();
      return (data.byteLength * 8 / 1_000_000) / ((performance.now() - started) / 1000);
    }
    const payload = new Uint8Array(512 * 1024);
    for (let offset = 0; offset < payload.length; offset += 65536) window.crypto.getRandomValues(payload.subarray(offset, Math.min(offset + 65536, payload.length)));
    response = await fetch("/api/browser-test/upload", { method: "POST", body: payload, cache: "no-store" });
    if (!response.ok) throw new Error("Upload test failed");
    await response.json();
    return (payload.byteLength * 8 / 1_000_000) / ((performance.now() - started) / 1000);
  }
  try {
    const down = await speedTest("/api/browser-test/download", "download");
    setText("download-speed", `${down.toFixed(2)} Mbps`);
    const up = await speedTest("/api/browser-test/upload", "upload");
    setText("upload-speed", `${up.toFixed(2)} Mbps`);
    saveBrowserReport({ at: new Date().toISOString(), latency_ms: latency, jitter_ms: jitter, packet_loss_percent: failures / 5 * 100, download_mbps: down, upload_mbps: up });
  } catch (_) {
    setText("download-speed", "Test failed");
    setText("upload-speed", "Test failed");
  }
  const scan = document.getElementById("dashboard-scan-status");
  if (scan) scan.textContent = "Connected-device discovery needs a local agent or router integration. This browser test does not scan your Wi-Fi.";
  setText("device-count", "Not available");
  ["hostname", "router-ip", "local-ip", "connection-type", "subnet-mask", "dns-server"].forEach(id => setText(id, "Not exposed by browser"));
}
function saveBrowserReport(item) {
  try {
    const key = "netcontrol_browser_reports_v1";
    const rows = JSON.parse(localStorage.getItem(key) || "[]");
    rows.unshift(item);
    localStorage.setItem(key, JSON.stringify(rows.slice(0, 100)));
  } catch (_) {}
}
document.addEventListener("DOMContentLoaded", () => {
  measureBrowserConnection();
  document.getElementById("refresh-network")?.addEventListener("click", measureBrowserConnection);
  window.setInterval(measureBrowserConnection, 60000);
});
