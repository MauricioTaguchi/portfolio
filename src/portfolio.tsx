import { useEffect, useRef, useState, type FormEvent } from 'react';
import { ArrowDown, ArrowUpRight, Check, Copy, Menu, X } from 'lucide-react';
import { Dialog, DialogContent, DialogTitle, DialogDescription, DialogTrigger, DialogClose } from '@/components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Accordion, AccordionItem, AccordionTrigger, AccordionContent } from '@/components/ui/accordion';
import HeroPortrait from './portrait';
import { assetUrl } from './lib/assets';
import { LanguageProvider, LanguageSwitch, useLanguage, useLocalizedUrl, useTranslation } from './language';

const github = 'https://github.com/MauricioTaguchi';
const salesReplay = 'demos/dataflow/?case=sales-replay';
const email = 'mailto:mauricioryotoitataguchi@gmail.com';
const linkedin = 'https://www.linkedin.com/in/mauriciotaguchi/';

function useBlogEdition() {
  const { language } = useLanguage();
  const pt = language === 'pt';
  return { url: assetUrl(pt ? 'blog/index-pt.html' : 'blog/'), lang: pt ? 'pt-BR' : 'en' };
}

function Navbar() {
  const blog = useBlogEdition();
  const [open, setOpen] = useState(false);
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  const navigation = [[t('About', 'Sobre'), '#sobre'], [t('Projects', 'Projetos'), '#projetos'], [t('Expertise', 'Competências'), '#expertise'], [t('Case studies', 'Estudos de caso'), localUrl('case-studies/')], [t('Blog', 'Blog'), blog.url], [t('Contact', 'Contato'), '#contato']];
  return <header className="site-header">
    <a href="#inicio" className="wordmark" aria-label={t('Maurício Taguchi, home', 'Maurício Taguchi, início')}>TM<span>.</span></a>
    <nav aria-label={t('Main navigation', 'Navegação principal')}>{navigation.map(([name, href]) => <a key={href} href={href}>{name}</a>)}</nav>
    <div className="header-actions"><LanguageSwitch /><a className="header-cta" href="#contato">{t('Let’s talk', 'Vamos conversar')} <ArrowUpRight size={16} /></a></div>
    <Dialog open={open} onOpenChange={setOpen}><DialogTrigger asChild><button className="menu-button" aria-label={t('Open menu', 'Abrir menu')}><Menu size={23} /></button></DialogTrigger>
      <DialogContent className="mobile-menu" showCloseButton={false}>
        <DialogTitle className="sr-only">{t('Navigation menu', 'Menu de navegação')}</DialogTitle><DialogDescription className="sr-only">{t('Explore the sections of Maurício Taguchi’s portfolio.', 'Explore as seções do portfólio de Maurício Taguchi.')}</DialogDescription>
        <div className="mobile-menu-top"><span className="wordmark">TM<span>.</span></span><LanguageSwitch /><DialogClose asChild><button aria-label={t('Close menu', 'Fechar menu')}><X size={27} /></button></DialogClose></div>
        <nav aria-label={t('Mobile menu', 'Menu móvel')}>{navigation.map(([name, href], i) => <a key={href} href={href} onClick={() => setOpen(false)}><span aria-hidden="true">0{i + 1}</span>{name}<ArrowUpRight /></a>)}</nav>
        <p>{t('São Paulo, Brazil', 'São Paulo, Brasil')}<br />{t('Remote freelance work', 'Projetos freelance 100% remotos')}</p>
      </DialogContent>
    </Dialog>
  </header>;
}

const fipeBulletin = 'https://downloads.fipe.org.br/publicacoes/boletim-salariometro-202407.pdf#page=20';

