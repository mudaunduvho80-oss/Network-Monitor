async function runConnectivityTest() {
  setText("internet-status", "Testing...");
  try {
    const data = await getJson("/api/connectivity");
    setText("internet-status", data.connected ? "Reachable" : "Not reachable");
    setText("ping-value", data.latency_ms === null ? "—" : `${data.latency_ms} ms`);
  } catch (error) {
    setText("internet-status", "Test failed");
    showToast("Connectivity test failed.");
  }
}
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("run-connectivity")?.addEventListener("click", runConnectivityTest);
});
