document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("save-settings")?.addEventListener("click", () => {
    const interval = document.getElementById("refresh-interval")?.value;
    showToast(`Refresh preference set to ${interval} seconds for this page.`);
  });
});
