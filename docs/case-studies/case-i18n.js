(() => {
  const page = document.querySelector('meta[name="case-study"]')?.content;
  const dictionary = window.caseLocales;
  const menu = document.querySelector('.case-languages, .retail-languages');
  if (!page || !dictionary || !menu) return;

  const url = new URL(location.href);
  const sourceLanguage = document.documentElement.lang === 'pt-BR' ? 'pt' : 'en';
  const retail = page === 'retail';
  const key = 'portfolio-language-v1';
  const supported = value => ['en', 'pt', 'ja'].includes(value) ? value : value === 'pt-BR' ? 'pt' : null;
  const requested = supported(url.searchParams.get('lang'));
  let stored;
  try { stored = supported(localStorage.getItem(key)); } catch { /* Storage is optional. */ }
  // The two established retail URLs each identify a specific language.
  const language = requested || (retail ? sourceLanguage : stored) || sourceLanguage;
  const localPath = lang => lang === 'pt' ? 'varejo-brasil.html' : 'brazil-retail.html';
  if (retail && language !== 'ja' && language !== sourceLanguage) {
    url.pathname = url.pathname.replace(/[^/]+$/, localPath(language));
    location.replace(url.href);
    return;
  }
  if (retail && language === 'ja' && sourceLanguage === 'pt') {
    url.pathname = url.pathname.replace(/[^/]+$/, localPath('ja'));
    location.replace(url.href);
    return;
  }
  const remember = value => {
    try { localStorage.setItem(key, value); } catch { /* Direct links still work. */ }
  };
  if (requested) remember(language);
  const chrome = {
    en: ['Skip to content', 'Main navigation', 'Portfolio', 'Case studies', 'Blog', 'Resume', 'Data analysis and BI', 'Email me', 'Language'],
    pt: ['Pular para o conteúdo', 'Navegação principal', 'Portfólio', 'Estudos de caso', 'Blog', 'Currículo', 'Análise de dados e BI', 'Enviar e-mail', 'Idioma'],
    ja: ['本文へ移動', 'メインナビゲーション', 'ポートフォリオ', '事例', 'ブログ', '履歴書', 'データ分析・BI', 'メールで連絡', '表示言語'],
  }[language];
  document.documentElement.lang = language === 'pt' ? 'pt-BR' : language;
  document.querySelector('.skip').textContent = chrome[0];
  const nav = document.querySelector('.top nav');
  nav.setAttribute('aria-label', chrome[1]);
  nav.querySelectorAll('a').forEach((link, index) => { link.textContent = chrome[index + 2]; });
  document.querySelector('footer span').textContent = 'Maurício Taguchi · ' + chrome[6];
  document.querySelector('footer a').textContent = chrome[7];
  menu.setAttribute('aria-label', chrome[8]);

  // Preserve the original evidence URLs, download attributes and icons. Translated
  // paragraphs supply their link labels in the same order as the source paragraph.
  const entries = dictionary.translations[language];
  if (entries && language !== sourceLanguage) {
    const selector = 'main :is(h1,h2,p,li,a,caption,th,td,summary,title,desc,span,.eyebrow)';
    for (const element of document.querySelectorAll(selector)) {
      if (menu.contains(element) || !element.isConnected) continue;
      const original = element.textContent.replace(/\s+/g, ' ').trim();
      const copy = Object.hasOwn(entries, original) ? entries[original] : null;
      if (!copy) continue;
      const links = [...element.querySelectorAll('a')];
      const icons = [...element.querySelectorAll(':scope > i')];
      const template = document.createElement('template');
      template.innerHTML = copy;
      const labels = [...template.content.querySelectorAll('a')];
      if (links.length !== labels.length) continue;
      labels.forEach((label, index) => {
        const originalLink = links[index];
        originalLink.textContent = label.textContent;
        label.replaceWith(originalLink);
      });
      element.replaceChildren(...icons, template.content);
    }
    const [title, description] = dictionary.metadata[language];
    document.title = title + ' — Maurício Taguchi';
    for (const meta of document.querySelectorAll('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]')) meta.content = description;
    for (const meta of document.querySelectorAll('meta[property="og:title"],meta[name="twitter:title"]')) meta.content = document.title;
  }

  for (const link of menu.querySelectorAll('a[hreflang]')) {
    const target = supported(link.hreflang);
    const next = new URL(url);
    if (retail) next.pathname = next.pathname.replace(/[^/]+$/, localPath(target));
    if (retail && target !== 'ja') next.searchParams.delete('lang');
    else next.searchParams.set('lang', target);
    link.href = next.pathname + next.search + next.hash;
    if (target === language) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
    link.addEventListener('click', () => remember(target));
  }

  for (const link of document.querySelectorAll('a[href]')) {
    if (menu.contains(link) || link.hasAttribute('download') || link.getAttribute('href').startsWith('#')) continue;
    const target = new URL(link.href);
    if (target.origin !== location.origin) continue;
    if (language === 'pt' && (target.pathname === '/blog/' || target.pathname === '/blog/data-revisions.html')) {
      link.setAttribute('href', target.pathname === '/blog/' ? '/blog/index-pt.html' : '/blog/data-revisions-pt.html');
      continue;
    }
    if (link.hreflang) {
      if (supported(link.hreflang) === language) link.hidden = true;
      continue;
    }
    if (!/^\/(?:$|case-studies\/(?:$|index\.html$|brazil-income\.html$|dataflow\.html$|marketpulse\.html$|brazil-retail\.html$|varejo-brasil\.html$)|resume\/$|demos\/(?:income|marketpulse|dataflow|reconciliation)\/$)/.test(target.pathname)) continue;
    if (target.pathname === '/case-studies/brazil-retail.html' && language === 'pt') target.pathname = '/case-studies/varejo-brasil.html';
    if (retail && !requested && target.pathname === '/demos/dataflow/') continue;
    if (language === 'en' && !requested) continue;
    target.searchParams.set('lang', language);
    link.setAttribute('href', target.pathname + target.search + target.hash);
  }
})();
