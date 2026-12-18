import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { ArrowDown, ArrowUpRight, ChevronDown, Menu, X } from 'lucide-react';
import { email, github, fipeBulletin, linkedin, salesReplay } from './links';
import Projects from './projects';
import ContactForm from './contact-form';
import EmailAddress from './email-address';
import PrivacyNotice from './privacy-notice';
import HeroPortrait from './portrait';
import { assetUrl } from './lib/assets';
import { LanguageProvider, LanguageSwitch, useLanguage, useLocalizedUrl, useTranslation } from './language';

function useBlogEdition() {
  const { language } = useLanguage();
  const pt = language === 'pt';
  return { url: assetUrl(pt ? 'blog/index-pt.html' : 'blog/'), lang: pt ? 'pt-BR' : 'en' };
}

function Navbar() {
  const blog = useBlogEdition();
  const menu = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const desktop = window.matchMedia('(min-width: 1001px)');
    const closeOnDesktop = () => {
      if (desktop.matches) menu.current?.close();
    };
    desktop.addEventListener('change', closeOnDesktop);
    return () => desktop.removeEventListener('change', closeOnDesktop);
  }, []);
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  const navigation = [
    [t('Projects', 'Projetos'), '#projetos'],
    [t('About', 'Sobre'), '#sobre'],
    [t('Services', 'Serviços'), '#servicos'],
    [t('Case studies', 'Estudos de caso'), localUrl('case-studies/')],
    [t('Blog', 'Blog'), blog.url],
    [t('Resume', 'Currículo'), localUrl('resume/')],
  ];
  const mobileNavigation = [...navigation, [t('Contact', 'Contato'), '#contato']];
  return (
    <>
      <header className="site-header">
        <a
          href="#inicio"
          className="wordmark"
          aria-label={t('Maurício Taguchi, home', 'Maurício Taguchi, início')}
        >
          TM<span>.</span>
        </a>
        <nav aria-label={t('Main navigation', 'Navegação principal')}>
          {navigation.map(([name, href]) => (
            <a key={href} href={href}>
              {name}
            </a>
          ))}
        </nav>
        <div className="header-actions">
          <LanguageSwitch />
          <a className="header-cta" href="#contato">
            {t('Let’s talk', 'Vamos conversar')} <ArrowUpRight size={16} />
          </a>
        </div>
        <button
          type="button"
          className="menu-button"
          aria-haspopup="dialog"
          aria-controls="mobile-navigation"
          aria-label={t('Open menu', 'Abrir menu')}
          onClick={() => menu.current?.showModal()}
        >
          <Menu size={23} />
        </button>
      </header>
      <dialog
        id="mobile-navigation"
        className="mobile-menu"
        ref={menu}
        aria-label={t('Navigation menu', 'Menu de navegação')}
      >
        <div className="mobile-menu-top">
          <span className="wordmark">
            TM<span>.</span>
          </span>
          <LanguageSwitch />
          <button
            type="button"
            aria-label={t('Close menu', 'Fechar menu')}
            onClick={() => menu.current?.close()}
          >
            <X size={27} />
          </button>
        </div>
        <nav aria-label={t('Mobile menu', 'Menu móvel')}>
          {mobileNavigation.map(([name, href], i) => (
            <a key={href} href={href} onClick={() => menu.current?.close()}>
              <span aria-hidden="true">0{i + 1}</span>
              {name}
              <ArrowUpRight />
            </a>
          ))}
        </nav>
        <p>
          {t('São Paulo, Brazil', 'São Paulo, Brasil')}
          <br />
          {t('Remote freelance work', 'Projetos freelance 100% remotos')}
        </p>
      </dialog>
    </>
  );
}

