import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { japanese } from './japanese';
import { assetUrl } from './lib/assets';

export type Language = 'en' | 'pt' | 'ja';
type LanguageState = { language: Language; changeLanguage: (language: Language) => void };
const LanguageContext = createContext<LanguageState | null>(null);
const preferenceKey = 'portfolio-language-v1';
const pageInfo = {
  en: {
    lang: 'en',
    locale: 'en_US',
    title: 'Maurício Taguchi — Data Analyst',
    description:
      'I’m Maurício Taguchi, a data analyst in São Paulo. See how I match payments to invoices in Python and compare a Power BI report with a later IBGE extract for the same quarter.',
  },
  pt: {
    lang: 'pt-BR',
    locale: 'pt_BR',
    title: 'Maurício Taguchi — Analista de Dados',
    description:
      'Sou Maurício Taguchi, analista de dados em São Paulo. Veja como concilio pagamentos em Python e comparo dados do IBGE para o mesmo trimestre em dois arquivos baixados em datas diferentes.',
  },
  ja: {
    lang: 'ja',
    locale: 'ja_JP',
    title: 'Maurício Taguchi — データアナリスト',
    description:
      'サンパウロでデータ分析をしているMaurício Taguchiです。Pythonでの入金照合や、同じ四半期について異なる時期に取得したIBGEのデータを比較した例を紹介します。',
  },
};

function supported(value: string | null): value is Language {
  return value === 'en' || value === 'pt' || value === 'ja';
}

function initialLanguage(): Language {
  const requested = new URLSearchParams(window.location.search).get('lang');
  if (supported(requested)) return requested;
  try {
    const saved = localStorage.getItem(preferenceKey);
    if (supported(saved)) return saved;
  } catch {
    /* The browser can still provide its preferred language. */
  }
  const locale = navigator.language.split('-')[0].toLowerCase();
  return supported(locale) ? locale : 'en';
}

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguage] = useState<Language>(initialLanguage);
  useEffect(() => {
    const syncHistory = () => setLanguage(initialLanguage());
    window.addEventListener('popstate', syncHistory);
    return () => window.removeEventListener('popstate', syncHistory);
  }, []);
  function changeLanguage(next: Language) {
    setLanguage(next);
    const url = new URL(window.location.href);
    url.searchParams.set('lang', next);
    window.history.replaceState(null, '', url);
  }
  useEffect(() => {
    const page = pageInfo[language];
    document.documentElement.lang = page.lang;
    document.title = page.title;
    document.querySelector('meta[name="description"]')?.setAttribute('content', page.description);
    document.querySelector('meta[property="og:locale"]')?.setAttribute('content', page.locale);
    document.querySelector('meta[property="og:title"]')?.setAttribute('content', page.title);
    document.querySelector('meta[property="og:description"]')?.setAttribute('content', page.description);
    try {
      localStorage.setItem(preferenceKey, language);
    } catch {
      /* The URL still preserves the choice. */
    }
  }, [language]);
  return <LanguageContext.Provider value={{ language, changeLanguage }}>{children}</LanguageContext.Provider>;
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) throw new Error('LanguageProvider is required');
  return context;
}

export function useTranslation() {
  const { language } = useLanguage();
  return (english: keyof typeof japanese, portuguese: string) => {
    if (language === 'ja') return japanese[english];
    return language === 'pt' ? portuguese : english;
  };
}

export function useLocalizedUrl() {
  const { language } = useLanguage();
  return (path: string) => {
    const url = new URL(assetUrl(path), document.baseURI);
    url.searchParams.set('lang', language);
    return url.pathname + url.search + url.hash;
  };
}

export function LanguageSwitch() {
  const { language, changeLanguage } = useLanguage();
  const t = useTranslation();
  return (
    <div className="language-switch" role="group" aria-label={t('Website language', 'Idioma do site')}>
      <button
        type="button"
        lang="en"
        aria-label="English"
        aria-pressed={language === 'en'}
        onClick={() => changeLanguage('en')}
      >
        EN
      </button>
      <button
        type="button"
        lang="pt-BR"
        aria-label="Português do Brasil"
        aria-pressed={language === 'pt'}
        onClick={() => changeLanguage('pt')}
      >
        PT-BR
      </button>
      <button
        type="button"
        lang="ja"
        aria-label="日本語"
        aria-pressed={language === 'ja'}
        onClick={() => changeLanguage('ja')}
      >
        日本語
      </button>
    </div>
  );
}
