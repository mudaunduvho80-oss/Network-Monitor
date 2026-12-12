async function runConnectivityTest() {
  setText("internet-status", "Testing...");
  try {
    const data = await getJson("/api/connectivity");
    setText("internet-status", data.connected ? "Reachable" : "Not reachable");
    setText("ping-value", data.latency_ms == null ? "—" : `${data.latency_ms} ms`);
  } catch (error) {
    setText("internet-status", "Agent offline");
    showToast("Start the local monitoring agent to run network tests.");
  }
  try {
    const data = await getJson("/api/performance");
    setText("packet-loss", data.packet_loss_percent == null ? "—" : `${data.packet_loss_percent}%`);
    setText("jitter-value", data.jitter_ms == null ? "—" : `${data.jitter_ms} ms`);
  } catch (error) {
    setText("packet-loss", "Agent offline");
    setText("jitter-value", "Agent offline");
  }
}
document.addEventListener("DOMContentLoaded", () => {
  runConnectivityTest();
  document.getElementById("run-connectivity")?.addEventListener("click", runConnectivityTest);
  window.setInterval(runConnectivityTest, 30000);
});
