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
DATAFLOW_COMMIT='ed5979f6ca32a0151d924113ecb71262d1fef87c'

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
    test_files = f'https://github.com/MauricioTaguchi/data-analytics-platform/blob/{DATAFLOW_COMMIT}/backend/tests'
    def q1_gap(snapshot):
        values = {r['state_code']: r['income_real_brl'] for r in snapshot if r['quarter_code'] == '202601'}
        return values[53] - values[21]
    archive_gap = q1_gap(rows)
    revised_gap = q1_gap(load_income(SOURCE.with_name('income-2026q3.csv')))
    introduction='<div class="eyebrow">DATA ANALYSIS AND ENGINEERING</div><h1>Case studies</h1><p class="lead">I used public IBGE data to study earnings and retail sales in Brazil. In DataFlow and MarketPulse, you can reproduce a duplicate sale and a delayed price update with sample data.</p>'
    cards=f'''<div class="cards"><article><span class="eyebrow">01 / DATA ANALYSIS</span><h2>Income across Brazil</h2><p>In the August 2026 IBGE data, the earnings gap between Distrito Federal and Maranhão widened by BRL 863 per month in one year. I used SQL and Power BI to check the change.</p><a class="button" href="brazil-income.html">Read income case study</a></article><article><span class="eyebrow">02 / DATA QUALITY</span><h2>DataFlow</h2><p>A chair order appeared twice in a five-row sales report. Removing the duplicate put online sales ahead of store sales.</p><a class="button" href="dataflow.html">Read DataFlow case study</a></article>
<article><span class="eyebrow">03 / RETAIL ANALYSIS</span><h2>Revenue and volume in Brazil</h2><p>In 2025, revenue from books, newspapers, magazines and stationery rose 4.8% while sales volume fell 0.9%. I checked the same two measures across eight retail sectors.</p><div class="actions"><a class="button" href="brazil-retail.html">Read retail analysis</a><a href="varejo-brasil.html" lang="pt-BR" hreflang="pt-BR">Ler em português</a></div></article><article><span class="eyebrow">04 / DATA ENGINEERING</span><h2>MarketPulse</h2><p>The browser replays 12 minutes of simulated BTC/USDT prices. Watch the delay jump from 125 to 890 milliseconds in a single minute.</p><a class="button" href="marketpulse.html">Read MarketPulse case study</a></article></div><section class="note"><h2>Which income series should I use?</h2><p>The dashboard opens the revised December 2026 data. The SQL lab reproduces the August 2026 figures in the Power BI report.</p><div class="actions"><a href="/demos/income/">Open income dashboard</a><a href="downloads/income-analysis-lab.zip" download>Download SQL lab</a><a href="/resume/">Resume and contact</a></div></section>'''
    write(PUBLIC/'case-studies/index.html',page('Case studies','Brazilian earnings and retail data from IBGE, plus two examples of how to spot a duplicate order or a delayed price update.',introduction+cards,'case-studies/'))
    body=f'''<div class="eyebrow">CASE STUDY 01 / PYTHON · SQL · BI</div><h1>Average earnings<br><span>across Brazil</span></h1><p class="lead">For this study I compared average real monthly earnings across all 26 states and the Federal District. The Power BI report and SQL queries use the same August 2026 download from IBGE.</p>
<p>The dashboard below uses the August data. <a href="/demos/income/?quarter=202601">View Q1 2026 in the revised December series</a> to check which figures changed.</p>
<div class="actions"><a class="button" href="/demos/income/?edition=2026q1">Open interactive dashboard</a><a class="button secondary" href="downloads/income-analysis-lab.zip" download>Download SQL lab</a></div><div class="facts"><div><strong>{len(rows)}</strong><span>observations in total</span></div><div><strong>27</strong><span>federal units per quarter</span></div><div><strong>20</strong><span>quarters in this snapshot</span></div></div><h2>Year-over-year comparison</h2><p>How much did average real monthly earnings change in each federal unit compared with the same quarter a year earlier?</p><h2>How I checked the data</h2><p>I downloaded the quarterly figures from IBGE and checked that each period had exactly one record for each of the 27 federal units. I then compared the SQL results with the measures in Power BI.</p><h2>Which figures I compared</h2><p>I used variable 5933 from SIDRA table 6472. Each row covers one state or the Federal District in one quarter. The file I downloaded on <strong>15 August 2026</strong> runs from Q2 2021 through Q1 2026.</p><p>When you select several states, the dashboard gives <strong>each one the same weight</strong>. The official national estimate accounts for population size. In SQL, I matched each state and quarter to the same quarter a year earlier. That keeps the dates aligned even if a row is missing.</p><h2>Earnings in Q1 2026</h2><p>For Q1 2026, the simple mean across all 27 federal units is <strong>BRL {mean:,.2f}</strong>. {html.escape(high['state'])} has the highest value (BRL {high['income_real_brl']:,.2f}) and {html.escape(low['state'])} the lowest (BRL {low['income_real_brl']:,.2f}). These are descriptive observations from this snapshot, not causal explanations.</p>{income_gap_case(rows)}
<section class="note"><h2>Why did the figure change for the same quarter?</h2>
<p>For Q1 2026, the August download puts the gap at <strong>BRL {archive_gap:,.0f}</strong>. In the IBGE data I downloaded on 15 December 2026, the gap for that same quarter is <strong>BRL {revised_gap:,.0f}</strong>. I use one release at a time when calculating annual changes.</p>
<p><a href="https://github.com/MauricioTaguchi/analise-renda-brasil/blob/main/docs/ARCHITECTURE.md#source-revisions">Compare the two IBGE downloads</a></p></section>
<h2>How to inspect the result</h2><ol><li>Open the dashboard and select a quarter, region or state.</li><li>Check how many states have data for both quarters.</li><li>Inspect the ranking and time series, then export the displayed rows.</li><li>Run the SQL lab to reproduce coverage, ranking, regional means and exact year-over-year joins.</li></ol><h2 id="power-bi-validation">Power BI Desktop validation</h2><p>The report was refreshed in Power BI Desktop 2.159.1231.0 on 4 November 2026. All 15 DAX checks passed. In Q1 2026 the Southeast slicer returned four federal units and a mean of BRL 3,971.50. With all regions selected in Q2 2021, the year-over-year card was blank because the snapshot has no prior-year observation for that quarter.</p><p><a href="downloads/BrazilIncome_Validado.pbix" download>Download the verified Power BI report</a> · <a href="downloads/BrazilIncome_15_testes.png">View the 15 DAX results</a> · <a href="downloads/BrazilIncome_Q1_2026.png">View the report with Q1 2026 selected</a></p><p>The SQL lab ZIP includes the editable Power BI project, the DAX query and the same verified report and screenshots.</p><h2>Limitations</h2><p>The regional means give equal weight to each state. These averages cannot tell us how much an individual worker earned or what caused the gap. This extract has no confidence intervals, so I cannot assess the statistical significance of the change. IBGE may revise earlier figures.</p><h2>Source and reproducibility</h2><p><a href="{source}">Pinned source repository</a> · <a href="{source}/docs/EXECUTIVE_SUMMARY.md">Original executive summary</a> · <a href="data/income.csv" download>Exact CSV snapshot</a></p><p class="small">Source commit: {INCOME_COMMIT}. Snapshot SHA-256: {hashlib.sha256(SOURCE.read_bytes()).hexdigest()}.</p>'''
    body = body.replace('</a></div><div class="facts">', '</a>'+f'<a class="button secondary" href="{source}">View source code</a></div><p class="small">Stack: Python for extraction, SQL for comparisons, and Power BI with DAX for report validation.</p><div class="facts">')
    write(PUBLIC/'case-studies/brazil-income.html',page('Brazil income analysis','Compare average earnings across Brazil and check how revisions to the IBGE series changed the figures for Q1 2026.',body,'case-studies/brazil-income.html',social_image='images/brazil-income-featured.png',social_image_alt='BrazilIncome: real income charts across Brazil, with Q1 2026 selected in the historical IBGE SIDRA snapshot.'))
    body=f'''<div class="eyebrow">DATAFLOW / SALES ANALYSIS</div>
<h1>Which sales channel<br><span>actually leads?</span></h1>
<p class="lead">Retail led until I checked order 100002. The same R$899.90 chair appeared twice. Counting it once put Online ahead by R$498.10 on the orders with recorded amounts.</p><div class="actions"><a class="button" href="/demos/dataflow/?case=sales-replay">Replay the sales case</a><a class="button secondary" href="{dataflow}">Inspect the source</a></div><p class="small">This sales case uses synthetic orders. Reload to restore the original five rows.</p>
<h2>Why I kept both monitor orders</h2>
<p>Each row in this sample represents one order. Every field matched in the two copies of <code>100002</code>. Another customer bought two monitors for R$699.00 each on the same day, under separate orders <code>100003</code> and <code>100005</code>.</p>
<p>If I had matched on customer, date and amount alone, I would have discarded a valid order. Online sales would have fallen from R$1,398.00 to R$699.00, putting Retail back on top at R$899.90.</p>
<p>I kept the keyboard order <code>100004</code> for review. Its amount was blank, so I left it out of the sum and the average.</p>
<p>The three orders with amounts total R$2,297.90 and average R$765.97. The replay checks the channel totals in both Pandas and DuckDB.</p><p><a href="{dataflow}/docs/SALES_REPLAY_CASE.md">Before/after case, five-minute review and proposed pilot</a> · <a href="{dataflow}/backend/app/operations/sales_case.py">Executable replay</a> · <a href="{dataflow}/backend/tests/test_sales_case.py">Replay regression checks</a></p>
<h2>Previewing a change before applying it</h2>
<p>I added a preview so I could check which row DataFlow would remove. After applying the change, I can undo it and compare the channel totals again. The full application records which version of the data each chart uses.</p>
<section class="note"><h2>What if two invoices have the same amount?</h2>
<p>I used the invoice ID to tell two R$240.00 payments apart. Another deposit had no reference, so I flagged it for review. <a href="/demos/reconciliation/?lang=en">Check all nine payment cases</a>.</p></section>
<h2>How long did each query take?</h2>
<p>To plot sales by region, I needed two of the 34 columns in a Parquet file. I read the entire file with Pandas and queried just those two columns with DuckDB. I checked that both returned the same totals.</p>
<div class="table-wrap"><table><caption>First test · Median query time after warm-up, synthetic data</caption><thead><tr><th scope="col">Rows</th><th scope="col">Pandas · 34 columns</th><th scope="col">DuckDB · 2 columns</th></tr></thead><tbody><tr><th scope="row">10,000</th><td>11.9 ms</td><td>13.8 ms</td></tr><tr><th scope="row">100,000</th><td>99.9 ms</td><td>25.9 ms</td></tr></tbody></table></div>
<p>Pandas finished first at 10,000 rows and DuckDB at 100,000. I changed both the engine and the number of columns read, so I can’t tell how much of the difference came from each change. <a href="{dataflow}/docs/BENCHMARKS.md#initial-reference-observation">See the method and timings</a>.</p>
<h2>What changes when Pandas reads only two columns?</h2>
<p>I ran a separate test with three strategies. For each file size, I rotated the order and timed each strategy 21 times after warm-up, seven times in each of three processes. All three returned identical JSON. Compare times within each table.</p>
<div class="table-wrap"><table>
<caption>Separate test · Median of 21 runs per strategy and file size</caption>
<thead><tr><th scope="col">Rows</th><th scope="col">Pandas · 34 columns</th><th scope="col">Pandas · 2 columns</th><th scope="col">DuckDB · 2 columns</th></tr></thead>
<tbody>
<tr><th scope="row">10,000</th><td>9.744 ms</td><td>4.141 ms</td><td>11.285 ms</td></tr>
<tr><th scope="row">100,000</th><td>75.868 ms</td><td>27.088 ms</td><td>18.205 ms</td></tr>
</tbody></table></div>
<p>At 100,000 rows, reading only two columns cut the Pandas median from 75.868 to 27.088 ms. With those two columns, DuckDB finished first at 100,000 rows and Pandas at 10,000.</p>
<p><a href="/case-studies/downloads/dataflow-control.zip" download>Download the second test and results (ZIP)</a></p>
<h2 id="job-recovery">What happens if a job fails?</h2>
<table class="recovery-tests" aria-labelledby="job-recovery">
<thead><tr><th scope="col">Problem</th><th scope="col">How DataFlow handles it</th></tr></thead>
<tbody>
<tr><th scope="row">A stale transformation finishes late</th>
<td><span>Expected revisions and conditional publication</span>
<span><a href="{test_files}/test_dataset_concurrency.py">Concurrency tests</a></span></td></tr>
<tr><th scope="row">An undo response is lost</th>
<td><span>Idempotency keys and durable operation receipts</span>
<span><a href="{test_files}/test_dataset_audit_receipts.py">Receipt tests</a></span></td></tr>
<tr><th scope="row">A broker or worker fails</th>
<td><span>Transactional outbox, leases and a recovery scheduler</span>
<span><a href="{test_files}/test_outbox_recovery.py">Recovery tests</a></span></td></tr>
<tr><th scope="row">Historical bytes are damaged</th>
<td><span>Snapshot digests checked before restoration</span>
<span><a href="{test_files}/test_snapshot_integrity.py">Integrity tests</a></span></td></tr>
</tbody></table>
<h2>Try the correction</h2>
<ol><li>Open the sales demo and find both rows for order 100002.</li><li>Remove the duplicate. Four rows should remain, including the two monitor orders.</li><li>Undo the change and check that Retail leads again.</li></ol>
<h2>Scope of the demo</h2>
<p>The browser demo uses simulated orders. You can check the totals before and after the correction. To test recovery after a server failure, you need the full application, a database and a message broker.</p>
<p>Before running several instances, I would replace local storage with shared storage and test recovery under load. The deployment checklist also covers alerts, service objectives and an independent security review.</p>
<h2>Documentation and related examples</h2><p><a href="{dataflow}/docs/ARCHITECTURE.md">Architecture</a> · <a href="{dataflow}/docs/LIMITATIONS.md">Known limitations</a> · <a href="{dataflow}/docs/PROCESSING_RECOVERY.md">Recovery procedure</a> · <a href="/blog/data-revisions.html">The small revision tutorial</a> · <a href="/case-studies/brazil-retail.html">Read the public-data retail analysis</a></p><p class="small">Demo source commit {DATAFLOW_COMMIT}</p>'''
    controls=f'''<h2>Which rows reach the chart?</h2><p>Scatter charts preserve numeric X/Y pairs, including repeated X values, and identify omitted rows. Pie charts accept additive sums or counts and retain the full total when grouping categories. Means, minima and maxima use bars, lines or a KPI; category averages are not added into a pie total. The workspace shows the metric, source unit, contributing rows and omissions. Chart limits and preview exports are labelled explicitly; CSV export preserves quoted text, commas and line breaks.</p><p>The backend adds bounded dataset previews and reports tied to a recorded dataset revision. Those server controls require the full platform and are not exercised by the hosted sample.</p><p><a href="{dataflow}/docs/CHART_METRICS.md">Metric definitions and denominators</a> · <a href="{dataflow}/backend/tests/test_chart_integrity.py">Chart integrity checks</a> · <a href="{dataflow}/backend/tests/test_dataset_preview_limits.py">Preview resource checks</a> · <a href="{dataflow}/backend/tests/test_report_inputs.py">Report input checks</a> · <a href="{dataflow}/frontend/src/data-utils.test.ts">CSV round-trip checks</a></p><h2>Checking the numbers in a chart</h2><p>Bar, line, pie, scatter and histogram charts provide an expandable table with the same displayed values. Open View chart values with the keyboard to inspect precise numbers, missing-value markers, grouped pie categories and repeated scatter pairs. These tables follow the chart’s visible limits; they are separate from the dataset preview.</p><p>The implementation includes semantic captions and row/column headers. Automated checks cover keyboard disclosure and narrow-layout behavior. Human screen-reader evaluation and physical-device validation remain pending.</p><p><a href="{dataflow}/frontend/e2e/chart-accessibility.spec.ts">Chart accessibility checks</a> · <a href="{dataflow}/docs/LIVE_ACCEPTANCE.md">Live deployment and human-validation checklist</a></p>'''
    body=body.replace('<h2>Try the correction</h2>',controls+'<h2>Try the correction</h2>')
    body = body.replace('<h2>Why I kept', '<p class="small">Stack: Python, Pandas, DuckDB and Parquet for dataset processing, with a React workspace for charts and transformations.</p><h2>Why I kept')
    write(PUBLIC/'case-studies/dataflow.html',page('DataFlow case study','Trace five records through DataFlow to see why I removed a repeated chair sale and kept two identical-looking monitor purchases.',body,'case-studies/dataflow.html',social_image='images/dataflow-featured.png',social_image_alt='DataFlow: the dashboard builder and a chart from the isolated demonstration using synthetic sample data.'))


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