function Hero() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  return (
    <section className="hero-track" aria-label={t('Introduction', 'Apresentação')}>
      <div className="hero">
        <div className="hero-heading">
          <span className="eyebrow">{t('Data analyst · São Paulo', 'Analista de dados · São Paulo')}</span>
          <h1>Maurício <br />Taguchi<span aria-hidden="true" /></h1>
          <div className="freelance-intro">
            <p>{t('I match payments to invoices and automate monthly reports with Python and Power BI.', 'Confiro se os pagamentos batem com as faturas e automatizo relatórios mensais em Python e Power BI.')}</p>
            <strong>{t('Fully remote freelance work', 'Projetos 100% remotos')}</strong>
          </div>
          <div className="hero-project-links">
            <a href={email} className="button-primary">{t('Request a quote by email', 'Pedir orçamento por e-mail')} <ArrowUpRight size={19} /></a>
            <a href={localUrl('demos/reconciliation/')} className="text-link">{t('See a reconciliation example', 'Ver um exemplo de conciliação')} <ArrowUpRight size={17} /></a>
          </div>
        </div>
        <HeroPortrait />
        <div className="hero-bio">
          <p>{t('At FIPE, I worked with collective bargaining data for the Salariômetro bulletin.', 'Na FIPE, trabalhei com os dados de negociações coletivas do Salariômetro.')}</p>
          <a href={fipeBulletin} hrefLang="pt-BR" type="application/pdf">
            {t('Read the FIPE bulletin', 'Ver o boletim da FIPE')}
            <span className="sr-only"> (PDF, p. 20)</span>
          </a>
        </div>
        <div className="hero-bottom">
          <a href="#projetos" className="scroll-hint">{t('View projects', 'Ver projetos')} <ArrowDown size={15} /></a>
        </div>
      </div>
    </section>
  );
}

function ResumeLinks() {
  const t = useTranslation();
  const { language } = useLanguage();
  const en = { path: 'resume/mauricio-taguchi-resume.pdf', lang: 'en', label: t('Resume in English', 'Currículo em inglês') };
  const pt = { path: 'resume/mauricio-taguchi-curriculo-pt.pdf', lang: 'pt-BR', label: t('Resume in Portuguese', 'Currículo em português') };
  const downloads = language === 'pt' ? [pt, en] : [en, pt];
  return (
    <>
      <div className="hiring-links">
        {downloads.map(({ path, lang, label }) => (
          <a key={lang} href={assetUrl(path)} hrefLang={lang} type="application/pdf" download>{label}</a>
        ))}
      </div>
      <p className="availability">
        {t('Open to staff roles in analytics and BI', 'Também aceito propostas de vagas em dados e BI')}<br />
        {t('São Paulo · Remote or hybrid', 'São Paulo · Remoto ou híbrido')}
      </p>
    </>
  );
}

