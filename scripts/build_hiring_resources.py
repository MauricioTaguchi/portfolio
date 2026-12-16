"""Build public hiring resources from reviewed content and a pinned data snapshot."""
from __future__ import annotations
import csv, hashlib, html, io, json, shutil, sqlite3, zipfile
from pathlib import Path
from retail_case import retail_body
from reportlab import rl_config
rl_config.invariant = 1
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'public'
SOURCE=PUBLIC/'case-studies/data/income.csv'
BASE='https://mauriciotaguchi.com.br'
INCOME_COMMIT='5810d34116d0e8da9ab10005c561359e73a8560a'
DATAFLOW_COMMIT='8c56e802b01af4364c8fec049eb8f4d5b188520b'

def write(path:Path,text:str):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf-8')

def load_income(source=SOURCE):
    with source.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
    for r in rows:
        for k in ('year','quarter_number','state_code'):r[k]=int(r[k])
        r['income_real_brl']=float(r['income_real_brl'])
    if len(rows)!=540 or len({(r['quarter_code'],r['state_code']) for r in rows})!=540:
        raise ValueError('Unexpected snapshot grain or duplicates')
    if any(len({r['state_code'] for r in rows if r['quarter_code']==q})!=27 for q in {r['quarter_code'] for r in rows}):
        raise ValueError('Incomplete federal-unit coverage')
    return rows

def page(title,description,body,relative,*,social_image=None,social_image_alt='',extra_css='',
         language='en',alternate_pages=None):
    if language == 'pt-BR':
        skip, navigation, portfolio, studies, resume_label = (
            'Pular para o conteúdo', 'Navegação principal', 'Portfólio', 'Estudos de caso', 'Currículo')
        role, contact = 'Análise de dados e BI', 'Enviar e-mail'
    else:
        skip, navigation, portfolio, studies, resume_label = (
            'Skip to content', 'Main navigation', 'Portfolio', 'Case studies', 'Resume')
        role, contact = 'Data analysis and BI', 'Email me'
    alternates = ''.join(f'<link rel="alternate" hreflang="{lang}" href="{BASE}/{path}">'
                         for lang, path in (alternate_pages or {}).items())
    social=''
    if social_image:
        share_title=html.escape(f'{title} — Maurício Taguchi',quote=True)
        share_description=html.escape(description,quote=True)
        image_url=html.escape(f'{BASE}/{social_image}',quote=True)
        image_alt=html.escape(social_image_alt,quote=True)
        social=f'''<meta property="og:type" content="article"><meta property="og:site_name" content="Maurício Taguchi"><meta property="og:url" content="{BASE}/{relative}"><meta property="og:title" content="{share_title}"><meta property="og:description" content="{share_description}"><meta property="og:image" content="{image_url}"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{image_alt}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{share_title}"><meta name="twitter:description" content="{share_description}"><meta name="twitter:image" content="{image_url}"><meta name="twitter:image:alt" content="{image_alt}">'''
    # Static source pages retain their native links and are readable without JavaScript.
    case_page = {
        'case-studies/': 'index',
        'case-studies/brazil-income.html': 'brazil-income',
        'case-studies/dataflow.html': 'dataflow',
        'case-studies/brazil-retail.html': 'retail',
        'case-studies/varejo-brasil.html': 'retail',
    }.get(relative)
    if case_page:
        extra_css += (f'<meta name="case-study" content="{case_page}">'
                      '<link rel="stylesheet" href="/case-studies/case-i18n.css">'
                      f'<script defer src="/case-studies/case-locales-{case_page}.js"></script>'
                      '<script defer src="/case-studies/case-i18n.js"></script>')
        if case_page != 'retail':
            body = ('<nav class="case-languages" aria-label="Language">'
                    '<a href="?lang=en" lang="en" hreflang="en" aria-current="page">English</a>'
                    '<a href="?lang=pt" lang="pt-BR" hreflang="pt-BR">Português</a>'
                    '<a href="?lang=ja" lang="ja" hreflang="ja">日本語</a></nav>') + body
    return f'''<!doctype html><html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} — Maurício Taguchi</title><meta name="description" content="{html.escape(description,quote=True)}"><link rel="canonical" href="{BASE}/{relative}">{alternates}{social}<link rel="stylesheet" href="/case-studies/styles.css">{extra_css}<link rel="icon" href="/favicon.svg"><script src="/theme.js"></script><link rel="stylesheet" href="/theme.css"></head><body><a class="skip" href="#content">{skip}</a><header class="top"><a class="brand" href="/">TM<span>.</span></a><nav aria-label="{navigation}"><a href="/">{portfolio}</a><a href="/case-studies/">{studies}</a><a href="/blog/">Blog</a><a href="/resume/">{resume_label}</a></nav></header><main id="content">{body}</main><footer><span>Maurício Taguchi · {role}</span><a href="mailto:mauricioryotoitataguchi@gmail.com">{contact}</a></footer></body></html>'''

