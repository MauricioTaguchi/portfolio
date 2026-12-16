(() => {
  'use strict';
  const copy = {
    en: {
      title: 'DataFlow demo', sales: 'Sales replay', retail: 'IBGE retail', study: 'Case study',
      portfolio: 'Portfolio', licenses: 'Licenses', language: 'Language', nav: 'Demo navigation',
      advanced: 'Open the full sample workspace (English)', guided: 'Return to the guided sales replay',
      guideTitle: 'Guided sales replay', workspace: 'DataFlow sample workspace in English',
      retailTitle: 'Brazilian retail comparison',
      contact: 'Get help with duplicate sales by email',
      contactSubject: 'DataFlow – checking my sales report for duplicate orders',
      scope: 'The demo runs in your browser. Reload to reset your changes. File uploads and API connections are disabled.'
    },
    pt: {
      title: 'Demonstração do DataFlow', sales: 'Análise de vendas', retail: 'Varejo do IBGE', study: 'Estudo de caso',
      portfolio: 'Portfólio', licenses: 'Licenças', language: 'Idioma', nav: 'Navegação da demonstração',
      advanced: 'Abrir o ambiente completo de demonstração (em inglês)', guided: 'Voltar à análise guiada de vendas',
      guideTitle: 'Análise guiada de vendas', workspace: 'Ambiente completo do DataFlow em inglês',
      retailTitle: 'Comparação das atividades do varejo brasileiro',
      contact: 'Conversar por e-mail sobre duplicatas no meu relatório',
      contactSubject: 'DataFlow – verificação de pedidos duplicados no meu relatório de vendas',
      scope: 'A demonstração roda no navegador. Recarregue a página para restaurar os dados. O envio de arquivos e as conexões de API estão desativados.'
    },
    ja: {
      title: 'DataFlow デモ', sales: '売上データの分析', retail: 'ブラジルの小売統計', study: 'ケーススタディ',
      portfolio: 'ポートフォリオ', licenses: 'ライセンス', language: '言語', nav: 'デモのナビゲーション',
      advanced: 'デモの全機能を試す（英語）', guided: '売上分析のガイドに戻る',
      guideTitle: '売上データの分析ガイド', workspace: 'DataFlow の全機能デモ（英語）',
      retailTitle: 'ブラジルの小売業種別比較',
      contact: '売上レポートの重複について英語のメールで相談する',
      contactSubject: 'DataFlow – 売上レポートの注文重複チェックについて',
      scope: 'デモはブラウザー内で動作します。再読み込みすると初期状態に戻ります。ファイルのアップロードと API 接続は無効です。'
    }
  };
  const query = new URLSearchParams(location.search);
  const key = 'portfolio-language-v1';
  function normalize(value) {
    if (value === 'pt-BR') return 'pt';
    return Object.hasOwn(copy, value) ? value : null;
  }
  let saved;
  try { saved = normalize(localStorage.getItem(key)); } catch { /* Storage is optional. */ }
  const lang = normalize(query.get('lang')) || saved || 'en';
  if (normalize(query.get('lang'))) {
    try { localStorage.setItem(key, lang); } catch { /* The links carry the language. */ }
  }
  const t = copy[lang];
  const requestedCase = query.get('case');
  const retail = requestedCase === 'brazil-retail';
  const sales = requestedCase === 'sales-replay';
  const full = query.get('view') === 'workspace';
  // The original English entry point opens the six-row workspace and its tour.
  const originalEntry = lang === 'en' && !requestedCase && !query.has('lang');
  const guided = !full && !originalEntry && (!retail || lang === 'ja');
  const el = id => document.getElementById(id);
  function link(id, label, url) {
    const a = el(id);
    a.textContent = label;
    a.href = url;
  }
  function route(caseName, language, advanced = false) {
    const next = new URLSearchParams();
    if (caseName) next.set('case', caseName);
    next.set('lang', language);
    if (advanced) next.set('view', 'workspace');
    return '?' + next.toString();
  }

  document.documentElement.lang = lang === 'pt' ? 'pt-BR' : lang;
  document.title = t.title + ' · Maurício Taguchi';
  document.querySelector('meta[name="description"]').content = t.scope;
  el('demo-nav').setAttribute('aria-label', t.nav);
  el('language-nav').setAttribute('aria-label', t.language);
  for (const a of el('language-nav').querySelectorAll('a')) {
    const next = normalize(a.hreflang);
    a.href = route(retail || sales ? requestedCase : null, next, full);
    if (lang === next) a.setAttribute('aria-current', 'true');
  }
  el('scope').textContent = t.scope;
  if (!retail) {
    const contact = el('sales-contact-link');
    contact.href += '?subject=' + encodeURIComponent(t.contactSubject);
    contact.textContent = t.contact;
    el('sales-contact').hidden = false;
  }
  link('match-link', {en:'Reconciliation', pt:'Conciliação', ja:'入金照合'}[lang], '../reconciliation/?lang=' + lang);
  link('sales-link', t.sales, route('sales-replay',lang));
  link('retail-link', t.retail, route('brazil-retail',lang));
  let study = '../../case-studies/dataflow.html?lang=' + lang;
  if (retail) study = '../../case-studies/' + (lang === 'pt' ? 'varejo-brasil.html' : 'brazil-retail.html' + (lang === 'ja' ? '?lang=ja' : ''));
  link('case-study-link', t.study, study);
  link('portfolio-link', t.portfolio, '../../?lang=' + lang);
  link('licenses-link', t.licenses, 'THIRD-PARTY-NOTICES.txt');
  if (full || originalEntry) link('advanced-link', t.guided, route('sales-replay',lang));
  else link('advanced-link', t.advanced, route(retail ? 'brazil-retail' : 'sales-replay',lang,true));
  el('advanced-link').hidden = retail && !full && lang === 'en';

  const frame = el('sample-workspace');
  frame.title = guided ? (retail ? t.retailTitle : t.guideTitle) : (retail && !full ? t.retailTitle : t.workspace);
  if (guided) {
    frame.classList.add('guided-frame');
    // The frame is an opaque origin. Its only input to the launcher is its bounded height.
    window.addEventListener('message', event => {
      if (event.source !== frame.contentWindow || event.origin !== 'null' ||
          event.data?.type !== 'dataflow:height') return;
      const height = event.data.height;
      if (Number.isSafeInteger(height) && height > 0 && height <= 10000) {
        frame.style.height = height + 'px';
      }
    });
    // Opaque receivers require "*". Send only the theme and the fixed, public retail CSV.
    const sendTheme = () => frame.contentWindow.postMessage({
      type:'dataflow:theme', theme:document.documentElement.dataset.theme || 'light'
    }, '*');
    new MutationObserver(sendTheme).observe(document.documentElement, {
      attributes:true, attributeFilter:['data-theme']
    });
    frame.addEventListener('load', async () => {
      sendTheme();
      if (!retail) return;
      let csv = null;
      try {
        const response = await fetch('../../case-studies/data/ibge-retail-2025.csv', {
          mode:'same-origin', credentials:'omit', redirect:'error'
        });
        if (response.ok) csv = await response.text();
      } catch { /* The guide displays a localized error. */ }
      frame.contentWindow.postMessage({type:'dataflow:retail', csv}, '*');
    });
    frame.src = 'guide.html' + route(retail ? 'brazil-retail' : 'sales-replay',lang);
  } else {
    const appQuery = new URLSearchParams();
    if (retail || sales) appQuery.set('case', requestedCase);
    if (!full && retail && lang === 'pt') appQuery.set('lang', 'pt-BR');
    frame.src = appQuery.size ? 'app/?' + appQuery.toString() : 'app/';
  }
})();