function Hero() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  return (
    <section className="hero-track" aria-label={t('Introduction', 'Apresentação')}>
      <div className="hero">
        <div className="hero-heading">
          <span className="eyebrow">{t('Data analyst · São Paulo', 'Analista de dados · São Paulo')}</span>
          <h1>
            Maurício <br />
            Taguchi
            <span aria-hidden="true" />
          </h1>
          <div className="freelance-intro">
            <p>
              {t(
                'I match payments to invoices and automate monthly reports with Python and Power BI.',
                'Faço a conciliação de pagamentos e automatizo relatórios mensais com Python e Power BI.',
              )}
            </p>
            <strong>{t('Fully remote freelance work', 'Projetos 100% remotos')}</strong>
          </div>
          <div className="hero-project-links">
            <a href={email} className="button-primary">
              {t('Request a quote by email', 'Pedir orçamento por e-mail')} <ArrowUpRight size={19} />
            </a>
            <EmailAddress />
            <a href={localUrl('demos/reconciliation/')} className="text-link">
              {t('See a reconciliation example', 'Ver um exemplo de conciliação')} <ArrowUpRight size={17} />
            </a>
          </div>
        </div>
        <HeroPortrait />
        <div className="hero-bio">
          <p>
            {t(
              'At FIPE, I worked with collective bargaining data for the Salariômetro bulletin.',
              'Na FIPE, conferi dados de negociações coletivas para o Boletim Salariômetro.',
            )}
          </p>
          <a href={fipeBulletin} hrefLang="pt-BR" type="application/pdf">
            {t('Read the FIPE bulletin', 'Ver boletim da FIPE')}
            <span className="sr-only"> (PDF, p. 20)</span>
          </a>
        </div>
        <div className="hero-bottom">
          <a href="#projetos" className="scroll-hint">
            {t('View projects', 'Ver projetos')} <ArrowDown size={15} />
          </a>
        </div>
      </div>
    </section>
  );
}

function ResumeLinks() {
  const t = useTranslation();
  const { language } = useLanguage();
  const en = {
    path: 'resume/mauricio-taguchi-resume.pdf',
    lang: 'en',
    label: t('Resume in English', 'Currículo em inglês'),
  };
  const pt = {
    path: 'resume/mauricio-taguchi-curriculo-pt.pdf',
    lang: 'pt-BR',
    label: t('Resume in Portuguese', 'Currículo em português'),
  };
  const downloads = language === 'pt' ? [pt, en] : [en, pt];
  return (
    <>
      <div className="hiring-links">
        {downloads.map(({ path, lang, label }) => (
          <a key={lang} href={assetUrl(path)} hrefLang={lang} type="application/pdf" download>
            {label}
          </a>
        ))}
      </div>
      <p className="availability">
        {t(
          'Open to staff roles in analytics and BI',
          'Também tenho interesse em vagas efetivas de análise de dados e BI',
        )}
        <br />
        {t('São Paulo · Remote or hybrid', 'São Paulo · Remoto ou híbrido')}
      </p>
    </>
  );
}

function About() {
  const t = useTranslation();
  return (
    <section tabIndex={-1} id="sobre" className="section about">
      <div className="section-label">{t('02 / ABOUT ME', '02 / SOBRE MIM')}</div>
      <div className="about-grid">
        <div>
          <h2>
            {t('From FIPE', 'Da FIPE aos')}
            <br />
            <span className="muted">{t('to freelancing', 'projetos atuais')}</span>
          </h2>
          <ResumeLinks />
        </div>
        <div className="about-copy">
          <p className="lead">
            {t(
              'At FIPE, I often had to work out why a spreadsheet and a database query gave different results.',
              'Na FIPE, parte do meu trabalho era descobrir por que uma planilha e uma consulta ao banco de dados davam resultados diferentes.',
            )}
          </p>
          <p>
            {t(
              'I checked the original records and wrote down the queries and steps so other researchers could repeat the analysis. I also used Python and R to automate parts of the data collection and processing.',
              'Eu voltava aos registros de origem e anotava as consultas e os critérios que tinha usado. Com isso, os pesquisadores conseguiam refazer a análise. Também automatizei parte da coleta e do tratamento dos dados com Python e R.',
            )}
          </p>
          <p>
            {t(
              'Since August 2026, I’ve taken on freelance work. To quote a project by email, I ask for an example with personal details removed and a description of the report you need.',
              'Desde agosto de 2026, trabalho como freelancer. Para passar um orçamento por e-mail, peço um exemplo sem dados pessoais e uma descrição do resultado esperado.',
            )}
          </p>
          <div className="career-links">
            <a href="#expertise" className="text-link">
              {t('Expertise', 'Competências')} <ArrowDown size={16} />
            </a>
            <a href={linkedin} className="text-link" target="_blank" rel="noreferrer">
              LinkedIn <ArrowUpRight size={17} />
            </a>
            <a href={github} className="text-link" target="_blank" rel="noreferrer">
              {t('My GitHub', 'Meu GitHub')} <ArrowUpRight size={17} />
            </a>
          </div>
        </div>
      </div>
      <div className="credentials">
        <div>
          <span className="small-label">{t('EXPERIENCE', 'EXPERIÊNCIA')}</span>
          <strong>FIPE</strong>
          <p>
            {t('Data Analysis Internship', 'Estágio em Análise de Dados')}
            <br />
            {t('Jun. 2024 — Dec. 2025', 'Jun. 2024 — Dez. 2025')}
          </p>
        </div>
        <div>
          <span className="small-label">{t('EDUCATION', 'FORMAÇÃO')}</span>
          <strong>{t('Computer Science', 'Ciência da Computação')}</strong>
          <p>{t('Bachelor’s degree · UNIP · 2026', 'Bacharelado · UNIP · 2026')}</p>
        </div>
        <div>
          <span className="small-label">{t('FOCUS', 'FOCO')}</span>
          <strong>{t('Data quality', 'Qualidade de dados')}</strong>
          <p>{t('Reconciliation and reporting', 'Conciliação e relatórios')}</p>
        </div>
      </div>
    </section>
  );
}

