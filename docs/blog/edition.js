// Keep existing article links useful when readers choose an edition.
(() => {
  const current = new URL(window.location.href);
  const requested = current.searchParams.get('lang');
  const language = requested === 'pt' ? 'pt-BR' : requested === 'en' ? 'en' : null;
  current.searchParams.delete('lang');

  if (language && language !== document.documentElement.lang) {
    const alternate = document.querySelector('link[rel="alternate"][hreflang="' + language + '"]');
    if (alternate) {
      const target = new URL(new URL(alternate.href).pathname.split('/').pop(), current);
      target.search = current.search;
      target.hash = current.hash;
      window.location.replace(target.href);
      return;
    }
  }

  function updateSwitch() {
    const link = document.querySelector('a.lang-link');
    if (!link) return;
    const destination = new URL(link.href);
    destination.search = current.search;
    destination.hash = window.location.hash;
    link.href = destination.href;
  }
  document.addEventListener('DOMContentLoaded', updateSwitch);
  window.addEventListener('hashchange', updateSwitch);
})();
