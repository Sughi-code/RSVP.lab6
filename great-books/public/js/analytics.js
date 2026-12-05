(() => {
  const config = window.GREAT_BOOKS_ANALYTICS ?? {};
  const googleId = String(config.googleMeasurementId ?? '').trim().toUpperCase();
  const yandexId = String(config.yandexCounterId ?? '').trim();

  function inject(src) {
    return new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.async = true;
      script.src = src;
      script.addEventListener('load', resolve, { once: true });
      script.addEventListener('error', () => {
        script.remove();
        reject(new Error('Analytics tag could not load'));
      }, { once: true });
      document.head.append(script);
    });
  }

  const providers = [
    {
      key: 'google',
      id: /^G-[A-Z0-9]{6,20}$/.test(googleId) ? googleId : null,
      async start(id) {
        window.dataLayer = window.dataLayer || [];
        window.gtag = function () { window.dataLayer.push(arguments); };
        await inject(`https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(id)}`);
        window.gtag('js', new Date());
        window.gtag('config', id, { allow_google_signals: false, allow_ad_personalization_signals: false });
      },
    },
    {
      key: 'yandex',
      id: /^[1-9]\d{3,11}$/.test(yandexId) ? Number(yandexId) : null,
      async start(id) {
        window.ym = window.ym || function () { (window.ym.a ||= []).push(arguments); };
        window.ym.l = Date.now();
        await inject('https://mc.yandex.ru/metrika/tag.js');
        window.ym(id, 'init', { clickmap: false, webvisor: false, trackLinks: false });
      },
    },
  ];

  for (const { key, id, start } of providers) {
    if (id === null) continue;

    const form = document.querySelector(`[data-provider="${key}"]`);
    const control = form?.querySelector('input');
    const status = form?.querySelector('[data-provider-status]');
    const preference = `gb_analytics_${key}_${id}`;
    let allowed = false;
    try {
      allowed = localStorage.getItem(preference) === 'yes';
    } catch {
      // When storage is unavailable, the initial choice for this page is off.
    }

    let requested = false;
    async function enable() {
      requested = true;
      if (status) status.textContent = 'Loading tag…';
      try {
        await start(id);
        if (status) status.textContent = 'Tag loaded';
      } catch {
        requested = false;
        if (status) status.textContent = 'Tag could not load';
      }
    }

    if (form && control && status) {
      form.addEventListener('submit', (event) => event.preventDefault());
      control.disabled = false;
      control.checked = allowed;
      status.textContent = 'Off';
      control.addEventListener('change', () => {
        allowed = control.checked;
        try {
          if (allowed) localStorage.setItem(preference, 'yes');
          else localStorage.removeItem(preference);
        } catch {
          // The checkbox still controls the current page if storage is blocked.
        }
        if (allowed) {
          enable();
        } else if (requested) {
          window.location.reload();
        } else {
          status.textContent = 'Off';
        }
      });
    }
    if (allowed) enable();
  }
})();
