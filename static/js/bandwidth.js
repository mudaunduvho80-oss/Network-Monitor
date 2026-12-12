async function loadBandwidth() {
  const status = document.getElementById("bandwidth-status");
  if (status) status.textContent = "Testing this browser's connection to NetControl...";
  try {
    const startDown = performance.now();
    const downResponse = await fetch(`/api/browser-test/download?test=${Date.now()}`, { cache: "no-store" });
    if (!downResponse.ok) throw new Error("Download test failed");
    const downData = await downResponse.arrayBuffer();
    const down = downData.byteLength * 8 / 1_000_000 / ((performance.now() - startDown) / 1000);
    const payload = new Uint8Array(512 * 1024);
    for (let offset = 0; offset < payload.length; offset += 65536) crypto.getRandomValues(payload.subarray(offset, Math.min(offset + 65536, payload.length)));
    const startUp = performance.now();
    const upResponse = await fetch("/api/browser-test/upload", { method: "POST", body: payload, cache: "no-store" });
    if (!upResponse.ok) throw new Error("Upload test failed");
    await upResponse.json();
    const up = payload.byteLength * 8 / 1_000_000 / ((performance.now() - startUp) / 1000);
    setText("download-speed", `${down.toFixed(2)} Mbps`);
    setText("upload-speed", `${up.toFixed(2)} Mbps`);
    if (status) status.textContent = `Browser-to-NetControl server throughput · Tested ${new Date().toLocaleTimeString()}. Results can vary with server location and load.`;
  } catch (_) {
    setText("download-speed", "Test failed"); setText("upload-speed", "Test failed");
    if (status) status.textContent = "The browser connection test could not complete.";
  }
}
document.addEventListener("DOMContentLoaded", () => {
  loadBandwidth();
  document.getElementById("refresh-bandwidth")?.addEventListener("click", loadBandwidth);
});
