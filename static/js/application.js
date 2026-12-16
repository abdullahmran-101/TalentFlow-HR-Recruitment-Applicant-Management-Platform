// Progressive enhancement for the application form. The server validates everything again.
(function () {
  const form = document.getElementById("apply-form");
  if (!form) return;
  const MAX = 2 * 1024 * 1024;

  const counter = document.querySelector(".counter");
  if (counter) {
    const area = document.getElementById(counter.dataset.for);
    const min = +counter.dataset.min, max = +counter.dataset.max;
    const update = () => {
      const n = area.value.trim().length;
      counter.textContent = n < min ? `${n} / ${max} characters (at least ${min} needed)` : `${n} / ${max} characters`;
    };
    area.addEventListener("input", update); update();
  }

  const file = document.getElementById("id_resume");
  if (file) file.addEventListener("change", () => {
    const f = file.files[0];
    const hint = document.getElementById("hint_resume");
    if (f && f.size > MAX) { file.value = ""; hint.textContent = "That file is larger than 2 MB. Choose a smaller file."; hint.classList.add("err"); }
    else { hint.classList.remove("err"); hint.textContent = "PDF, DOC or DOCX, up to 2 MB."; }
  });

  form.addEventListener("submit", () => {
    const btn = document.getElementById("submit-btn");
    btn.disabled = true; btn.textContent = "Submitting...";   // prevents accidental double submission
  });
})();