function Projects() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  const { language } = useLanguage();
  const projects = [
    { name: 'DataFlow', number: '02', category: t('DATA ENGINEERING & QUALITY', 'ENGENHARIA E QUALIDADE DE DADOS'), description: t('One duplicate order changed the sales ranking', 'Um pedido repetido mudou o resultado das vendas'), body: t('A chair worth R$899.90 appears twice in this sample. Removing the extra row puts online sales R$498.10 ahead of store sales. I left one order out of the totals because its amount was missing.', 'Na amostra, uma cadeira de R$ 899,90 aparece duas vezes. Ao retirar a cópia, vi que as vendas da loja virtual superavam as da loja física em R$ 498,10. Deixei um pedido sem valor fora da soma.'), href: localUrl(salesReplay), linkLabel: t('Check the duplicate order', 'Conferir o pedido duplicado'), stack: ['Python', 'FastAPI', 'React', 'PostgreSQL'], repo: 'data-analytics-platform', image: assetUrl('images/dataflow.webp'), cls: 'dataflow', alt: t('DataFlow interface with indicators and charts using demonstration data.', 'Interface do DataFlow com indicadores e gráficos usando dados de demonstração.') },
    { name: 'MarketPulse', number: '03', category: t('NEAR-REAL-TIME DATA', 'DADOS QUASE EM TEMPO REAL'), description: t('Spotting a stale quote', 'Como identificar uma cotação atrasada'), body: t('I compare the time of each trade with the time it reached the server. The demo replays simulated trades. The full application receives Binance quotes and updates the chart over a WebSocket.', 'Comparo o horário de cada negociação com o momento em que o servidor a recebeu. A demonstração usa operações simuladas. Na aplicação completa, o servidor recebe as cotações da Binance e atualiza o gráfico via WebSocket.'), href: localUrl('demos/marketpulse/'), linkLabel: t('Open the market demo', 'Abrir a demonstração do mercado'), stack: ['Java', 'Spring Boot', 'React', 'Redis'], repo: 'marketpulse-live-dashboard', image: assetUrl('images/marketpulse.webp'), cls: 'marketpulse', alt: t('MarketPulse demonstration interface showing prices, volume and pipeline monitoring.', 'Interface de demonstração do MarketPulse com preços, volume e monitoramento do pipeline.') },
  ];
  return <section tabIndex={-1} id="projetos" className="section work"><div className="section-heading"><div><div className="section-label">{t('01 / SELECTED PROJECTS', '01 / PROJETOS SELECIONADOS')}</div><h2>{t('Selected work in', 'Projetos em')}<br /><span className="muted">{t('data and BI.', 'dados e BI.')}</span></h2></div><a className="text-link" href={github + '?tab=repositories'} target="_blank" rel="noreferrer">{t('All projects on GitHub', 'Todos os projetos no GitHub')} <ArrowUpRight size={17} /></a></div>
    <article className="income-project"><div className="income-intro"><span className="project-index">/01</span><span className="small-label">{t('ANALYTICS & BI', 'ANÁLISE DE DADOS E BI')}</span><h3>{t('Income Analysis', 'Análise de Renda')}<br />{t('in Brazil', 'no Brasil')}<span>.</span></h3>
      <p>{t('Compare monthly earnings across Brazil’s 27 federal units over 20 quarters. The dashboard uses the December 2026 IBGE data release. The Power BI study preserves the figures I downloaded in August.', 'Compare a renda mensal das 27 unidades da Federação ao longo de 20 trimestres. O painel usa a série do IBGE revisada em dezembro de 2026. No estudo em Power BI, mantive os dados que baixei em agosto.')}</p>
      <div className="stack"><span>Power BI</span><span>DAX</span><span>SQL</span><span>Python</span></div><div className="income-actions"><a href={localUrl('demos/income/')} className="text-link">{t('Explore the dashboard', 'Explore o dashboard')} <ArrowUpRight size={17} /></a><a href={localUrl('case-studies/brazil-income.html')} className="text-link">{t('Read income case study', 'Leia o estudo de renda')} <ArrowUpRight size={17} /></a><a href={github + '/analise-renda-brasil'} className="text-link" target="_blank" rel="noreferrer">{t('Source code on GitHub', 'Código-fonte no GitHub')} <ArrowUpRight size={16} /></a></div>
      <a href={localUrl('case-studies/brazil-income.html#power-bi-validation')} className="text-link">{t('Power BI report and 15 DAX checks', 'Relatório Power BI e 15 testes DAX')} <ArrowUpRight size={16} /></a>
      <a href={github + '/analise-renda-brasil/blob/main/docs/FORECAST_BACKTEST.md'} className="forecast-study">
        {t('Read the one-quarter-ahead income forecast study', 'Ler a avaliação da previsão de renda para o trimestre seguinte')}
      </a>
    </div><div className="income-comparison"><span className="small-label">{t('REAL MONTHLY EARNINGS · Q3 2026', 'RENDIMENTO MENSAL REAL · 3º TRI. 2026')}</span><dl><div><dt>{t('All 27 federal units', 'Todas as 27 unidades federativas')}</dt><dd>{t('R$3,481.52', 'R$ 3.481,52')}</dd></div><div><dt>{t('Southeast · 4 states', 'Sudeste · 4 estados')}</dt><dd>{t('R$3,966.00', 'R$ 3.966,00')}</dd></div></dl><p>{t('Each federal unit carries equal weight. The Southeast mean was R$484.48 higher.', 'Cada unidade federativa tem o mesmo peso. A média do Sudeste foi R$ 484,48 maior.')}</p></div></article>
    {projects.map(project => <article className={'project ' + project.cls} key={project.repo}><a href={project.href} className="project-visual" data-cursor={t('VIEW', 'VER')} aria-label={project.name + ' · ' + project.linkLabel}><div className="project-visual-top"><span>{project.name}</span><ArrowUpRight size={25} /></div><div className="project-screen"><img src={project.image} alt={project.alt} loading="lazy" width={project.cls === 'dataflow' ? 1266 : 1488} height={project.cls === 'dataflow' ? 712 : 1380} /></div><span className="image-caption">{t('PROJECT INTERFACE · DEMONSTRATION DATA', 'INTERFACE DO PROJETO · DADOS DE DEMONSTRAÇÃO')}</span></a><div className="project-info"><div className="project-title"><span className="project-index">/{project.number}</span><h3>{project.name}</h3><span className="project-category">{project.category}</span></div><div className="project-copy"><h4>{project.description}</h4><p>{project.body}</p><div className="project-end"><div className="stack">{project.stack.map(item => <span key={item}>{item}</span>)}</div><a className="text-link" href={project.href}>{project.linkLabel} <ArrowUpRight size={16} /></a>{project.repo === 'data-analytics-platform' && <>
        <a className="text-link" href={localUrl(language === 'pt' ? 'case-studies/varejo-brasil.html' : 'case-studies/brazil-retail.html')}>
          {t('Where did retail revenue rise as volume fell?', 'Em qual atividade do varejo a receita subiu e o volume caiu?')} <ArrowUpRight size={16} />
        </a>
        <a className="text-link" href={localUrl('demos/reconciliation/')}>{t('Match payments to invoices', 'Conferir pagamentos e faturas')} <ArrowUpRight size={16} /></a>
        <a className="text-link" href={localUrl('case-studies/dataflow.html')}>{t('Read case study', 'Ler estudo de caso')} <ArrowUpRight size={16} /></a>
      </>}
        {project.cls === 'marketpulse' && <a className="text-link" href={localUrl('case-studies/marketpulse.html')}>{t('Read the MarketPulse case study', 'Ler o estudo de caso do MarketPulse')} <ArrowUpRight size={16} /></a>}
        <a className="text-link" href={github + '/' + project.repo} target="_blank" rel="noreferrer">{t('Source code on GitHub', 'Código-fonte no GitHub')} <ArrowUpRight size={16} /></a>
      </div></div></div></article>)}
  </section>;
}

