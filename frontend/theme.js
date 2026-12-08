(() => {
  const key = 'etf-monitor.theme';
  const root = document.documentElement;
  const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
  let preference;

  function readPreference() {
    try {
      const saved = localStorage.getItem(key);
      preference = saved === 'light' || saved === 'dark' ? saved : undefined;
    } catch {
      // Keep the current preference when storage is unavailable.
    }
  }

  const activeTheme = () => preference ?? (systemTheme.matches ? 'dark' : 'light');
  readPreference();
  root.dataset.theme = activeTheme();

  document.addEventListener('DOMContentLoaded', () => {
    const button = document.getElementById('themeToggle');

    function applyTheme(theme) {
      const changed = root.dataset.theme !== theme;
      root.dataset.theme = theme;
      button.setAttribute('aria-pressed', String(theme === 'dark'));
      button.title = theme === 'dark' ? '切換為明亮模式' : '切換為暗黑模式';
      if (changed) document.dispatchEvent(new Event('themechange'));
    }

    applyTheme(root.dataset.theme);
    button.hidden = false;
    button.addEventListener('click', () => {
      preference = root.dataset.theme === 'dark' ? 'light' : 'dark';
      applyTheme(preference);
      try {
        localStorage.setItem(key, preference);
      } catch {
        // Keep the active theme even if the browser prevents saving it.
      }
    });

    systemTheme.addEventListener('change', () => applyTheme(activeTheme()));
    window.addEventListener('pageshow', event => {
      if (event.persisted) {
        readPreference();
        applyTheme(activeTheme());
      }
    });
  });
})();
