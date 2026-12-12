function showToast(message) {
  const toast = document.getElementById("toast");
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add("show");
  window.setTimeout(() => toast.classList.remove("show"), 2600);
}

async function getJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error("The server returned an error.");
  return response.json();
}

function setText(id, value) {
  const element = document.getElementById(id);
  if (element) element.textContent = value ?? "Unavailable";
}

function renderDeviceRows(targetId, devices) {
  const target = document.getElementById(targetId);
  if (!target) return;
  if (!devices || devices.length === 0) {
    target.innerHTML = '<tr><td colspan="4">No devices found.</td></tr>';
    return;
  }
  target.innerHTML = devices.map(device => `
    <tr>
      <td>${escapeHtml(device.device_name || "Unknown device")}</td>
      <td>${escapeHtml(device.ip_address)}</td>
      <td>${escapeHtml(device.mac_address)}</td>
      <td>${escapeHtml(device.type)}</td>
    </tr>`).join("");
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}
