async function loadReports() {
  try {
    const [report, status] = await Promise.all([
      getJson("/api/reports"),
      getJson("/api/status")
    ]);
    setText("report-count", report.count);
    setText("report-agent-status", status.agent_connected ? "Connected" : "Offline");
    setText("report-last-update", status.agent_received_at
      ? `Last update: ${new Date(status.agent_received_at).toLocaleString()}`
      : "Waiting for local agent");
    const message = document.getElementById("report-status");
    if (message) message.textContent = report.count
      ? "Your CSV report is ready to download."
      : "No monitoring snapshots have arrived yet. Start the local agent.";
  } catch (error) {
    setText("report-agent-status", "Unavailable");
    const message = document.getElementById("report-status");
    if (message) message.textContent = "Could not load report information.";
  }
}
document.addEventListener("DOMContentLoaded", () => {
  loadReports();
  window.setInterval(loadReports, 15000);
});
