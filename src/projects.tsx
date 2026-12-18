import { ArrowUpRight } from 'lucide-react';
import { useLanguage, useLocalizedUrl, useTranslation } from './language';
import { assetUrl } from './lib/assets';
import { github, salesReplay } from './links';

function IncomeComparison() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  const { language } = useLanguage();
  const format = new Intl.NumberFormat(language === 'pt' ? 'pt-BR' : 'en-US');
  const editions = [
    {
      date: t('August 2026 extract', 'Base de agosto de 2026'),
      df: 6720,
      ma: 2240,
      query: 'edition=2026q1&quarter=202601',
    },
    {
      date: t('December 2026 extract', 'Base de dezembro de 2026'),
      df: 6881,
      ma: 2317,
      query: 'quarter=202601',
    },
  ];
  return (
    <div className="income-comparison">
      <h4>{t('Monthly earnings in Q1 2026', 'Rendimento mensal no 1º trimestre de 2026')}</h4>
      <p>
        {t(
          'I subtracted Maranhão’s estimate from Distrito Federal’s in each release.',
          'Diferença entre o rendimento médio do Distrito Federal e o do Maranhão, nas duas versões da série do IBGE.',
        )}
      </p>
      <dl>
        {editions.map(({ date, df, ma, query }) => (
          <div key={query}>
            <dt>
              <a href={localUrl('demos/income/?' + query + '#df-ma-gap-title')}>
                {date} <ArrowUpRight size={16} />
              </a>
            </dt>
            <dd>
              R$ {format.format(df - ma)}
              <small>
                R$ {format.format(df)} − R$ {format.format(ma)}
              </small>
            </dd>
          </div>
        ))}
      </dl>
      <p>
        {t(
          'The gap was R$84 wider in the December extract than in the August extract.',
          'Na extração de dezembro, a diferença foi R$ 84 maior que na de agosto.',
        )}
      </p>
    </div>
  );
}

