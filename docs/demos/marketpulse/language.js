const supported = ['en', 'pt', 'ja'];
const key = 'portfolio-language-v1';

export function setUpLanguage(translations, update) {
  const copy = [...document.querySelectorAll('[data-copy]')];
  const english = Object.fromEntries(copy.map(element => [element.dataset.copy, element.textContent]));
  const description = document.querySelector('meta[name="description"]');
  const defaultTitle = document.title;
  const defaultDescription = description.content;
  const paths = [...document.querySelectorAll('[data-link]')].map(element => [element, new URL(element.href)]);
  const buttons = [...document.querySelectorAll('[data-lang]')];
  const requested = new URLSearchParams(location.search).get('lang');
  let saved;
  try { saved = localStorage.getItem(key); } catch { /* Still works without storage. */ }

  function apply(language) {
    const t = { ...english, ...translations[language] };
    document.documentElement.lang = language === 'pt' ? 'pt-BR' : language;
    document.title = t.title || defaultTitle;
    description.content = t.description || defaultDescription;
    for (const element of copy) element.textContent = t[element.dataset.copy];
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.lang === language));
    document.querySelector('.mp-languages').setAttribute('aria-label', {en:'Language',pt:'Idioma',ja:'表示言語'}[language]);
    document.querySelector('.top nav').setAttribute('aria-label', {en:'Navigation',pt:'Navegação',ja:'ナビゲーション'}[language]);
    for (const [element, path] of paths) {
      path.searchParams.set('lang', language);
      element.href = path.href;
    }
    update(t, document.documentElement.lang);
  }
  for (const button of buttons) button.addEventListener('click', () => {
    const language = button.dataset.lang;
    const url = new URL(location.href);
    url.searchParams.set('lang', language);
    history.replaceState(history.state, '', url);
    try { localStorage.setItem(key, language); } catch { /* Links retain the language. */ }
    apply(language);
  });
  apply(supported.includes(requested) ? requested : supported.includes(saved) ? saved : 'en');
}

export const sharedCopy = {
  pt: {skip:'Ir para o conteúdo', home:'Voltar aos projetos', study:'Estudo de caso', launch:'Abrir a simulação', repository:'Ver código no GitHub'},
  ja: {skip:'本文へ移動', home:'プロジェクト一覧に戻る', study:'ケーススタディ', launch:'リプレイを開く', repository:'GitHubでコードを見る'},
};
