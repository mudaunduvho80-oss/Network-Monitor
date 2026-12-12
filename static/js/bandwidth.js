async function loadBandwidth() {
  const status = document.getElementById("bandwidth-status");
  try {
    const data = await getJson("/api/bandwidth");
    setText("download-speed", data.download_mbps == null ? "Testing..." : `${data.download_mbps} Mbps`);
    setText("upload-speed", data.upload_mbps == null ? "Testing..." : `${data.upload_mbps} Mbps`);
    if (status) status.textContent = data.measured_at
      ? `Last speed test: ${new Date(data.measured_at).toLocaleString()}${data.error ? " · " + data.error : ""}`
      : "Waiting for the first speed test.";
  } catch (error) {
    setText("download-speed", "Agent offline");
    setText("upload-speed", "Agent offline");
    if (status) status.textContent = "Start the local monitoring agent on your laptop to measure bandwidth.";
  }
}
document.addEventListener("DOMContentLoaded", () => {
  loadBandwidth();
  document.getElementById("refresh-bandwidth")?.addEventListener("click", loadBandwidth);
  window.setInterval(loadBandwidth, 30000);
});