export default function Projects() {
  const t = useTranslation();
  const localUrl = useLocalizedUrl();
  const { language } = useLanguage();
  const projects = [
    {
      name: 'DataFlow',
      number: '02',
      category: t('DATA ENGINEERING & QUALITY', 'ENGENHARIA E QUALIDADE DE DADOS'),
      description: t('One duplicate order changed the sales ranking', 'Qual loja vendeu mais?'),
      body: t(
        'A chair worth R$899.90 appears twice in this sample. Removing the extra row puts online sales R$498.10 ahead of store sales. I left one order out of the totals because its amount was missing.',
        'A loja física parecia ter vendido mais. Ao conferir os pedidos, vi que a mesma venda de R$ 899,90 entrou duas vezes na conta. Retirei a duplicata e a loja virtual passou à frente por R$ 498,10. Deixei fora da soma o pedido de um teclado porque faltava o preço.',
      ),
      href: localUrl(salesReplay),
      linkLabel: t('Check the duplicate order', 'Conferir o pedido duplicado'),
      stack: ['Python', 'FastAPI', 'React', 'PostgreSQL'],
      repo: 'data-analytics-platform',
      image: assetUrl('images/dataflow.webp'),
      cls: 'dataflow',
      alt: t(
        'DataFlow interface with indicators and charts using demonstration data.',
        'Interface do DataFlow com indicadores e gráficos usando dados de demonstração.',
      ),
    },
    {
      name: 'MarketPulse',
      number: '03',
      category: t('NEAR-REAL-TIME DATA', 'DADOS QUASE EM TEMPO REAL'),
      description: t('How long does a price update take to arrive?', 'Quanto tempo uma cotação leva para chegar?'),
      body: t(
        'I built MarketPulse to measure the delay between a price update and its arrival at the server. The demo shows the closing price and delay for each minute of simulated BTC/USDT data. The full dashboard can stream Binance prices over WebSocket.',
        'Criei o MarketPulse para medir quanto tempo cada atualização leva para chegar ao servidor. Na simulação de BTC/USDT, você pode comparar o preço de fechamento e o atraso de cada minuto. O painel completo pode receber cotações da Binance via WebSocket.',
      ),
      href: localUrl('demos/marketpulse/'),
      linkLabel: t('Open the market demo', 'Abrir a demonstração do mercado'),
      stack: ['Java', 'Spring Boot', 'React', 'Redis'],
      repo: 'marketpulse-live-dashboard',
      image: assetUrl('images/marketpulse.webp'),
      cls: 'marketpulse',
      alt: t(
        'MarketPulse demonstration interface showing prices, volume and pipeline monitoring.',
        'Interface de demonstração do MarketPulse com preços, volume e monitoramento do pipeline.',
      ),
    },
  ];
  return (
    <section tabIndex={-1} id="projetos" className="section work">
      <div className="section-heading">
        <div>
          <div className="section-label">{t('01 / SELECTED PROJECTS', '01 / PROJETOS SELECIONADOS')}</div>
          <h2>
            {t('Selected work in', 'Projetos em')}
            <br />
            <span className="muted">{t('data and BI.', 'dados e BI.')}</span>
          </h2>
        </div>
        <a className="text-link" href={github + '?tab=repositories'} target="_blank" rel="noreferrer">
          {t('All projects on GitHub', 'Todos os projetos no GitHub')} <ArrowUpRight size={17} />
        </a>
      </div>
      <article className="income-project">
        <div className="income-intro">
          <span className="project-index">/01</span>
          <span className="small-label">{t('ANALYTICS & BI', 'ANÁLISE DE DADOS E BI')}</span>
          <h3>
            {t('Income Analysis', 'Análise de renda')}
            <br />
            {t('in Brazil', 'no Brasil')}
            <span>.</span>
          </h3>
          <p>
            {t(
              'My August Power BI report and the IBGE data I downloaded in December showed different figures for the same quarter. I kept both files so you can compare them.',
              'Meu relatório de agosto no Power BI e os dados que baixei do IBGE em dezembro mostravam valores diferentes para o mesmo trimestre. Guardei os dois arquivos para você comparar.',
            )}
          </p>
          <div className="stack">
            <span>Power BI</span>
            <span>DAX</span>
            <span>SQL</span>
            <span>Python</span>
          </div>
          <div className="income-actions">
            <a href={localUrl('demos/income/')} className="text-link">
              {t('Explore the dashboard', 'Abrir painel de renda')} <ArrowUpRight size={17} />
            </a>
            <a href={localUrl('case-studies/brazil-income.html')} className="text-link">
              {t('Read income case study', 'Como fiz a análise')} <ArrowUpRight size={17} />
            </a>
            <a href={github + '/analise-renda-brasil'} className="text-link" target="_blank" rel="noreferrer">
              {t('Source code on GitHub', 'Código-fonte no GitHub')} <ArrowUpRight size={16} />
            </a>
          </div>
          <a href={localUrl('case-studies/brazil-income.html#power-bi-validation')} className="text-link">
            {t('Power BI report and 15 DAX checks', 'Relatório Power BI e 15 testes DAX')}{' '}
            <ArrowUpRight size={16} />
          </a>
          <a
            href={github + '/analise-renda-brasil/blob/main/docs/FORECAST_BACKTEST.md'}
            className="forecast-study"
          >
            {t(
              'Read the one-quarter-ahead income forecast study',
              'Como testei a previsão para o trimestre seguinte (em inglês)',
            )}
          </a>
        </div>
        <IncomeComparison />
      </article>
      {projects.map((project) => (
        <article className={'project ' + project.cls} key={project.repo}>
          <a
            href={project.href}
            className="project-visual"
            aria-label={project.name + ' · ' + project.linkLabel}
          >
            <div className="project-visual-top">
              <span>{project.name}</span>
              <ArrowUpRight size={25} />
            </div>
            <div className="project-screen">
              <img
                src={project.image}
                alt={project.alt}
                loading="lazy"
                width={project.cls === 'dataflow' ? 1266 : 1487}
                height={project.cls === 'dataflow' ? 712 : 1787}
              />
            </div>
            <span className="image-caption">{t('SIMULATED DATA', 'DADOS SIMULADOS')}</span>
          </a>
          <div className="project-info">
            <div className="project-title">
              <span className="project-index">/{project.number}</span>
              <h3>{project.name}</h3>
              <span className="project-category">{project.category}</span>
            </div>
            <div className="project-copy">
              <h4>{project.description}</h4>
              <p>{project.body}</p>
              <div className="project-end">
                <div className="stack">
                  {project.stack.map((item) => (
                    <span key={item}>{item}</span>
                  ))}
                </div>
                <a className="text-link" href={project.href}>
                  {project.linkLabel} <ArrowUpRight size={16} />
                </a>
                {project.repo === 'data-analytics-platform' && (
                  <>
                    <a
                      className="text-link"
                      href={localUrl(
                        language === 'pt'
                          ? 'case-studies/varejo-brasil.html'
                          : 'case-studies/brazil-retail.html',
                      )}
                    >
                      {t(
                        'Where did retail revenue rise as volume fell?',
                        'Em qual atividade do varejo a receita subiu e o volume caiu?',
                      )}{' '}
                      <ArrowUpRight size={16} />
                    </a>
                    <a className="text-link" href={localUrl('demos/reconciliation/')}>
                      {t('Match payments to invoices', 'Conferir pagamentos e faturas')}{' '}
                      <ArrowUpRight size={16} />
                    </a>
                    <a className="text-link" href={localUrl('case-studies/dataflow.html')}>
                      {t('Read case study', 'Ler estudo de caso')} <ArrowUpRight size={16} />
                    </a>
                  </>
                )}
                {project.cls === 'marketpulse' && (
                  <a className="text-link" href={localUrl('case-studies/marketpulse.html')}>
                    {t('Read the MarketPulse case study', 'Ler o estudo de caso do MarketPulse')}{' '}
                    <ArrowUpRight size={16} />
                  </a>
                )}
                <a className="text-link" href={github + '/' + project.repo} target="_blank" rel="noreferrer">
                  {t('Source code on GitHub', 'Código-fonte no GitHub')} <ArrowUpRight size={16} />
                </a>
              </div>
            </div>
          </div>
        </article>
      ))}
    </section>
  );
}
