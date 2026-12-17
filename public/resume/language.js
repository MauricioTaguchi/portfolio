(() => {
  const requested = new URLSearchParams(location.search).get('lang');
  const language = requested === 'pt' || requested === 'ja' ? requested : 'en';
  const template = document.querySelector('#resume-' + language);
  const chrome = {
    en: { tag: 'en', skip: 'Skip to content', navigation: 'Main navigation', home: 'Portfolio', cases: 'Case studies', blog: 'Blog', resume: 'Resume', role: 'Data analysis and BI', email: 'Email me' },
    pt: { tag: 'pt-BR', skip: 'Pular para o conteúdo', navigation: 'Navegação principal', home: 'Portfólio', cases: 'Estudos de caso', blog: 'Blog', resume: 'Currículo', role: 'Análise de dados e BI', email: 'Enviar e-mail' },
    ja: { tag: 'ja', skip: '本文へ移動', navigation: 'メインナビゲーション', home: 'ポートフォリオ', cases: '事例', blog: 'ブログ（英語）', resume: '履歴書', role: 'データ分析・BI', email: 'メールで連絡する' },
  };
  const labels = chrome[language];
  if (template) {
    document.querySelector('main').replaceChildren(template.content.cloneNode(true));
    document.title = template.dataset.title + ' — Maurício Taguchi';
    document.querySelector('meta[name="description"]').content = template.dataset.description;
  }
  document.documentElement.lang = labels.tag;
  document.querySelector('.skip').textContent = labels.skip;
  const nav = document.querySelector('header nav');
  nav.setAttribute('aria-label', labels.navigation);
  for (const [path, label] of [['/', labels.home], ['/case-studies/', labels.cases], ['/resume/', labels.resume], ['/blog/', labels.blog]]) {
    const anchor = nav.querySelector('a[href="' + path + '"]');
    anchor.textContent = label;
    if (path === '/blog/') {
      anchor.hreflang = language === 'pt' ? 'pt-BR' : 'en';
      if (language === 'pt') anchor.setAttribute('href', '/blog/index-pt.html');
    } else {
      anchor.setAttribute('href', path + '?lang=' + language);
    }
  }
  document.querySelector('header .brand').setAttribute('href', '/?lang=' + language);
  document.querySelector('footer span').textContent = 'Maurício Taguchi · ' + labels.role;
  document.querySelector('footer a').textContent = labels.email;
  document.addEventListener('DOMContentLoaded', () => {
    const theme = document.querySelector('.theme-control');
    if (theme) document.querySelector('header.top').append(theme);
  }, { once: true });
  if (requested === language) {
    try { localStorage.setItem('portfolio-language-v1', language); } catch { /* Query links preserve the preference. */ }
  }
})();
