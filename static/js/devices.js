let allDevices = [];
let scanInProgress = false;
async function loadDevices() {
  const target = document.getElementById("devices-table");
  if (!target || scanInProgress) return;
  scanInProgress = true;
  const status = document.getElementById("scan-status");
  if (status) status.textContent = "Scanning your local subnet...";
  try {
    const result = await getJson("/api/devices");
    allDevices = result.devices || [];
    renderDeviceRows("devices-table", allDevices);
    if (status) {
      status.textContent = result.warning || `${allDevices.length} device(s) responded on ${result.network || "the detected network"}. Last scan: ${new Date(result.scanned_at).toLocaleTimeString()}.`;
    }
  } catch (error) {
    target.innerHTML = '<tr><td colspan="4">Could not scan the local network.</td></tr>';
    if (status) status.textContent = "Scan failed. Check that the Flask server is running.";
  } finally {
    scanInProgress = false;
  }
}
document.addEventListener("DOMContentLoaded", () => {
  loadDevices();
  document.getElementById("refresh-devices")?.addEventListener("click", loadDevices);
  document.getElementById("device-search")?.addEventListener("input", event => {
    const term = event.target.value.toLowerCase();
    const filtered = allDevices.filter(device =>
      (device.device_name || "").toLowerCase().includes(term) ||
      device.ip_address.toLowerCase().includes(term) ||
      device.mac_address.toLowerCase().includes(term)
    );
    renderDeviceRows("devices-table", filtered);
  });
  // Refresh every 15 seconds while the devices page is open.
  window.setInterval(loadDevices, 15000);
});