def resume():
    from build_resumes import build_resumes
    build_resumes(ROOT, page)


def income_gap_case(rows):
    # The public case is pinned to these two quarters of the reviewed SIDRA snapshot.
    earnings = {(row['quarter_code'], row['state_code']): row['income_real_brl'] for row in rows}
    df_2025, ma_2025 = earnings['202501', 53], earnings['202501', 21]
    df_2026, ma_2026 = earnings['202601', 53], earnings['202601', 21]
    gap_2025, gap_2026 = df_2025 - ma_2025, df_2026 - ma_2026
    return f'''<h2 id="df-ma-gap">The gap between Distrito Federal and Maranhão widened</h2>
<p>Average real monthly earnings in Distrito Federal rose from BRL {df_2025:,.0f} in Q1 2025 to BRL {df_2026:,.0f} in Q1 2026. Over the same quarters, earnings in Maranhão rose from BRL {ma_2025:,.0f} to BRL {ma_2026:,.0f}.</p>
<p>The difference between the two estimates grew by <strong>BRL {gap_2026 - gap_2025:,.0f} per month</strong>, from BRL {gap_2025:,.0f} to BRL {gap_2026:,.0f}. The earnings ratio increased from {df_2025 / ma_2025:.2f} to {df_2026 / ma_2026:.2f}. These figures describe the two federal units’ average earnings. Changes in inequality among individual workers require information about the income distribution.</p>
<p><a href="/demos/income/?edition=2026q1#df-ma-gap-title">Compare both quarters in the dashboard</a> · <a href="https://github.com/MauricioTaguchi/analise-renda-brasil/blob/5972e4d5f993527148253b3caa05b8088b765134/dashboard/power-bi/df_ma_income_gap.sql">Reproduce the difference and ratio in SQL</a></p>
'''