function About() {
  const t = useTranslation();
  return (
    <section id="sobre" className="section about">
      <div className="section-label">{t('02 / ABOUT ME', '02 / SOBRE MIM')}</div>
      <div className="about-grid">
        <div>
          <h2>{t('From FIPE', 'Da FIPE aos')}<br /><span className="muted">{t('to freelancing', 'projetos atuais')}</span></h2>
          <ResumeLinks />
        </div>
        <div className="about-copy">
          <p className="lead">{t('During my internship at FIPE, I checked collective bargaining records before researchers used them in their reports.', 'No estágio na FIPE, eu conferia os registros de negociações coletivas usados nos relatórios da equipe de pesquisa.')}</p>
          <p>{t('When records disagreed, I investigated the differences and documented the checks so my colleagues could repeat them. I also automated parts of the data collection and processing with Python and R.', 'Quando dois registros não batiam, eu investigava a diferença e anotava como tinha feito a conferência. Assim, meus colegas podiam repetir o processo. Também usei Python e R para automatizar parte da coleta e do tratamento dos dados.')}</p>
          <p>{t('I’ve worked on a freelance basis since August 2026. To estimate the cost and timeline, I ask for a sample with personal details removed and a description of the result you need. We can agree on the details by email.', 'Desde agosto de 2026, trabalho por projeto. Para estimar preço e prazo, peço uma amostra sem dados pessoais e uma descrição do que a equipe precisa receber. Podemos combinar tudo por e-mail.')}</p>
          <div className="career-links">
            <a href={linkedin} className="text-link" target="_blank" rel="noreferrer">LinkedIn <ArrowUpRight size={17} /></a>
            <a href={github} className="text-link" target="_blank" rel="noreferrer">{t('My GitHub', 'Meu GitHub')} <ArrowUpRight size={17} /></a>
          </div>
        </div>
      </div>
      <div className="credentials">
        <div><span className="small-label">{t('EXPERIENCE', 'EXPERIÊNCIA')}</span><strong>FIPE</strong><p>{t('Data Analysis Internship', 'Estágio em Análise de Dados')}<br />{t('Jun. 2024 — Dec. 2025', 'Jun. 2024 — Dez. 2025')}</p></div>
        <div><span className="small-label">{t('EDUCATION', 'FORMAÇÃO')}</span><strong>{t('Computer Science', 'Ciência da Computação')}</strong><p>{t('Bachelor’s degree · UNIP · 2026', 'Bacharelado · UNIP · 2026')}</p></div>
        <div><span className="small-label">{t('FOCUS', 'FOCO')}</span><strong>{t('Data quality', 'Qualidade de dados')}</strong><p>{t('Reconciliation and reporting', 'Conciliação e relatórios')}</p></div>
      </div>
    </section>
  );
}

