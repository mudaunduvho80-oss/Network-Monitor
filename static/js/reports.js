function loadReports() {
  let rows = [];
  try { rows = JSON.parse(localStorage.getItem("netcontrol_browser_reports_v1") || "[]"); } catch (_) {}
  setText("report-count", rows.length);
  setText("report-agent-status", "This browser");
  setText("report-last-update", rows.length ? `Last test: ${new Date(rows[0].at).toLocaleString()}` : "No tests yet");
  const message = document.getElementById("report-status");
  if (message) message.textContent = "These reports are stored only in this browser on this device. They are not shared with other visitors.";
  const link = document.querySelector('a[href="/api/reports/download"]');
  if (link) {
    link.href = "#";
    link.addEventListener("click", event => {
      event.preventDefault();
      const header = "at,latency_ms,jitter_ms,packet_loss_percent,download_mbps,upload_mbps";
      const csv = [header, ...rows.map(r => [r.at,r.latency_ms,r.jitter_ms,r.packet_loss_percent,r.download_mbps,r.upload_mbps].join(","))].join("\n");
      const url = URL.createObjectURL(new Blob([csv], {type:"text/csv"}));
      const a = document.createElement("a"); a.href = url; a.download = "netcontrol-browser-report.csv"; a.click(); URL.revokeObjectURL(url);
    });
  }
}
document.addEventListener("DOMContentLoaded", loadReports);