def cases(rows):
    last=max(r['quarter_code'] for r in rows);latest=[r for r in rows if r['quarter_code']==last];mean=sum(r['income_real_brl'] for r in latest)/len(latest)
    high=max(latest,key=lambda r:r['income_real_brl']);low=min(latest,key=lambda r:r['income_real_brl'])
    source=f'https://github.com/MauricioTaguchi/analise-renda-brasil/tree/{INCOME_COMMIT}'
    dataflow=f'https://github.com/MauricioTaguchi/data-analytics-platform/tree/{DATAFLOW_COMMIT}'
    introduction='<div class="eyebrow">SELECTED WORK / EVIDENCE AND TRADE-OFFS</div><h1>From a question<br>to a working answer.</h1><p class="lead">Compare Brazilian income and retail trends, trace a sales decision in DataFlow, or follow a market event through MarketPulse.</p>'
    cards=f'''<div class="cards"><article><span class="eyebrow">01 / DATA ANALYSIS</span><h2>Income across Brazil</h2><p>A pinned public-data snapshot, SQL questions and an interactive view of federal-unit income.</p><a class="button" href="brazil-income.html">Read income case study</a></article><article><span class="eyebrow">02 / DATA QUALITY</span><h2>DataFlow</h2><p>Which sales channel leads once a duplicate order is counted only once? Inspect five sample rows and replay the decision.</p><a class="button" href="dataflow.html">Read DataFlow case study</a></article>
<article><span class="eyebrow">03 / RETAIL ANALYSIS</span><h2>Revenue and volume in Brazil</h2><p>Compare sales revenue and volume by retail activity using Brazil’s official Monthly Survey of Trade.</p><div class="actions"><a class="button" href="brazil-retail.html">Read retail analysis</a><a href="varejo-brasil.html" lang="pt-BR" hreflang="pt-BR">Ler em português</a></div></article><article><span class="eyebrow">04 / DATA ENGINEERING</span><h2>MarketPulse</h2><p>Follow a BTC/USDT price update from exchange data to the dashboard. Replay twelve synthetic one-minute samples and inspect ingestion delay.</p><a class="button" href="marketpulse.html">Read MarketPulse case study</a></article></div><section class="note"><h2>Evaluate the work directly.</h2><p>Open the income dashboard without installing anything, inspect the SQL lab, or read the source and its stated limits.</p><div class="actions"><a href="/demos/income/">Open income dashboard</a><a href="downloads/income-analysis-lab.zip" download>Download SQL lab</a><a href="/resume/">Resume and contact</a></div></section>'''
    write(PUBLIC/'case-studies/index.html',page('Case studies','Analytical and engineering case studies with reproducible sources and explicit limits.',introduction+cards,'case-studies/'))
    body=f'''<div class="eyebrow">CASE STUDY 01 / PYTHON · SQL · BI</div><h1>Income across Brazil.<br><span>Compare earnings across states and quarters.</span></h1><p class="lead">Explore Brazil’s 26 states and the Federal District: 27 federal units. The dashboard’s simple average is not the official national estimate.</p><div class="actions"><a class="button" href="/demos/income/?edition=2026q1">Open interactive dashboard</a><a class="button secondary" href="downloads/income-analysis-lab.zip" download>Download SQL lab</a></div><div class="facts"><div><strong>540</strong><span>state-quarter observations</span></div><div><strong>27</strong><span>federal units per quarter</span></div><div><strong>20</strong><span>quarters in this snapshot</span></div></div><h2>The question</h2><p>How do average real monthly earnings vary across Brazil’s federal units? How did earnings change compared with the same quarter a year earlier? The intended reader is an analyst comparing places and periods, not estimating an individual’s salary.</p><h2>My contribution</h2><p>This personal project combines extraction from IBGE SIDRA, a normalized dataset, coverage checks, a dashboard and an executive summary. This case study adds explicit SQL questions and a browser-based view so the analytical choices can be inspected before running the project.</p><h2>Data and analytical decisions</h2><p>The source is SIDRA table 6472, variable 5933. The grain is one federal unit per quarter. The committed extract is dated <strong>15 August 2026</strong> and spans Q2 2021–Q1 2026. This is a fixed historical snapshot, not a live feed or a claim to the latest available release.</p><p>State values must not be summed. The dashboard’s multi-state value is an <strong>unweighted mean of the selected federal units</strong>; it is not the official population-weighted national estimate. Year-over-year comparisons join the same quarter in the prior year rather than assuming four preceding rows always exist.</p><h2>What this snapshot shows</h2><p>For Q1 2026, the simple mean across all 27 federal units is <strong>BRL {mean:,.2f}</strong>. {html.escape(high['state'])} has the highest value (BRL {high['income_real_brl']:,.2f}) and {html.escape(low['state'])} the lowest (BRL {low['income_real_brl']:,.2f}). These are descriptive observations from this snapshot, not causal explanations.</p>{income_gap_case(rows)}<h2>How to inspect the result</h2><ol><li>Open the dashboard and select a quarter, region or state.</li><li>Read the scope and comparison coverage alongside the metrics.</li><li>Inspect the ranking and time series, then export the displayed rows.</li><li>Run the SQL lab to reproduce coverage, ranking, regional means and exact year-over-year joins.</li></ol><h2 id="power-bi-validation">Power BI Desktop validation</h2><p>The report was refreshed in Power BI Desktop 2.159.1231.0 on 4 November 2026. All 15 DAX checks passed. In Q1 2026 the Southeast slicer returned four federal units and a mean of BRL 3,971.50. With all regions selected in Q2 2021, the year-over-year card was blank because the snapshot has no prior-year observation for that quarter.</p><p><a href="downloads/BrazilIncome_Validado.pbix" download>Download the verified Power BI report</a> · <a href="downloads/BrazilIncome_15_testes.png">View the 15 DAX results</a> · <a href="downloads/BrazilIncome_Q1_2026.png">View the report with Q1 2026 selected</a></p><p>The SQL lab ZIP includes the editable Power BI project, the DAX query and the same verified report and screenshots.</p><h2>Limitations</h2><p>No population weights, confidence intervals or causal model are supplied in this snapshot. Regional means describe their member states equally. Revisions to the underlying statistical series may change historical values. The data does not establish a company’s hiring outcomes or individual earnings.</p><h2>Source and reproducibility</h2><p><a href="{source}">Pinned source repository</a> · <a href="{source}/docs/EXECUTIVE_SUMMARY.md">Original executive summary</a> · <a href="data/income.csv" download>Exact CSV snapshot</a></p><p class="small">Source commit: {INCOME_COMMIT}. Snapshot SHA-256: {hashlib.sha256(SOURCE.read_bytes()).hexdigest()}.</p>'''
    body = body.replace('</a></div><div class="facts">', '</a>'+f'<a class="button secondary" href="{source}">View source code</a></div><p class="small">Stack: Python for extraction, SQL for comparisons, and Power BI with DAX for report validation.</p><div class="facts">')
    write(PUBLIC/'case-studies/brazil-income.html',page('Brazil income analysis','A reproducible case study of quarterly income data, its grain, SQL queries and interpretation.',body,'case-studies/brazil-income.html',social_image='images/brazil-income-featured.png',social_image_alt='BrazilIncome: real income charts across Brazil, with Q1 2026 selected in the historical IBGE SIDRA snapshot.'))
    body=f'''<div class="eyebrow">DATAFLOW / SALES ANALYSIS</div>
<h1>Which sales channel<br><span>actually leads?</span></h1>
<p class="lead">In a five-row sample, Retail appears to lead until you find a R$899.90 chair order recorded twice. Count it once and Online leads by R$498.10 on orders with a recorded amount.</p><div class="actions"><a class="button" href="/demos/dataflow/?case=sales-replay">Replay the sales case</a><a class="button secondary" href="{dataflow}">Inspect the source</a></div><p class="small">This sales case uses synthetic orders. Reload to restore the original five rows.</p>
<h2>What counts as a second sale?</h2>
<p>Both chair rows have the same order ID and match in every field. Two monitor orders also share a customer, date and amount, but carry distinct IDs. Both purchases belong in the total. A fourth order has no amount, so the lead applies only to the recorded sales.</p>
<h2>My contribution</h2>
<p>I built DataFlow to make a change like this inspectable. You can preview which rows a transformation removes, apply it and return to an earlier revision. In the backend, each published revision records the change so the chart can be traced back to its input.</p>
<h2>When did DuckDB help?</h2>
<p>A chart needed two columns from a 34-column Parquet file. I compared reading the whole file into Pandas with querying just those columns in DuckDB and checked that both returned the same result.</p>
<div class="table-wrap"><table><caption>Median query time after warm-up on the synthetic reference workload</caption><thead><tr><th scope="col">Rows</th><th scope="col">Pandas</th><th scope="col">DuckDB</th></tr></thead><tbody><tr><th scope="row">10,000</th><td>11.9 ms</td><td>13.8 ms</td></tr><tr><th scope="row">100,000</th><td>99.9 ms</td><td>25.9 ms</td></tr></tbody></table></div>
<p>Pandas was quicker on the smaller input. Reading only the necessary columns paid off at 100,000 rows in this run. I would remeasure with the expected file width, row count and workload before choosing an engine for a new deployment. <a href="{dataflow}/docs/BENCHMARKS.md#initial-reference-observation">Benchmark method and measurements</a></p>
<h2>Decisions worth inspecting</h2><div class="table-wrap"><table><thead><tr><th>Problem</th><th>Design choice</th><th>Evidence in the repository</th></tr></thead><tbody><tr><td>A stale transformation finishes late</td><td>Expected revisions and conditional publication</td><td><a href="{dataflow}/backend/tests/test_dataset_concurrency.py">Concurrency tests</a></td></tr><tr><td>An undo response is lost</td><td>Idempotency keys and durable operation receipts</td><td><a href="{dataflow}/backend/tests/test_dataset_audit_receipts.py">Receipt tests</a></td></tr><tr><td>A broker or worker fails</td><td>Transactional outbox, leases and a recovery scheduler</td><td><a href="{dataflow}/backend/tests/test_outbox_recovery.py">Recovery tests</a></td></tr><tr><td>Historical bytes are damaged</td><td>Snapshot digests checked before restoration</td><td><a href="{dataflow}/backend/tests/test_snapshot_integrity.py">Integrity tests</a></td></tr></tbody></table></div><h2>A short evaluation journey</h2><ol><li>Open the isolated demo and dismiss or follow the guided tour.</li><li>Inspect the sample dataset and its missing or duplicated values.</li><li>Preview a transformation before applying it.</li><li>Inspect the resulting history and undo the demo change.</li><li>Reload to confirm that the frontend demo does not persist dataset edits.</li></ol><h2>What the result demonstrates</h2><p>The browser demo demonstrates the workspace and local user journey. The repository exposes the backend’s contracts and test procedures. Neither a frontend demo nor a list of test files establishes production reliability: live recovery requires the separate process-integration suite and disposable database/broker services.</p><h2>Trade-offs and next engineering work</h2><p>Local versioned files make development reproducible, but horizontally scaled production requires a shared runtime storage design. The project documents additional work for high availability, telemetry, formal operating objectives and independent security review. No customer adoption, measured business savings or production service guarantee is claimed here.</p><h2>Continue the investigation</h2><p><a href="{dataflow}/docs/ARCHITECTURE.md">Architecture</a> · <a href="{dataflow}/docs/LIMITATIONS.md">Known limitations</a> · <a href="{dataflow}/docs/PROCESSING_RECOVERY.md">Recovery procedure</a> · <a href="/blog/data-revisions.html">The small revision tutorial</a> · <a href="/case-studies/brazil-retail.html">Read the public-data retail analysis</a></p><p class="small">Demo source: {DATAFLOW_COMMIT}. Hosting adds an isolated demonstration boundary; it does not change the main project repository.</p>'''
    controls=f'''<h2>Data correctness and visible limits</h2><p>Scatter charts preserve numeric X/Y pairs, including repeated X values, and identify omitted rows. Pie charts accept additive sums or counts and retain the full total when grouping categories. Means, minima and maxima use bars, lines or a KPI; category averages are not added into a pie total. The workspace shows the metric, source unit, contributing rows and omissions. Chart limits and preview exports are labelled explicitly; CSV export preserves quoted text, commas and line breaks.</p><p>The backend adds bounded dataset previews and reports tied to a recorded dataset revision. Those server controls require the full platform and are not exercised by the hosted sample.</p><p><a href="{dataflow}/docs/CHART_METRICS.md">Metric definitions and denominators</a> · <a href="{dataflow}/backend/tests/test_chart_integrity.py">Chart integrity checks</a> · <a href="{dataflow}/backend/tests/test_dataset_preview_limits.py">Preview resource checks</a> · <a href="{dataflow}/backend/tests/test_report_inputs.py">Report input checks</a> · <a href="{dataflow}/frontend/src/data-utils.test.ts">CSV round-trip checks</a></p><h2>Chart values beyond the image</h2><p>Bar, line, pie, scatter and histogram charts provide an expandable table with the same displayed values. Open View chart values with the keyboard to inspect precise numbers, missing-value markers, grouped pie categories and repeated scatter pairs. These tables follow the chart’s visible limits; they are separate from the dataset preview.</p><p>The implementation includes semantic captions and row/column headers. Automated checks cover keyboard disclosure and narrow-layout behavior. Human screen-reader evaluation and physical-device validation remain pending.</p><p><a href="{dataflow}/frontend/e2e/chart-accessibility.spec.ts">Chart accessibility checks</a> · <a href="{dataflow}/docs/LIVE_ACCEPTANCE.md">Live deployment and human-validation checklist</a></p><h2>A reproducible decision</h2><p>After the duplicate is removed, the known total is R$2,297.90 across three priced orders. The mean is R$765.97. The fourth order stays in the dataset with its amount missing. The executable replay checks the transformation and channel totals in Pandas and DuckDB.</p><p><a href="{dataflow}/docs/SALES_REPLAY_CASE.md">Before/after case, five-minute review and proposed pilot</a> · <a href="{dataflow}/backend/app/operations/sales_case.py">Executable replay</a> · <a href="{dataflow}/backend/tests/test_sales_case.py">Replay regression checks</a></p><p>The pilot is proposed, not completed. No real-user feedback, customer savings or independent professional approval is claimed.</p>'''
    body=body.replace('<h2>A short evaluation journey</h2>',controls+'<h2>A short evaluation journey</h2>')
    body=body.replace('additional work for high availability, telemetry, formal operating objectives and independent security review.','additional work for high availability, operational alert routing, formal service objectives and independent security review.')
    body = body.replace('<h2>What counts', '<p class="small">Stack: Python, Pandas, DuckDB and Parquet for dataset processing, with a React workspace for charts and transformations.</p><h2>What counts')
    write(PUBLIC/'case-studies/dataflow.html',page('DataFlow case study','Replay a five-row sales decision and see how a R$899.90 duplicate changes the leading channel. Explore the engineering and its measurements.',body,'case-studies/dataflow.html',social_image='images/dataflow-featured.png',social_image_alt='DataFlow: the dashboard builder and a chart from the isolated demonstration using synthetic sample data.'))


