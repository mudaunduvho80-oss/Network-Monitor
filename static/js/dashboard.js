async function loadDashboard() {
  try {
    const network = await getJson("/api/network-info");
    setText("hostname", network.hostname);
    setText("router-ip", network.router_ip);
    setText("local-ip", network.local_ip);
    setText("connection-type", network.connection_type);
    setText("subnet-mask", network.subnet_mask);
    setText("dns-server", network.dns_server);
  } catch (error) {
    showToast("Could not load network information.");
  }
  try {
    const result = await getJson("/api/connectivity");
    setText("internet-status", result.connected ? "Connected" : "Not reachable");
    setText("ping-value", result.latency_ms == null ? "—" : `${result.latency_ms} ms`);
  } catch (error) {
    setText("internet-status", "Agent offline");
  }
  try {
    const result = await getJson("/api/devices");
    const devices = result.devices || [];
    setText("device-count", devices.length);
    renderDeviceRows("dashboard-devices", devices.slice(0, 6));
    const status = document.getElementById("dashboard-scan-status");
    if (status) status.textContent = result.warning || `Network ${result.network || "unavailable"} · Last scan: ${result.scanned_at ? new Date(result.scanned_at).toLocaleTimeString() : "unknown"}`;
  } catch (error) {
    setText("device-count", "—");
    renderDeviceRows("dashboard-devices", []);
    setText("dashboard-scan-status", "Local monitoring agent is not connected.");
  }
  try {
    const performance = await getJson("/api/performance");
    setText("packet-loss", performance.packet_loss_percent == null ? "Not available" : `${performance.packet_loss_percent}%`);
    setText("jitter-value", performance.jitter_ms == null ? "Not available" : `${performance.jitter_ms} ms`);
  } catch (error) {
    setText("packet-loss", "Agent offline");
    setText("jitter-value", "Agent offline");
  }
  try {
    const bandwidth = await getJson("/api/bandwidth");
    setText("download-speed", bandwidth.download_mbps == null ? "Testing..." : `${bandwidth.download_mbps} Mbps`);
    setText("upload-speed", bandwidth.upload_mbps == null ? "Testing..." : `${bandwidth.upload_mbps} Mbps`);
  } catch (error) {
    setText("download-speed", "Agent offline");
    setText("upload-speed", "Agent offline");
  }
}
document.addEventListener("DOMContentLoaded", () => {
  loadDashboard();
  document.getElementById("refresh-network")?.addEventListener("click", loadDashboard);
  window.setInterval(loadDashboard, 20000);
});