function Expertise() {
  const t = useTranslation();
  const skills = [
    { name: t('Analytics & BI', 'Análise de Dados e BI'), tools: 'Power BI · DAX · Excel · Pandas · R', text: t('For the IBGE dashboard, I calculated the average of the four state figures for the Southeast. Each state counts once, so the result gives São Paulo and Espírito Santo equal weight.', 'No painel do IBGE, calculei a média dos quatro estados do Sudeste. São Paulo e Espírito Santo têm o mesmo peso nessa conta. Para estimar a renda dos moradores da região, seria preciso considerar o tamanho das populações.') },
    { name: t('Data & Engineering', 'Dados e Engenharia'), tools: 'SQL · PostgreSQL · SQL Server · ETL', text: t('Two monitors cost R$699 each. The same customer bought them on the same day, but the order numbers differed. I kept both orders in the DataFlow sample and removed the duplicate chair order.', 'Na amostra do DataFlow, a mesma cliente comprou dois monitores de R$ 699 no mesmo dia. Mantive as duas vendas porque os pedidos tinham números diferentes. A duplicata era a cadeira do pedido 100002.') },
    { name: t('Code & Automation', 'Código e Automação'), tools: 'Python · FastAPI · Java · React · TypeScript', text: t('My Python CSV validator lists the rows that need attention. When a sale ID appears twice with different amounts, I keep both entries in the source and report both positions for review.', 'Criei um validador de CSV em Python. No arquivo de exemplo, o código 0002 aparece com dois valores diferentes. O programa indica as duas linhas no relatório e preserva a planilha original.') },
    { name: t('Delivery & Tools', 'Entregas e Ferramentas'), tools: 'Git · GitHub Actions · Docker · Redis', text: t('After publishing the portfolio, I check the files served by the site against the ones I tested. A working link can still point to last month’s report.', 'Quando publico uma atualização, comparo os arquivos que o site entrega com os que testei. Um link pode abrir normalmente e ainda trazer o relatório do mês passado.') },
  ];
  return <section id="expertise" className="section expertise"><div className="section-heading"><div><div className="section-label">{t('03 / EXPERTISE', '03 / COMPETÊNCIAS')}</div><h2>{t('How I work', 'Como trabalho')}<br /><span className="muted">{t('with data', 'com dados')}</span></h2></div><p>{t('Select a skill', 'Escolha uma área')}<br />{t('to see an example', 'para ver um exemplo')}</p></div><Accordion type="single" collapsible defaultValue="skill-0" className="skills-list">{skills.map((skill, i) => <AccordionItem key={i} value={'skill-' + i} className="skill-row"><AccordionTrigger className="skill-trigger"><span className="skill-index">0{i + 1}</span><span className="skill-name">{skill.name}</span><span className="skill-tools">{skill.tools}</span></AccordionTrigger><AccordionContent className="skill-content">{skill.text}</AccordionContent></AccordionItem>)}</Accordion></section>;
}

