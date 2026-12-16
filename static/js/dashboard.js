(function () {
  // Apply filters as soon as a dropdown changes; search is submitted with Enter or the Filter button.
  const filters = document.getElementById("filters");
  if (filters) filters.querySelectorAll("select").forEach(s => s.addEventListener("change", () => filters.submit()));

  // Ask before rejecting, because Rejected is final.
  const btn = document.getElementById("status-btn");
  if (btn) btn.closest("form").addEventListener("submit", e => {
    const sel = document.getElementById("st");
    if (sel.value === "rejected" && !confirm("Rejected is final and cannot be changed later. Continue?")) e.preventDefault();
  });
})();
