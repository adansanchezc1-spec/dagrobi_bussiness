(() => {
  const apiBase = document.querySelector('meta[name="bi-api-base"]')?.content || '/api/v1';

  const regForm = document.querySelector('#company-register');
  const loginForm = document.querySelector('#company-login');
  const form = regForm || loginForm;
  if (form) {
    const errEl = document.querySelector('#auth-error');
    const stEl = document.querySelector('#auth-status');
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      errEl.hidden = true;
      stEl.textContent = 'Procesando...';
      const data = Object.fromEntries(new FormData(form).entries());
      try {
        const endpoint = regForm ? 'register' : 'login';
        const resp = await fetch(`${apiBase}/auth/${endpoint}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data),
        });
        const body = await resp.json().catch(() => ({}));
        if (!resp.ok) throw new Error(body.detail || `HTTP ${resp.status}`);
        if (regForm) {
          stEl.textContent = body.message || 'Revisa tu correo para verificar la cuenta.';
          return;
        }
        sessionStorage.setItem('bi_access_token', body.access_token);
        await fetch(`${apiBase}/bi/session`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${body.access_token}` },
        });
        window.location.assign('/');
      } catch (err) {
        stEl.textContent = '';
        errEl.textContent = err.message;
        errEl.hidden = false;
      }
    });
  }

  const launchBtn = document.querySelector('#launch-bi-session');
  if (launchBtn) {
    launchBtn.addEventListener('click', async () => {
      const token = sessionStorage.getItem('bi_access_token');
      if (!token) {
        window.location.assign('/login');
        return;
      }
      await fetch(`${apiBase}/bi/session`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
      });
      window.location.assign('/bi/dash/');
    });
  }
})();