function Services() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  const services = [
    {
      name: t('Dashboards & BI', 'Dashboards e BI'),
      description: t('Where did earnings rise compared with the same quarter last year? I can build a dashboard with filters by region and period, plus a table your team can check against the source.', 'Em quais regiões o rendimento aumentou em relação ao mesmo trimestre do ano passado? Posso montar um painel com filtros por região e período e uma tabela para sua equipe conferir os números na fonte.'),
      proof: t('Explore the IBGE income dashboard', 'Explorar o painel de renda do IBGE'),
      href: localUrl('demos/income/'),
      subject: t('Project enquiry: a dashboard for regional indicators', 'Projeto de painel de indicadores por região'),
    },
    {
      name: t('Process automation', 'Automação de processos'),
      description: t('For a monthly report, I can automate the import from a spreadsheet or API, check for missing records and flag problems before the update goes out.', 'Se todo mês você baixa uma planilha para atualizar um relatório, posso automatizar a importação e avisar quando faltarem registros. Também trabalho com dados de APIs.'),
      proof: t('See how the IBGE report is rebuilt', 'Ver como o relatório do IBGE é gerado'),
      href: github + '/analise-renda-brasil#run-locally',
      subject: t('Project enquiry: automating a recurring report', 'Projeto de automação de relatório recorrente'),
    },
    {
      name: t('Pipelines & quality', 'Pipelines e qualidade'),
      description: t('If both systems use the same order IDs, I can match a month of sales and list missing orders, duplicates and differences in amounts. First I check that the reporting periods line up.', 'Primeiro, confiro as datas de fechamento e se os dois sistemas usam o mesmo número de pedido. Com essa chave, consigo cruzar as vendas e listar pedidos ausentes, duplicados ou com valores diferentes.'),
      proof: t('Trace a duplicate order in DataFlow', 'Rastrear um pedido duplicado no DataFlow'),
      href: localUrl(salesReplay),
      subject: t('Project enquiry: reconciling order data', 'Projeto de conciliação de dados de pedidos'),
    },
    {
      name: t('Data applications', 'Aplicações de dados'),
      description: t('A price that stays flat can mean the feed stopped. I can show the last reading alongside its arrival time and the delay between updates.', 'Um preço parado na tela pode ser sinal de que os dados deixaram de chegar. Posso mostrar o último valor recebido, o horário de chegada e o intervalo entre as atualizações.'),
      proof: t('Inspect data freshness in MarketPulse', 'Ver a atualização dos dados no MarketPulse'),
      href: localUrl('demos/marketpulse/'),
      subject: t('Project enquiry: a live event dashboard', 'Projeto de painel de eventos em tempo real'),
    },
  ];
  return (
    <section id="servicos" className="section services">
      <div className="section-label">{t('04 / HOW I CAN HELP', '04 / COMO POSSO AJUDAR')}</div>
      <div className="services-heading"><h2>{t('Freelance services', 'Serviços freelance')}</h2></div>
      <div className="service-list">
        {services.map(service => (
          <article className="service" key={service.href}>
            <div>
              <h3>{service.name}</h3>
              <p>{service.description}</p>
              <div className="service-actions">
                <a href={service.href}>{service.proof}</a>
                <a href={email + '?subject=' + encodeURIComponent(service.subject) + '&body=' + encodeURIComponent(t(
                    'What needs checking? Which files do you use and how often? Please leave out personal and financial details.',
                    'O que precisa ser conferido? Quais arquivos você usa e com que frequência? Evite incluir dados pessoais e financeiros.'
                  ))}
                  aria-label={t('Discuss by email', 'Conversar por e-mail') + ' · ' + service.name}>
                  {t('Discuss by email', 'Conversar por e-mail')} <ArrowUpRight size={15} aria-hidden="true" />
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
  const { language } = useLanguage();
  const [topic, setTopic] = useState('data');
  const [prepared, setPrepared] = useState<{ name: string; email: string; message: string; topic: string } | null>(null);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState('');
  const contactTopics = [
    { label: t('Data and BI', 'Dados e BI'), value: 'data', phrase: t('data and BI', 'dados e BI') },
    { label: t('Automation', 'Automação'), value: 'automation', phrase: t('automation', 'automação') },
    { label: t('Data pipeline', 'Pipeline de dados'), value: 'pipeline', phrase: t('a data pipeline', 'um pipeline de dados') },
    { label: t('Web application', 'Aplicação web'), value: 'web', phrase: t('a web application', 'uma aplicação web') },
    { label: t('Career opportunity', 'Oportunidade profissional'), value: 'career', phrase: t('a career opportunity', 'uma oportunidade profissional') },
    { label: t('Something else', 'Outro assunto'), value: 'other', phrase: t('something else', 'outro assunto') },
  ];
  const selected = prepared ? contactTopics.find(item => item.value === prepared.topic) : null;
  function prepareMessage() {
    if (!prepared || !selected) return '';
    const { name, message, email: replyAddress } = prepared;
    if (language === 'ja') {
      return `Maurício Taguchi 様\n\n${name}と申します。${selected.phrase}についてご連絡いたしました。\n\n${message}\n\n返信先：${replyAddress}`;
    }
    if (language === 'pt') {
      return `Olá, Maurício! Meu nome é ${name}.\n\nGostaria de conversar sobre ${selected.phrase}.\n\n${message}\n\nMeu e-mail: ${replyAddress}`;
    }
    return `Hello, Maurício! My name is ${name}.\n\nI’d like to discuss ${selected.phrase}.\n\n${message}\n\nMy email: ${replyAddress}`;
  }
  const message = prepareMessage();
  function prepare(e: FormEvent<HTMLFormElement>) { e.preventDefault(); const data = new FormData(e.currentTarget); setPrepared({ name: String(data.get('name')), email: String(data.get('email')), message: String(data.get('message')), topic }); setCopied(false); setError(''); }
  async function copy() { try { await navigator.clipboard.writeText(message); setCopied(true); setError(''); } catch { setError(t('Select and copy the text below, or open it in your email app.', 'Selecione e copie o texto abaixo ou abra a mensagem no seu aplicativo de e-mail.')); } }
  useEffect(() => { setCopied(false); setError(''); }, [language]);
  const emailDraft = email + '?subject=' + encodeURIComponent(t('Project enquiry — ', 'Proposta de projeto — ') + (selected?.label ?? '')) + '&body=' + encodeURIComponent(message);
  return <section id="contato" className="section contact"><div className="section-label">{t('05 / LET’S TALK', '05 / VAMOS CONVERSAR')}</div><div className="contact-grid"><div className="contact-intro"><h2>{t('Tell me', 'Vamos falar')}<br />{t('about your', 'sobre seu')}<br />{t('project', 'projeto')}<span>.</span></h2><p>{t('What do you need to deliver, and when? A short description of the files you use is enough to get started.', 'O que você precisa entregar e para quando? Para começar, basta descrever os arquivos que usa. Pode deixar os dados confidenciais de fora.')}</p><p>{t('Working languages: Portuguese and English (B2). I’m a beginner in Japanese.', 'Idiomas de trabalho: português e inglês (B2). Meu japonês é iniciante.')}</p><a className="contact-main-link" href={email}>{t('Email me', 'Envie um e-mail')} <ArrowUpRight size={27} /></a><div className="social-links"><a href={localUrl('resume/')}>{t('Resume', 'Currículo')} <ArrowUpRight size={14} /></a><a href={linkedin} target="_blank" rel="noreferrer">LinkedIn <ArrowUpRight size={14} /></a><a href={github} target="_blank" rel="noreferrer">GitHub <ArrowUpRight size={14} /></a></div></div>
    <div className="contact-form-wrap"><h3>{t('Write a message', 'Escreva sua mensagem')}</h3><p className="form-note">{t('Prepare your message, then open it in your email app or copy it to LinkedIn.', 'Prepare sua mensagem e abra no seu aplicativo de e-mail ou copie para o LinkedIn.')}</p><form onSubmit={prepare}><div className="form-pair"><label>{t('Your name', 'Seu nome')}<input name="name" autoComplete="name" required maxLength={100} placeholder={t('What should I call you?', 'Como posso chamar você?')} /></label><label>{t('E-mail', 'E-mail')}<input name="email" type="email" autoComplete="email" required maxLength={150} placeholder={t('you@company.com', 'voce@empresa.com')} /></label></div><label>{t('What would you like to discuss?', 'Sobre o que gostaria de conversar?')}<Select value={topic} onValueChange={setTopic}><SelectTrigger className="contact-select" aria-label={t('Project type', 'Tipo de projeto')}><SelectValue /></SelectTrigger><SelectContent>{contactTopics.map(({ label, value }) => <SelectItem key={value} value={value}>{label}</SelectItem>)}</SelectContent></Select></label><label>{t('Your message', 'Sua mensagem')}<textarea name="message" required minLength={10} maxLength={2500} rows={3} placeholder={t('What challenge would you like to solve?', 'Qual desafio você gostaria de resolver?')} /></label><button type="submit" className="contact-submit">{t('Prepare message', 'Preparar mensagem')} <ArrowUpRight size={20} /></button><p className="privacy-note">{t('This form does not send anything. Review and send the message in your email app or LinkedIn.', 'Este formulário não envia nada. Revise e envie a mensagem pelo seu aplicativo de e-mail ou LinkedIn.')}</p></form>
      {prepared ? <div className="prepared-message" role="status"><h4>{t('Your message is ready to copy', 'Sua mensagem está pronta')}</h4><textarea aria-label={t('Prepared message', 'Mensagem preparada')} value={message} readOnly rows={6} /><div><a className="open-email" href={emailDraft}>{t('Open email draft', 'Abrir rascunho de e-mail')} <ArrowUpRight size={16} /></a><button onClick={copy}>{copied ? <Check size={16} /> : <Copy size={16} />} {copied ? t('Copied', 'Copiada') : t('Copy message', 'Copiar mensagem')}</button><a href={linkedin} target="_blank" rel="noreferrer">{t('Open LinkedIn', 'Abrir LinkedIn')} <ArrowUpRight size={16} /></a></div>{error ? <p>{error}</p> : null}</div> : null}
    </div></div><footer><a href="#inicio" className="wordmark">TM<span>.</span></a><p>{t('Data analysis · São Paulo, Brazil', 'Análise de dados · São Paulo, Brasil')}</p><span>© 2026 Maurício Taguchi</span><a href="#inicio" aria-label={t('Back to home', 'Voltar ao início')}><ArrowUpRight size={24} /></a></footer></section>;
}

function TechnicalWriting() {
  const blog = useBlogEdition();
  const t = useTranslation();
  return <aside className="technical-writing" aria-labelledby="technical-writing-title"><div><div><h2 id="technical-writing-title">{t('Technical articles', 'Artigos técnicos')}</h2><p>{t('Check a sales CSV, retry a request after a lost connection or test a currency SDK offline.', 'Como conferir um CSV de vendas, repetir um pedido após perder a conexão e testar um SDK de câmbio sem consultar a API.')}</p></div><a hrefLang={blog.lang} href={blog.url}>{t('Explore the blog', 'Explore o blog')}</a></div></aside>;
}

function Motion(){
const cursor=useRef<HTMLDivElement>(null);
useEffect(()=>{let cleanup=()=>{};let cancelled=false;const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(!reduce){Promise.all([import('gsap'),import('gsap/ScrollTrigger'),import('lenis')]).then(([g,s,l])=>{if(cancelled)return;g.gsap.registerPlugin(s.ScrollTrigger);const lenis=new l.default({duration:.9,anchors:{offset:-90},smoothWheel:true});lenis.on('scroll',s.ScrollTrigger.update);const raf=(time:number)=>lenis.raf(time*1000);g.gsap.ticker.add(raf);g.gsap.ticker.lagSmoothing(0);const ctx=g.gsap.context(()=>{g.gsap.utils.toArray<HTMLElement>('.section-heading, .about-grid, .credentials, .project-info, .services-heading').forEach(el=>g.gsap.from(el,{y:28,autoAlpha:0,duration:.75,ease:'power2.out',scrollTrigger:{trigger:el,start:'top 93%',once:true}}));});cleanup=()=>{ctx.revert();g.gsap.ticker.remove(raf);lenis.destroy();};});}
const el=cursor.current;const useCursor=matchMedia('(pointer:fine)').matches&&!reduce;
const move=(e:PointerEvent)=>{if(!el||!useCursor)return;el.style.transform=`translate3d(${e.clientX}px,${e.clientY}px,0)`;el.style.opacity='1';const target=(e.target as HTMLElement).closest('[data-cursor],a,button');el.classList.toggle('active',!!target);el.textContent=target?.getAttribute('data-cursor')??'';};const leave=()=>{if(el)el.style.opacity='0';};if(useCursor){document.addEventListener('pointermove',move,{passive:true});document.addEventListener('pointerleave',leave);}return()=>{cancelled=true;cleanup();document.removeEventListener('pointermove',move);document.removeEventListener('pointerleave',leave);};},[]);
return <div className="custom-cursor" ref={cursor} aria-hidden="true"/>;
}

export default function Portfolio(){return <LanguageProvider><PortfolioContent /></LanguageProvider>;}
function PortfolioContent(){const t=useTranslation();return <><a className="skip-link" href="#projetos">{t('Skip to projects','Ir para os projetos')}</a><Navbar/><main id="inicio"><Hero/><Projects/><About/><Expertise/><Services/><Contact/></main><Motion/><TechnicalWriting/></>;}
