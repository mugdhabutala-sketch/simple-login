// static/login.js
(() => {
  const card = document.getElementById('card');
  const showRegister = document.getElementById('showRegister');
  const showLogin = document.getElementById('showLogin');

  if (showRegister) showRegister.addEventListener('click', () => card.classList.add('is-flipped'));
  if (showLogin) showLogin.addEventListener('click', () => card.classList.remove('is-flipped'));

  // Client side check: confirm passwords match before submitting register
  const registerForm = document.getElementById('registerForm');
  const regPassword = document.getElementById('reg-password');
  const regPassword2 = document.getElementById('reg-password2');
  const registerBtn = document.getElementById('registerBtn');

  if (registerForm) {
    registerForm.addEventListener('submit', (e) => {
      // simple check: passwords must match
      if (regPassword.value !== regPassword2.value) {
        e.preventDefault();
        // mark inputs and show a short shaking flash
        regPassword.classList.add('error');
        regPassword2.classList.add('error');
        showTempFlash('Passwords do not match');
        // remove error after a bit
        setTimeout(() => {
          regPassword.classList.remove('error');
          regPassword2.classList.remove('error');
        }, 1800);
      }
    });
  }

  // small helper to show a floating message
  function showTempFlash(text) {
    const wrap = document.querySelector('.flash-wrap') || createFlashWrap();
    const el = document.createElement('div');
    el.className = 'flash';
    el.textContent = text;
    wrap.appendChild(el);
    setTimeout(() => el.remove(), 2200);
  }

  function createFlashWrap() {
    const w = document.createElement('div');
    w.className = 'flash-wrap';
    document.body.appendChild(w);
    return w;
  }

  // If user clicks outside card, remove flip (friendly)
  document.addEventListener('click', (e) => {
    if (!card) return;
    if (!card.contains(e.target)) card.classList.remove('is-flipped');
  });

})();
