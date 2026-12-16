// Prepare the links as soon as the HTML is parsed, before the translation modules run.
document.addEventListener('readystatechange', () => {
  const supported = ['en', 'pt', 'ja'];
  let lang = new URLSearchParams(location.search).get('lang');
  if (!supported.includes(lang)) {
    try { lang = localStorage.getItem('portfolio-language-v1'); }
    catch { return; }
  }
  if (!supported.includes(lang)) return;
  for (const link of document.querySelectorAll('a[data-link]')) {
    const url = new URL(link.href);
    url.searchParams.set('lang', lang);
    link.href = url.href;
  }
}, {once: true});
