// lamp.js - toggles .lamp-lit class when password field is focused/clicked
document.addEventListener('DOMContentLoaded', function () {
  const pw = document.getElementById('login-password');
  const lampSvg = document.getElementById('lampSvg');

  if (!pw || !lampSvg) return;

  function setLit(on) {
    if (on) lampSvg.classList.add('lamp-lit');
    else lampSvg.classList.remove('lamp-lit');
  }

  // focus / blur toggles (keyboard+mouse accessibility)
  pw.addEventListener('focus', () => setLit(true));
  pw.addEventListener('blur', () => setLit(false));

  // also toggle on click (for some browsers)
  pw.addEventListener('click', () => setLit(true));

  // If user clicks anywhere else on document, blur pw and unlight lamp
  document.addEventListener('click', function (e) {
    // if click is inside password field or on lamp itself, do nothing
    if (pw.contains(e.target) || lampSvg.contains(e.target)) return;
    pw.blur();
    setLit(false);
  });

  // Optional: if you want lamp to light while user types:
  pw.addEventListener('input', function () {
    // keep lit while there is something typed, otherwise rely on focus
    if (pw.value && pw.value.length > 0) setLit(true);
  });
});