function Expertise() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  const blog = useBlogEdition();
  const [expanded, setExpanded] = useState<number | null>(0);
  const skills = [
    {
      name: t('State averages', 'Cálculo de indicadores'),
      href: localUrl('demos/income/?region=Southeast'),
      link: t('Compare the four states', 'Comparar os quatro estados'),
      tools: 'Power BI · DAX',
      text: t(
        'For the IBGE dashboard, I calculated the average of the four state figures for the Southeast. Each state counts once, so the result gives São Paulo and Espírito Santo equal weight.',
        'No meu painel, São Paulo e Espírito Santo têm o mesmo peso na média do Sudeste. Queria comparar os quatro estados entre si. Para estimar quanto ganha um trabalhador da região, é preciso usar os pesos da pesquisa do IBGE.',
      ),
    },
    {
      name: t('Duplicate orders', 'Pedidos duplicados'),
      href: localUrl(salesReplay),
      link: t('Check the five rows', 'Conferir as cinco linhas'),
      tools: 'DataFlow · CSV',
      text: t(
        'Two monitors cost R$699 each. The same customer bought them on the same day, but the order numbers differed. I kept both orders in the DataFlow sample and removed the duplicate chair order.',
        'Na simulação do DataFlow, a mesma cliente comprou dois monitores de R$ 699 no mesmo dia. Mantive as duas vendas porque os pedidos tinham números diferentes. A duplicata era a cadeira do pedido 100002.',
      ),
    },
    {
      name: t('CSV validation', 'Validação de CSV'),
      href: assetUrl(
        blog.lang === 'pt-BR' ? 'blog/csv-validation-pt.html#problem' : 'blog/csv-validation.html#problem',
      ),
      link: t('See the conflicting records', 'Ver os registros com valores diferentes'),
      tools: 'Python · CSV',
      text: t(
        'My Python CSV validator lists the rows that need attention. When a sale ID appears twice with different amounts, I keep both entries in the source and report both positions for review.',
        'Criei um validador de CSV em Python. No arquivo de exemplo, o código 0002 aparece com dois valores diferentes. O programa indica as duas linhas no relatório e preserva a planilha original.',
      ),
    },
    {
      name: t('Release checks', 'Verificação do site'),
      href: github + '/portfolio/blob/main/scripts/check_hiring_publication.py',
      link: t('Read the verification script', 'Ver o código da verificação'),
      tools: 'Python · HTTP · GitHub Actions',
      text: t(
        'After publishing the portfolio, I check the files served by the site against the ones I tested. A working link can still point to last month’s report.',
        'Quando publico uma atualização, comparo os arquivos que o site entrega com os que testei. Um link pode abrir normalmente e ainda trazer o relatório do mês passado.',
      ),
    },
  ];
  return (
    <section id="expertise" className="section expertise">
      <div className="section-heading">
        <div>
          <div className="section-label">{t('03 / EXPERTISE', '03 / COMPETÊNCIAS')}</div>
          <h2>
            {t('How I work', 'Como trabalho')}
            <br />
            <span className="muted">{t('with data', 'com dados')}</span>
          </h2>
        </div>
      </div>
      <div className="skills-list">
        {skills.map((skill, i) => (
          <div className="skill-row" key={skill.href}>
            <h3>
              <button
                className="skill-trigger"
                type="button"
                aria-expanded={expanded === i}
                aria-controls={'example-' + i}
                onClick={() => setExpanded(expanded === i ? null : i)}
              >
                <span className="skill-index" aria-hidden="true">
                  0{i + 1}
                </span>
                <span className="skill-name">{skill.name}</span>
                <span className="skill-tools">{skill.tools}</span>
                <ChevronDown size={20} />
              </button>
            </h3>
            <div className="skill-content" id={'example-' + i} hidden={expanded !== i}>
              <p>{skill.text}</p>
              <a className="text-link" href={skill.href}>
                {skill.link} <ArrowUpRight size={15} />
              </a>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

function Services() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  const services = [
    {
      name: t('Dashboards & BI', 'Painéis de indicadores'),
      description: t(
        'I build dashboards for comparing regions and time periods. In the IBGE example you can select a state, follow earnings over time and download the rows behind the chart.',
        'Monto painéis para comparar períodos e regiões. No exemplo com dados do IBGE, você pode escolher um estado, acompanhar o rendimento ao longo do tempo e baixar a tabela usada no gráfico.',
      ),
      proof: t('Explore the IBGE income dashboard', 'Abrir o painel de renda'),
      href: localUrl('demos/income/'),
      subject: t(
        'Project enquiry: a dashboard for regional indicators',
        'Projeto de painel de indicadores por região',
      ),
    },
    {
      name: t('Process automation', 'Automação de processos'),
      description: t(
        'For a monthly report, I can automate the import from a spreadsheet or API, check for missing records and flag problems before the update goes out.',
        'Se todo mês você baixa uma planilha para atualizar um relatório, posso automatizar a importação e avisar quando faltarem registros. Também trabalho com dados de APIs.',
      ),
      proof: t('See how the IBGE report is rebuilt', 'Como gero o relatório com dados do IBGE (em inglês)'),
      href: github + '/analise-renda-brasil#run-locally',
      subject: t(
        'Project enquiry: automating a recurring report',
        'Projeto de automação de relatório recorrente',
      ),
    },
    {
      name: t('Order reconciliation', 'Conciliação de pedidos'),
      description: t(
        'If both systems use the same order IDs, I can match a month of sales and list missing orders, duplicates and differences in amounts. First I check that the reporting periods line up.',
        'Cruzo as vendas registradas em dois sistemas e entrego uma planilha com os pedidos que faltam, aparecem em dobro ou têm valores diferentes. Antes, confiro se as datas de fechamento coincidem.',
      ),
      proof: t('Trace a duplicate order in DataFlow', 'Rastrear um pedido duplicado no DataFlow'),
      href: localUrl(salesReplay),
      subject: t('Project enquiry: reconciling order data', 'Projeto de conciliação de dados de pedidos'),
    },
    {
      name: t('Monitoring live data', 'Monitoramento de dados'),
      description: t(
        'A price that stays flat can mean the feed stopped. I can show the last reading alongside its arrival time and the delay between updates.',
        'Um preço parado na tela pode ser sinal de que os dados deixaram de chegar. Posso mostrar o último valor recebido, o horário de chegada e o intervalo entre as atualizações.',
      ),
      proof: t('Inspect data freshness in MarketPulse', 'Ver a atualização dos dados no MarketPulse'),
      href: localUrl('demos/marketpulse/'),
      subject: t('Project enquiry: a live event dashboard', 'Projeto de painel de eventos em tempo real'),
    },
  ];
  return (
    <section tabIndex={-1} id="servicos" className="section services">
      <div className="section-label">{t('04 / HOW I CAN HELP', '04 / SERVIÇOS')}</div>
      <div className="services-heading">
        <h2>{t('Freelance services', 'Trabalhos por projeto')}</h2>
      </div>
      <div className="service-list">
        {services.map((service) => (
          <article className="service" key={service.href}>
            <div>
              <h3>{service.name}</h3>
              <p>{service.description}</p>
              <div className="service-actions">
                <a href={service.href}>{service.proof}</a>
                <a
                  href={email + '?subject=' + encodeURIComponent(service.subject)}
                  aria-label={t('Discuss by email', 'Conversar por e-mail') + ' · ' + service.name}
                >
                  {t('Discuss by email', 'Conversar por e-mail')}{' '}
                  <ArrowUpRight size={15} aria-hidden="true" />
                </a>
              </div>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

function Contact() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  return (
    <section tabIndex={-1} id="contato" className="section contact">
      <div className="section-label">{t('05 / LET’S TALK', '05 / VAMOS CONVERSAR')}</div>
      <div className="contact-grid">
        <div className="contact-intro">
          <h2>
            {t('Tell me', 'Vamos falar')}
            <br />
            {t('about your', 'sobre seu')}
            <br />
            {t('project', 'projeto')}
            <span>.</span>
          </h2>
          <p>
            {t(
              'What do you need to deliver, and when? A short description of the files you use is enough to get started.',
              'Me conte o que precisa ficar pronto e qual é o prazo. Pode escrever direto para o meu e-mail, sem anexar os arquivos.',
            )}
          </p>
          <p>
            {t(
              'Working languages: Portuguese and English (B2). I’m a beginner in Japanese.',
              'Atendo em português e inglês (B2). Tenho conhecimento básico de japonês.',
            )}
          </p>
          <a className="contact-main-link" href={email}>
            {t('Email me', 'Envie um e-mail')} <ArrowUpRight size={27} />
          </a>
          <EmailAddress />
          <div className="social-links">
            <a href={localUrl('resume/')}>
              {t('Resume', 'Currículo')} <ArrowUpRight size={14} />
            </a>
            <a href={linkedin} target="_blank" rel="noreferrer">
              LinkedIn <ArrowUpRight size={14} />
            </a>
            <a href={github} target="_blank" rel="noreferrer">
              GitHub <ArrowUpRight size={14} />
            </a>
          </div>
        </div>
        <ContactForm />
      </div>
      <PrivacyNotice />
      <footer>
        <a href="#inicio" className="wordmark">
          TM<span>.</span>
        </a>
        <p>{t('Data analysis · São Paulo, Brazil', 'Análise de dados · São Paulo, Brasil')}</p>
        <span>© 2026 Maurício Taguchi</span>
        <a href="#inicio" aria-label={t('Back to home', 'Voltar ao início')}>
          <ArrowUpRight size={24} />
        </a>
      </footer>
    </section>
  );
}

function TechnicalWriting() {
  const blog = useBlogEdition();
  const t = useTranslation();
  return (
    <aside className="technical-writing" aria-labelledby="technical-writing-title">
      <div>
        <div>
          <h2 id="technical-writing-title">{t('Technical articles', 'Artigos técnicos')}</h2>
          <p>
            {t(
              'Check a sales CSV, retry a request after a lost connection or test a currency SDK offline.',
              'Escrevi sobre como conferir um CSV de vendas, reenviar uma requisição sem duplicar um pedido e testar um SDK de câmbio sem acessar a API.',
            )}
          </p>
        </div>
        <a hrefLang={blog.lang} href={blog.url}>
          {t('Explore the blog', 'Explore o blog')}
        </a>
      </div>
    </aside>
  );
}

export default function Portfolio() {
  return (
    <LanguageProvider>
      <PortfolioContent />
    </LanguageProvider>
  );
}
function PortfolioContent() {
  const t = useTranslation();

  useLayoutEffect(() => {
    // A shared section link can load before React has inserted the target.
    const target = document.getElementById(window.location.hash.slice(1));
    target?.scrollIntoView({ behavior: 'instant' });
  }, []);

  return (
    <>
      <a className="skip-link" href="#projetos">
        {t('Skip to projects', 'Ir para os projetos')}
      </a>
      <Navbar />
      <main id="inicio">
        <Hero />
        <Projects />
        <About />
        <Expertise />
        <TechnicalWriting />
        <Services />
        <Contact />
      </main>
    </>
  );
}
