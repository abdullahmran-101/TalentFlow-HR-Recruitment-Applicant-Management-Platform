// Live preview for the email composer. The server still validates everything on save/send.
(function () {
  const subject = document.getElementById("subject"), body = document.getElementById("body");
  const pvS = document.getElementById("pv-subject"), pvB = document.getElementById("pv-body");
  if (!subject || !body) return;
  const sync = () => { pvS.textContent = subject.value; pvB.textContent = body.value; };
  subject.addEventListener("input", sync); body.addEventListener("input", sync);

  const form = document.getElementById("compose-form");
  form.addEventListener("submit", (e) => {
    const action = e.submitter && e.submitter.name === "action" ? e.submitter.value : "";
    if (action === "send") {
      if (/\[[^\]]+\]/.test(body.value) && !confirm("The message still contains [placeholder] text. Send anyway?")) e.preventDefault();
    }
  });
})();
