function alertEscape(value) {
  return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function renderAlertHistory(events) {
  const body = document.getElementById("alerts-list");
  if (!body) return;
  if (!events || !events.length) {
    body.innerHTML = '<tr><td colspan="4">No alerts recorded yet. Monitoring is active.</td></tr>';
    return;
  }
  body.innerHTML = events.slice().reverse().map(event => {
    const severity = event.type === "critical" ? "Critical" : event.type === "success" ? "Restored" : "Information";
    return `<tr><td>${alertEscape(severity)}</td><td>${alertEscape(event.title)}</td><td>${alertEscape(event.message)}</td><td>${alertEscape(new Date(event.timestamp).toLocaleString())}</td></tr>`;
  }).join("");
}
async function pollAlerts() {
  const status = document.getElementById("alert-online-status");
  const latency = document.getElementById("alert-latency");
  const last = document.getElementById("alert-last-check");
  const feedback = document.getElementById("alert-feedback");
  try {
    const response = await fetch("/api/alerts", {cache:"no-store"});
    if (!response.ok) throw new Error("Request failed");
    const data = await response.json();
    if (status) status.textContent = data.online ? "ONLINE" : "OFFLINE";
    if (latency) latency.textContent = data.latency_ms == null ? "--" : `${data.latency_ms} ms`;
    if (last) last.textContent = `Last checked: ${new Date(data.checked_at).toLocaleTimeString()}`;
    if (feedback) feedback.textContent = data.online
      ? "Internet connection is available. NetControl is monitoring for changes."
      : "Internet connection is unavailable. NetControl has recorded the offline state.";
    renderAlertHistory(data.events);
  } catch (error) {
    if (status) status.textContent = "MONITOR ERROR";
    if (feedback) feedback.textContent = "Cannot reach the local NetControl server. Make sure python run.py is still running.";
  }
}
document.addEventListener("DOMContentLoaded", () => {
  pollAlerts();
  setInterval(pollAlerts, 5000);
  document.getElementById("clear-alerts")?.addEventListener("click", async () => {
    await fetch("/api/alerts/clear", {method:"POST"});
    pollAlerts();
  });
});
