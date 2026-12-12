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
    setText("ping-value", result.latency_ms === null ? "—" : `${result.latency_ms} ms`);
  } catch (error) {
    setText("internet-status", "Check failed");
  }
  try {
    const result = await getJson("/api/devices");
    setText("device-count", result.devices.length);
    renderDeviceRows("dashboard-devices", result.devices.slice(0, 6));
    const status = document.getElementById("dashboard-scan-status");
    if (status) status.textContent = result.warning || `Network ${result.network || "unavailable"} · Last scan: ${new Date(result.scanned_at).toLocaleTimeString()}`;
  } catch (error) {
    renderDeviceRows("dashboard-devices", []);
    setText("dashboard-scan-status", "Device discovery failed.");
  }
}
document.addEventListener("DOMContentLoaded", () => {
  loadDashboard();
  document.getElementById("refresh-network")?.addEventListener("click", loadDashboard);
  // Re-check device visibility every 20 seconds while the dashboard is open.
  window.setInterval(loadDashboard, 20000);
});
