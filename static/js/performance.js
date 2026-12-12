async function runConnectivityTest() {
  setText("internet-status", "Testing...");
  const times = []; let failed = 0;
  for (let i = 0; i < 8; i++) {
    const start = performance.now();
    try {
      const r = await fetch(`/api/status?latency=${Date.now()}-${i}`, { cache: "no-store" });
      if (!r.ok) throw new Error();
      await r.json(); times.push(performance.now() - start);
    } catch (_) { failed++; }
  }
  const avg = times.length ? times.reduce((a,b)=>a+b,0)/times.length : null;
  const jitter = times.length > 1 ? times.slice(1).reduce((s,v,i)=>s+Math.abs(v-times[i]),0)/(times.length-1) : null;
  setText("internet-status", avg == null ? "Unavailable" : "Connected to NetControl");
  setText("ping-value", avg == null ? "—" : `${avg.toFixed(0)} ms`);
  setText("packet-loss", `${(failed / 8 * 100).toFixed(1)}%`);
  setText("jitter-value", jitter == null ? "—" : `${jitter.toFixed(1)} ms`);
}
document.addEventListener("DOMContentLoaded", () => {
  runConnectivityTest();
  document.getElementById("run-connectivity")?.addEventListener("click", runConnectivityTest);
});