def package_income_lab():
    lab=ROOT/'content/hiring/income-lab'
    shutil.copyfile(SOURCE,lab/'income.csv')
    target=PUBLIC/'case-studies/downloads/income-analysis-lab.zip';target.parent.mkdir(parents=True,exist_ok=True)
    for name in ('BrazilIncome_Validado.pbix', 'BrazilIncome_15_testes.png', 'BrazilIncome_Q1_2026.png'):
        shutil.copyfile(lab/'power-bi'/name, target.parent/name)
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(lab.rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix!='.pyc':
                info=zipfile.ZipInfo(path.relative_to(lab).as_posix(),(2026,11,3,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
                archive.writestr(info,path.read_bytes())

def retail_pages():
    paths = {'en': 'case-studies/brazil-retail.html', 'pt-BR': 'case-studies/varejo-brasil.html'}
    titles = {'en': 'Revenue and sales volume in Brazilian retail',
              'pt-BR': 'Receita e volume de vendas no varejo brasileiro'}
    descriptions = {
        'en': 'Explore eight retail activities in 2025 and see when revenue rose while sales volume fell in books and stationery, using official IBGE data.',
        'pt-BR': 'Compare oito atividades do varejo em 2025 e veja em quais meses a receita de livros e papelaria subiu enquanto o volume caiu, segundo o IBGE.',
    }
    names = {'en': 'English', 'pt-BR': 'Português'}
    for language, path in paths.items():
        links = []
        for code, name in names.items():
            current = ' aria-current="page"' if code == language else ''
            links.append(f'<a href="/{paths[code]}" lang="{code}" hreflang="{code}"{current}>{name}</a>')
        links.append('<a href="/case-studies/brazil-retail.html?lang=ja" lang="ja" hreflang="ja">日本語</a>')
        label = 'Idioma' if language == 'pt-BR' else 'Language'
        switch = f'<nav class="retail-languages" aria-label="{label}">{" ".join(links)}</nav>'
        report = retail_body(PUBLIC/'case-studies/data/ibge-retail-2025.csv', language)
        source_label = 'Ver código-fonte' if language == 'pt-BR' else 'View source code'
        source_link = f'<a class="button secondary" href="https://github.com/MauricioTaguchi/data-analytics-platform">{source_label}</a>'
        report = report.replace('DataFlow</a></div>', f'DataFlow</a>{source_link}</div>', 1)
        write(PUBLIC/path, page(titles[language], descriptions[language], switch + report, path,
                                language=language, alternate_pages=paths,
                                extra_css='<link rel="stylesheet" href="/case-studies/retail.css">'))


def main():
    rows=load_income();resume();cases(rows)
    retail_pages()
    write(PUBLIC/'demos/income/data.js','window.INCOME_DATA='+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+';\n')
    # Keep the case study, SQL lab and Desktop report pinned to the reviewed Q1 release.
    revised = load_income(PUBLIC / 'case-studies/data/income-2026q3.csv')
    if sorted({row['quarter_code'] for row in revised}) != [
        f'{year}{quarter:02d}' for year in range(2021, 2027) for quarter in range(1, 5)
        if 202104 <= year*100 + quarter <= 202603
    ]:
        raise ValueError('The December extract must span 2021Q4 through 2026Q3')
    write(PUBLIC/'demos/income/revised.js', 'window.INCOME_REVISED=' +
          json.dumps(revised, ensure_ascii=False, separators=(',', ':')) + ';\n')
    package_income_lab()
    print('Built English résumé, three case studies and the pinned income data payload.')
if __name__=='__main__':main()
