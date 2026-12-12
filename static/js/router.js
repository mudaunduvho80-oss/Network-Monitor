async function loadRouterInfo() {
  try {
    const data = await getJson("/api/network-info");
    setText("router-ip", data.router_ip);
    setText("local-ip", data.local_ip);
    setText("subnet-mask", data.subnet_mask);
    setText("dns-server", data.dns_server);
  } catch (error) { showToast("Could not load router information."); }
}
async function checkRouterAccess() {
  const status = document.getElementById("router-access-status");
  const links = document.getElementById("router-links");
  if (status) status.textContent = "Checking common management ports...";
  try {
    const data = await getJson("/api/router");
    if (status) status.textContent = data.message;
    if (links) {
      links.innerHTML = data.management_urls.length
        ? data.management_urls.map(url => `<div><span>${url.startsWith("https:") ? "Secure web interface" : "Web interface"}</span><strong><a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">Open router sign-in page</a></strong></div>`).join("")
        : `<div><span>Router status</span><strong>${data.reachable ? "Router responded; no web page found" : "No common management port responded"}</strong></div>`;
    }
  } catch (error) {
    if (status) status.textContent = "Could not check router access.";
    if (links) links.textContent = "Management page unavailable.";
  }
}
document.addEventListener("DOMContentLoaded", () => {
  loadRouterInfo();
  checkRouterAccess();
  document.getElementById("refresh-router")?.addEventListener("click", loadRouterInfo);
  document.getElementById("check-router")?.addEventListener("click", checkRouterAccess);
});
