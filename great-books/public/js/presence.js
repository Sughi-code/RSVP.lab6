(() => {
  const counters = document.querySelectorAll('[data-presence]');
  if (!counters.length) return;

  let pending = false;
  const display = (value) => {
    for (const counter of counters) counter.textContent = value;
  };

  async function refresh() {
    if (pending || document.hidden) return;
    if (!navigator.cookieEnabled) {
      display('Unavailable');
      return;
    }

    pending = true;
    const abort = new AbortController();
    const timeout = setTimeout(() => abort.abort(), 6000);
    try {
      const response = await fetch('/api/visitors.php', {
        method: 'POST', credentials: 'same-origin', cache: 'no-store', signal: abort.signal,
      });
      if (!response.ok) throw new Error('Presence request failed');
      const { count } = await response.json();
      if (!Number.isSafeInteger(count) || count < 0) throw new Error('Invalid presence response');
      display(count);
    } catch {
      display('Unavailable');
    } finally {
      clearTimeout(timeout);
      pending = false;
    }
  }

  refresh();
  setInterval(refresh, 15000);
  document.addEventListener('visibilitychange', refresh);
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) refresh();
  });
})();
