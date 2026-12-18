"""Verify recruiter entry points, snapshot filters and the isolated DataFlow demo."""
from __future__ import annotations
import argparse,csv,io,json,os,re,tempfile
from calendar import month_name
from decimal import Decimal
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
from check_project_journeys import check_project_journeys
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

FIPE_BULLETIN = 'https://downloads.fipe.org.br/publicacoes/boletim-salariometro-202407.pdf#page=20'

PT_MONTHS = ('janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto',
             'setembro', 'outubro', 'novembro', 'dezembro')


def check_monthly_retail(page, language):
    portuguese = language == 'pt-BR'
    figure = page.locator('figure[aria-labelledby="retail-monthly-title"]')
    expect(figure).to_have_accessible_name(re.compile(r'\S'))
    expect(figure.get_by_role('img')).to_be_visible()
    summary = figure.locator('summary')
    expect(summary).to_have_accessible_name(re.compile('12'))
    summary.focus()
    summary.press('Enter')
    table = figure.get_by_role('table')
    expect(table).to_have_accessible_name(re.compile(r'\S'))
    expect(table).to_be_visible()
    rows = table.locator('tbody tr')
    expect(rows).to_have_count(12)
    with page.expect_download() as download:
        figure.get_by_role('link', name=re.compile('CSV')).click()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / 'monthly.csv'
        assert download.value.suggested_filename == 'ibge-books-monthly-2025.csv'
        download.value.save_as(path)
        assert path.read_bytes() == (ROOT / 'public/case-studies/data' / download.value.suggested_filename).read_bytes()
        with path.open(encoding='utf-8-sig', newline='') as source:
            observations = list(csv.DictReader(source))
    assert [item['month'] for item in observations] == [f'2025-{n:02d}' for n in range(1, 13)]
    for number, item in enumerate(observations, start=1):
        row = rows.nth(number - 1)
        month = PT_MONTHS[number - 1] if portuguese else month_name[number]
        expect(row.get_by_role('rowheader')).to_have_text(month, ignore_case=True)
        revenue = Decimal(item['nominal_revenue_change_pct'])
        volume = Decimal(item['sales_volume_change_pct'])
        values = [f'{value:+.1f}%'.replace('-', '−') for value in (revenue, volume)]
        if portuguese:
            values = [value.replace('.', ',') for value in values]
        yes, no = ('Sim', 'Não') if portuguese else ('Yes', 'No')
        expect(row.get_by_role('cell')).to_have_text([*values, yes if revenue > 0 > volume else no])
    # Check rendered SVG coordinates: a CSS transform can move a series while its data and table stay correct.
    plot = figure.locator('.monthly-chart').evaluate("""chart => {
        const svg = chart.querySelector('svg');
        const bounds = svg.getBoundingClientRect();
        const ticks = [...chart.querySelectorAll('.monthly-y span')].map(tick => ({
            value: parseFloat(tick.textContent.replace('−', '-')), y: tick.getBoundingClientRect().top + tick.offsetHeight / 2
        }));
        const values = {};
        for (const key of ['revenue', 'volume']) {
            const line = svg.querySelector('polyline.monthly-' + key);
            values[key] = [...line.points].map(p => {
                const rendered = p.matrixTransform(line.getScreenCTM());
                return [rendered.x, rendered.y];
            });
        }
        return {left: bounds.left, width: bounds.width, ticks, values};
    }""")
    low, high = min(plot['ticks'], key=lambda t: t['value']), max(plot['ticks'], key=lambda t: t['value'])
    for key, field in [('revenue', 'nominal_revenue_change_pct'), ('volume', 'sales_volume_change_pct')]:
        for index, (item, (x, y)) in enumerate(zip(observations, plot['values'][key], strict=True)):
            expected_x = plot['left'] + (index + 0.5) * plot['width'] / 12
            fraction = (float(item[field]) - low['value']) / (high['value'] - low['value'])
            expected_y = low['y'] + fraction * (high['y'] - low['y'])
            assert abs(x - expected_x) <= 2 and abs(y - expected_y) <= 2, (item['month'], key, x, y)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    summary.press('Enter')

def check_home_to_retail_demo(page, base, language, sectors, evidence, width):
    portuguese = language == 'pt-BR'
    report = 'varejo-brasil.html' if portuguese else 'brazil-retail.html'
    home_language = 'pt' if portuguese else 'en'
    demo = '/demos/dataflow/?case=brazil-retail&lang=' + home_language
    heading = ('Em qual atividade a receita subiu e o volume de vendas caiu?' if portuguese
               else 'Where did revenue rise as sales volume fell?')
    filter_label = ('Mostrar apenas atividades em que a receita subiu e o volume caiu' if portuguese
                    else 'Show only sectors with rising revenue and falling volume')
    caption = 'Variação anual por atividade do varejo' if portuguese else 'Annual change by retail activity'

    page.goto(base + '?lang=' + home_language)
    expect(page.locator('html')).to_have_attribute('lang', language)
    entry = page.locator(f'article.dataflow a[href$="case-studies/{report}?lang={home_language}"]')
    expect(entry).to_have_accessible_name(re.compile(r'\S'))
    entry.click()
    expect(page).to_have_url(base + 'case-studies/' + report + '?lang=' + home_language)
    expect(page.locator('html')).to_have_attribute('lang', language)
    case_link = page.locator(f'main a[href="{demo}"]')
    expect(case_link).to_have_accessible_name(re.compile('DataFlow'))
    case_link.click()
    expect(page).to_have_url(base.rstrip('/') + demo)
    expect(page.locator('html')).to_have_attribute('lang', language)
    frame = page.frame_locator('iframe')
    expect(frame.locator('html')).to_have_attribute('lang', language)
    expect(frame.get_by_role('heading', name=heading, exact=True)).to_be_visible()
    table = frame.get_by_role('table', name=caption, exact=True)
    rows = table.locator('tbody tr')
    expect(rows).to_have_count(8)
    units = ('%', '%', ' p.p.' if portuguese else ' pp')
    fields = ('nominal_revenue_change_pct', 'sales_volume_change_pct', 'gap_pp')
    for sector in sectors:
        row = rows.filter(has_text=sector['activity_pt'])
        values = [f"{float(sector[field]):+.1f}".replace('-', '−') for field in fields]
        if portuguese:
            values = [value.replace('.', ',') for value in values]
        expect(row.get_by_role('cell')).to_have_text([value + unit for value, unit in zip(values, units)])
    activity_filter = frame.get_by_role('checkbox', name=filter_label, exact=True)
    activity_filter.check()
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text('Livros, jornais, revistas e papelaria')
    if portuguese:
        with page.expect_download() as download:
            frame.get_by_role('button', name='Baixar CSV das oito atividades').click()
        with tempfile.TemporaryDirectory() as temp:
            exported = Path(temp) / 'atividades.csv'
            download.value.save_as(exported)
            with exported.open(encoding='utf-8-sig', newline='') as source:
                records = list(csv.DictReader(source))
        assert [item['activity_pt'] for item in records] == [item['activity_pt'] for item in sectors]
        for actual, expected in zip(records, sectors):
            assert all(Decimal(actual[key]) == Decimal(expected[key]) for key in fields)
        expect(frame.get_by_role('status').filter(has_text='pronto para baixar')).to_be_visible()
    page.screenshot(path=str(evidence / f'{width}-dataflow-retail-{language}.png'))
    activity_filter.uncheck()
    expect(rows).to_have_count(8)
    if not portuguese:
        expect(frame.get_by_label('Upload dataset file', exact=True)).to_be_disabled()
    page.locator('#case-study-link').click()
    expect(page).to_have_url(base + 'case-studies/' + report)
    expect(page.locator('html')).to_have_attribute('lang', language)


def check_payment_review(page, base, evidence, width):
    for lang, locale in [('en', 'en'), ('pt', 'pt-BR'), ('ja', 'ja')]:
        page.goto(base + '?lang=' + lang)
        expect(page.locator('.hero-heading h1')).to_have_accessible_name('Maurício Taguchi')
        quote = page.locator('.hero-project-links a[href^="mailto:"]')
        expect(quote).to_be_in_viewport()
        expect(quote).to_have_attribute('href', 'mailto:mauricioryotoitataguchi@gmail.com')
        expect(page.locator('.hero-bio a')).to_have_attribute('href', FIPE_BULLETIN)
        sample = page.locator('.hero-project-links a[href*="demos/reconciliation/"]')
        expect(sample).to_be_in_viewport()
        expect(sample).to_have_attribute('href', f'/demos/reconciliation/?lang={lang}')
        expect(page.locator('#sobre .availability')).to_be_visible()
        first_resume = page.locator('#sobre .hiring-links a[download]').first
        expect(first_resume).to_have_attribute('hreflang', 'pt-BR' if lang == 'pt' else 'en')
        project = page.locator('article.dataflow a[href*="demos/reconciliation/"]')
        expect(project).to_have_attribute('href', sample.get_attribute('href'))
        sample.click()
        expect(page).to_have_url(base + 'demos/reconciliation/?lang=' + lang)
        expect(page.locator('html')).to_have_attribute('lang', locale)
        expect(page.locator('#count')).to_have_text('2')
        expect(page.locator('#pending')).to_have_text('7')
        expect(page.locator('#sum')).to_contain_text(re.compile(r'480[.,]00'))
        cases = page.locator('#cases details')
        expect(cases).to_have_count(9)
        expect(page.locator('[data-filter="all"]')).to_have_attribute('aria-pressed', 'true')
        page.locator('[data-filter="review"]').click()
        page.reload()
        expect(cases).to_have_count(7)
        expect(page.locator('[data-filter="review"]')).to_have_attribute('aria-pressed', 'true')
        for link in page.locator('a[hreflang]').all():
            assert 'filter=review' in link.get_attribute('href')
        cases.first.locator('summary').click()
        expect(cases.first.locator('p')).to_contain_text('365')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        page.screenshot(path=str(evidence / f'{width}-payments-{lang}.png'), full_page=True)
        page.locator('[data-filter="matched"]').click()
        expect(cases.locator('summary b:first-child')).to_have_text(['INV-A', 'INV-B'])
        page.locator('[data-filter="all"]').click()
        expect(cases).to_have_count(9)
        assert 'filter=' not in page.url
        for name in ('summary.pdf', 'evidence.xlsx'):
            with page.expect_download() as download:
                page.locator(f'a[download][href="{name}"]').click()
            assert download.value.suggested_filename == name
            original = ROOT / 'docs' / 'demos' / 'reconciliation' / name
            assert download.value.path().read_bytes() == original.read_bytes()
        page.locator('#home').click()
        expect(page.locator('html')).to_have_attribute('lang', locale)


def check(base,evidence):
    evidence.mkdir(parents=True,exist_ok=True);records=[]
    with sync_playwright() as pw:
        opts={'headless':True}
        if os.environ.get('BROWSER_EXECUTABLE'):opts['executable_path']=os.environ['BROWSER_EXECUTABLE']
        browser=pw.chromium.launch(**opts)
        try:
            for width,height in [(1440,1000),(390,844)]:
                context=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce',locale='en-US',accept_downloads=True)
                page=context.new_page();page.set_default_timeout(20000);errors=[];mutations=[];api_requests=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                def protect(route):
                    if urlsplit(route.request.url).path.startswith('/api/'):
                        api_requests.append(route.request.url)
                    if route.request.method not in ('GET','HEAD','OPTIONS'):
                        mutations.append(route.request.method+' '+route.request.url);route.abort()
                    else:route.continue_()
                context.route('**/*',protect)
                try:
                    response=page.goto(base,wait_until='networkidle');assert response.status==200
                    expect(page.locator('.hero h1')).to_be_visible()
                    assert page.locator('a[href="mailto:mauricioryotoitataguchi@gmail.com"]').count()>=2
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
                    page.screenshot(path=str(evidence/f'{width}-home.png'))
                    expect(page.get_by_role('link', name='See a reconciliation example', exact=True)).to_be_in_viewport()
                    sales_entry = page.get_by_role('link', name='Check the duplicate order', exact=True)
                    expect(sales_entry).to_be_visible()
                    sales_entry.click()
                    sales = page.frame_locator('iframe').get_by_role('region', name='Which sales channel leads?')
                    expect(sales.locator('#ranking')).to_contain_text('Retail leads Online by R$401.80')
                    original_totals = ['R$1,799.80', 'R$1,398.00', 'R$3,197.80', 'R$799.45']
                    expect(sales.locator('#totals dd')).to_have_text(original_totals)
                    sales.get_by_role('button', name='Remove duplicate sale', exact=True).click()
                    expect(sales.get_by_text('Online leads Retail', exact=False)).to_contain_text('498.10')
                    expect(sales.locator('#order-rows th')).to_have_text(['100002', '100003', '100004', '100005'])
                    expect(sales.locator('#totals dd')).to_have_text(['R$899.90', 'R$1,398.00', 'R$2,297.90', 'R$765.97'])
                    expect(sales.get_by_text('4 rows', exact=False)).to_contain_text('1 missing')
                    sales.get_by_role('button', name='Undo last change', exact=True).click()
                    expect(sales.get_by_text('Retail leads Online', exact=False)).to_be_visible()
                    expect(sales.get_by_text('5 rows', exact=False)).to_be_visible()
                    expect(sales.locator('#order-rows th')).to_have_text(['100002', '100003', '100004', '100005', '100002'])
                    expect(sales.locator('#totals dd')).to_have_text(original_totals)
                    page.get_by_role('navigation', name='Demo navigation').get_by_role('link', name='Portfolio', exact=True).click()
                    for label, filename in [('Resume in Portuguese', 'mauricio-taguchi-curriculo-pt.pdf'), ('Resume in English', 'mauricio-taguchi-resume.pdf')]:
                        link = page.locator('#sobre .hiring-links').get_by_role('link', name=label, exact=True)
                        link.scroll_into_view_if_needed()
                        expect(link).to_be_in_viewport()
                        with page.expect_download() as d:
                            link.click()
                        with tempfile.TemporaryDirectory() as temp:
                            target = Path(temp) / filename
                            d.value.save_as(target)
                            assert d.value.suggested_filename == filename
                            assert target.read_bytes() == (ROOT / 'docs/resume' / filename).read_bytes()
                    power_bi = page.locator('#projetos .income-intro').get_by_role(
                        'link', name='Power BI report and 15 DAX checks', exact=True)
                    power_bi.scroll_into_view_if_needed()
                    expect(power_bi).to_be_in_viewport()
                    power_bi.click()
                    expect(page.locator('#power-bi-validation')).to_be_in_viewport()
                    expect(page.get_by_role('link', name='Download the verified Power BI report')).to_be_visible()
                    expect(page.get_by_role('link', name='View the 15 DAX results')).to_be_visible()
                    page.go_back()
                    if width<600:
                        page.get_by_role('button',name='Open menu',exact=True).click()
                        page.screenshot(path=str(evidence/f'{width}-menu.png'))
                        page.get_by_role('navigation',name='Mobile menu',exact=True).get_by_role('link',name='Case studies',exact=True).click()
                    else:page.get_by_role('navigation',name='Main navigation',exact=True).get_by_role('link',name='Case studies',exact=True).click()
                    expect(page.get_by_role('link',name='Read income case study',exact=True)).to_be_visible()
                    page.get_by_role('link', name='Read retail analysis', exact=True).click()
                    expect(page.get_by_role('heading', level=1)).to_have_text('Where did retail revenue rise as sales volume fell?')
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
                    expect(page.locator('html')).to_have_attribute('lang', 'en')
                    expect(page.locator('.retail-benchmark')).to_contain_text(re.compile(r'1\.6%.*0\.9%.*2\.5 percentage points'))
                    check_monthly_retail(page, 'en')
                    retail_figure = page.get_by_role('figure', name='Revenue and volume by retail segment')
                    expect(retail_figure).to_be_visible()
                    retail_table = retail_figure.get_by_role('table')
                    expect(retail_table).to_be_visible()
                    expect(retail_table.locator('tbody tr')).to_have_count(8)
                    book_sector = retail_table.get_by_role('row').filter(has_text='stationery')
                    expect(book_sector.get_by_role('cell', name='+4.8%', exact=True)).to_be_visible()
                    expect(book_sector.get_by_role('cell', name='−0.9%', exact=True)).to_be_visible()
                    with page.expect_download() as retail_csv:
                        page.get_by_role('link', name='Download the eight-sector CSV', exact=True).click()
                    with tempfile.TemporaryDirectory() as temp:
                        target = Path(temp) / 'ibge-retail.csv'
                        retail_csv.value.save_as(target)
                        with target.open(encoding='utf-8-sig', newline='') as source:
                            sectors = list(csv.DictReader(source))
                    assert len(sectors) == 8
                    matches = [row['activity_id'] for row in sectors if float(row['nominal_revenue_change_pct']) > 0 and float(row['sales_volume_change_pct']) < 0]
                    assert matches == ['6']
                    demo = '/demos/dataflow/?case=brazil-retail'
                    english_cta = page.get_by_role('link', name='Explore the eight sectors in DataFlow', exact=True)
                    expect(english_cta).to_have_attribute('href', demo + '&lang=en')
                    pt_link = page.locator('a[hreflang="pt-BR"]')
                    expect(pt_link).to_have_accessible_name(re.compile('Português', re.I))
                    pt_link.click()
                    expect(page).to_have_url(base + 'case-studies/varejo-brasil.html')
                    expect(page.locator('html')).to_have_attribute('lang', 'pt-BR')
                    expect(page.locator('.retail-benchmark')).to_contain_text(re.compile(r'1,6%.*0,9%.*2,5 pontos percentuais'))
                    check_monthly_retail(page, 'pt-BR')
                    pt_table = page.locator('figure[aria-labelledby="retail-figure-title"]').get_by_role('table')
                    expect(pt_table.locator('tbody tr')).to_have_count(8)
                    pt_books = pt_table.get_by_role('row').filter(has_text='Livros, jornais, revistas e papelaria')
                    expect(pt_books.get_by_role('cell')).to_have_text(['+4,8%', '−0,9%'])
                    pt_cta = page.locator(f'a[href="{demo}&lang=pt-BR"]')
                    expect(pt_cta).to_have_accessible_name(re.compile('DataFlow'))
                    en_link = page.locator('a[hreflang="en"]')
                    expect(en_link).to_have_accessible_name(re.compile('English', re.I))
                    en_link.click()
                    expect(page).to_have_url(base + 'case-studies/brazil-retail.html')
                    for language in ('en', 'pt-BR'):
                        check_home_to_retail_demo(page, base, language, sectors, evidence, width)
                    # Start the default-language checks as a visitor with no saved language.
                    page.evaluate("localStorage.removeItem('portfolio-language-v1')")
                    for path in ['case-studies/','case-studies/brazil-income.html','case-studies/dataflow.html','resume/']:
                        response=page.goto(base+path,wait_until='networkidle');assert response.status==200
                        expect(page.locator('html')).to_have_attribute('lang','en');assert page.locator('h1').count()==1
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
                    resume_case = page.locator('main a[href="https://mauriciotaguchi.com.br/case-studies/brazil-retail.html"]')
                    expect(page.locator(f'main a[href="{FIPE_BULLETIN}"]')).to_be_visible()
                    expect(resume_case).to_be_visible()
                    expect(resume_case).to_have_accessible_name(re.compile(r'\S'))
                    page.goto(base+'case-studies/brazil-income.html')
                    expect(page.locator('#df-ma-gap')).to_be_visible()
                    gap_sql = 'https://github.com/MauricioTaguchi/analise-renda-brasil/blob/5972e4d5f993527148253b3caa05b8088b765134/dashboard/power-bi/df_ma_income_gap.sql'
                    expect(page.get_by_role('link', name='Reproduce the difference and ratio in SQL')).to_have_attribute('href', gap_sql)
                    page.get_by_role('link',name='Open interactive dashboard',exact=True).click()
                    gap = page.get_by_role('region', name=re.compile('gap.*widened by BRL 863'))
                    expect(gap).to_contain_text('2.68 to 3.00 times')
                    gap.locator('summary').click()
                    table = gap.get_by_role('table')
                    expect(table.get_by_role('row', name=re.compile('Q1 2025')).get_by_role('cell')).to_have_text(['5,767', '2,150', '3,617'])
                    expect(table.get_by_role('row', name=re.compile('Q1 2026')).get_by_role('cell')).to_have_text(['6,720', '2,240', '4,480'])
                    expect(gap.get_by_role('link', name='Reproduce the comparison in SQL')).to_have_attribute('href', gap_sql)
                    gap.locator('summary').click()
                    expect(page.locator('#income')).to_have_text('3,437.41')
                    expect(page.locator('#coverage')).to_have_text('27')
                    page.locator('#state').select_option('53');expect(page.locator('#income')).to_have_text('6,720.00');expect(page.locator('#coverage')).to_have_text('1')
                    with page.expect_download() as d:page.get_by_role('button',name='Export displayed rows').click()
                    with tempfile.TemporaryDirectory() as temp:
                        target=Path(temp)/'view.csv';d.value.save_as(target);rows=list(csv.DictReader(io.StringIO(target.read_text())));assert len(rows)==1 and rows[0]['state_code']=='53'
                    page.locator('#quarter').select_option('202102');expect(page.locator('#change')).to_have_text('Unavailable')
                    page.get_by_role('button',name='Reset filters').click();expect(page.locator('#coverage')).to_have_text('27')
                    page.locator('#region').select_option('North');expect(page.locator('#coverage')).to_have_text('7')
                    page.get_by_role('button',name='Reset filters').click()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');page.screenshot(path=str(evidence/f'{width}-income.png'),full_page=True)
                    page.locator('#edition-link').click()
                    expect(page.locator('#quarter')).to_have_value('202603')
                    expect(page.locator('#income')).to_have_text('3,481.52')
                    expect(page.locator('#df-ma-gap-title')).to_contain_text('narrowed by BRL 105')
                    expect(page.locator('#gap-values tr').last.locator('td')).to_have_text(['6,306', '2,280', '4,026'])
                    page.locator('#region').select_option('Southeast')
                    expect(page.locator('#income')).to_have_text('3,966.00')
                    expect(page.locator('#release-csv')).to_have_attribute('href', '../../case-studies/data/income-2026q3.csv')
                    page.locator('#language').select_option('pt')
                    expect(page.locator('#df-ma-gap-title')).to_contain_text('caiu R$ 105')
                    page.locator('#language').select_option('en')
                    page.goto(base+'case-studies/brazil-income.html')
                    with page.expect_download() as d:page.get_by_role('link',name='Download SQL lab',exact=True).click()
                    with tempfile.TemporaryDirectory() as temp:
                        target=Path(temp)/'lab.zip';d.value.save_as(target);assert target.read_bytes()==(ROOT/'docs/case-studies/downloads/income-analysis-lab.zip').read_bytes()
                    page.goto(base+'demos/dataflow/',wait_until='networkidle');frame=page.frame_locator('iframe')
                    frame.get_by_role('button',name='Skip tour',exact=True).click()
                    expect(frame.get_by_label('Upload dataset file',exact=True)).to_be_disabled()
                    menu=frame.get_by_role('button',name='Open menu',exact=True)
                    if menu.is_visible():menu.click()
                    expect(frame.get_by_role('button',name='Check service',exact=True)).to_have_count(0)
                    frame.get_by_role('button',name='About this demo',exact=True).click()
                    expect(frame.get_by_role('status')).to_contain_text('Accounts and API connections are unavailable here.')
                    expect(frame.get_by_role('dialog',name='Sign in to DataFlow',exact=True)).to_have_count(0)
                    if menu.is_visible():menu.click()
                    frame.get_by_role('navigation',name='Workspace',exact=True).get_by_role('button',name='Transformations',exact=True).click()
                    frame.get_by_role('button',name='Preview impact').click();expect(frame.locator('.comparison')).to_contain_text('5 rows')
                    frame.get_by_role('button',name='Apply transformation').click();expect(frame.get_by_role('status')).to_contain_text('The transformation was applied to the local demo.');expect(frame.locator('.footer-summary strong')).to_contain_text('5 preview rows')
                    frame.get_by_role('button',name='Undo latest transformation').click();expect(frame.get_by_role('status')).to_contain_text('The latest completed transformation was reversed.');expect(frame.locator('.footer-summary strong')).to_contain_text('6 preview rows')
                    with page.expect_download() as download:
                        frame.get_by_role('button',name='Export preview CSV (up to 100 rows)',exact=True).click()
                    with tempfile.TemporaryDirectory() as temp:
                        target=Path(temp)/'dataflow-preview.csv';download.value.save_as(target)
                        with target.open(encoding='utf-8',newline='') as exported:
                            sample=list(csv.DictReader(exported,strict=True))
                        assert len(sample)==6 and sample[0]['customer']=='Ana Silva'
                        assert sample[3]['total']=='' and sample[4]==sample[5]
                    if menu.is_visible():menu.click()
                    frame.get_by_role('navigation',name='Workspace',exact=True).get_by_role('button',name='Dashboards',exact=True).click()
                    frame.get_by_label('Chart type',exact=True).select_option('scatter')
                    frame.get_by_label('X value',exact=True).select_option('order_id')
                    frame.get_by_label('Y value',exact=True).select_option('total')
                    expect(frame.get_by_label('Aggregation',exact=True)).to_be_disabled()
                    frame.get_by_role('button',name='Build chart',exact=True).click()
                    expect(frame.get_by_role('img',name='Generated scatter chart',exact=True)).to_be_visible()
                    expect(frame.locator('.line-chart circle')).to_have_count(5)
                    positions=frame.locator('.line-chart circle').evaluate_all('(points) => points.map(point => Number(point.getAttribute("cx")))')
                    assert positions==[30,165,300,570,570],positions
                    expect(frame.locator('.chart-notice').filter(has_text='without a finite numeric X/Y pair')).to_contain_text('1 rows without a finite numeric X/Y pair were excluded.')
                    expect(frame.locator('[aria-label="Metric definition"]')).to_contain_text('5 usable X/Y pairs')
                    expect(frame.locator('.chart-canvas .panel-header p')).to_contain_text('from the local preview')
                    values=frame.locator('.chart-values');summary=values.locator('summary');summary.focus();page.keyboard.press('Enter')
                    expect(values).to_have_attribute('open','')
                    table=values.get_by_role('table');expect(table).to_be_visible()
                    expect(table.get_by_role('columnheader')).to_have_text(['X: order_id','Y: total'])
                    expect(table.locator('tbody tr')).to_have_count(5)
                    expect(table.get_by_role('row',name='100005 1299',exact=True)).to_have_count(2)
                    expect(table.get_by_role('row',name='100001 5299',exact=True)).to_be_visible()
                    summary.focus();page.keyboard.press('Space');expect(values).not_to_have_attribute('open','');expect(summary).to_be_focused()
                    frame.get_by_label('Chart type',exact=True).select_option('bar')
                    frame.get_by_label('Aggregation',exact=True).select_option('mean')
                    frame.get_by_label('Chart type',exact=True).select_option('pie')
                    expect(frame.get_by_role('button',name='Build chart',exact=True)).to_be_disabled()
                    expect(frame.get_by_label('Aggregation',exact=True).get_by_role('option',name='mean',exact=True)).to_have_attribute('disabled','')
                    frame.get_by_label('Aggregation',exact=True).select_option('sum')
                    frame.get_by_label('Dimension',exact=True).select_option('category')
                    frame.get_by_role('button',name='Build chart',exact=True).click()
                    expect(frame.locator('.pie-chart span')).to_have_text('9,495.9')
                    expect(frame.locator('[aria-label="Metric definition"]')).to_contain_text('share of the sum')
                    summary.focus();page.keyboard.press('Enter');expect(values).to_have_attribute('open','')
                    expect(table.get_by_role('columnheader')).to_have_text(['category','sum of total','Share of total'])
                    expect(table.get_by_role('row',name='Total 9495.9 100%',exact=True)).to_be_visible()
                    expect(table.get_by_role('cell',name='5998',exact=True)).to_be_visible()
                    expect(table.get_by_role('cell',name='3497.9',exact=True)).to_be_visible()
                    assert table.evaluate('(element) => element.scrollWidth <= element.clientWidth + 1')
                    page.screenshot(path=str(evidence/f'{width}-dataflow.png'))
                    page.goto(base + 'case-studies/dataflow.html')
                    page.get_by_role('link', name='Replay the sales case', exact=True).click()
                    case_workspace = page.frame_locator('iframe').get_by_role('region', name='Which sales channel leads?')
                    expect(case_workspace.get_by_text('Retail leads Online', exact=False)).to_be_visible()
                    page.goto(base+'demos/dataflow/app/#reset_token=synthetic-demo-boundary-check',wait_until='networkidle')
                    assert 'reset_token' not in page.url
                    expect(page.get_by_role('button',name='Skip tour',exact=True)).to_be_visible()
                    expect(page.get_by_role('dialog',name='Choose a new password',exact=True)).to_have_count(0)
                    expect(page.locator('input[type="password"]')).to_have_count(0)
                    check_project_journeys(page, base)
                    check_payment_review(page, base, evidence, width)
                    assert not errors,errors;assert not mutations,mutations;assert not api_requests,api_requests
                    records.append({'viewport':f'{width}x{height}','passed':['resume download bytes','email target','case study navigation','English pages','payment matches, exceptions and both reports in three locales','income scope and reset','exact prior-year absence','filtered CSV export','SQL archive bytes','DataFlow preview, apply and undo','homepage sales case ranking reversal and restoration','eight-sector retail evidence and reproducible CSV download','English and Portuguese retail reports with reciprocal navigation, monthly chart and 12 source observations','homepage links, study CTAs and the DataFlow filter work in English and Portuguese', 'résumé links directly to retail evidence','sample CSV export','numeric scatter pairs and omitted row notice','additive pie restriction and complete total','visible metric definition','keyboard-accessible exact chart tables','disabled real-file input','account actions unavailable','reset fragment removed without account form'],'runtime_errors':errors,'outbound_mutations':mutations,'api_requests':api_requests})
                except Exception as error:
                    (evidence/f'{width}-failure.json').write_text(json.dumps({'error':str(error),'runtime_errors':errors,'outbound_mutations':mutations,'api_requests':api_requests},indent=2))
                    page.screenshot(path=str(evidence/f'{width}-failure.png'),full_page=True);raise
                finally:context.close()
        finally:browser.close()
    return {'status':'passed','base_url':base,'checks':records,'limits':'Chromium smoke coverage; no Power BI native runtime or DataFlow backend integration.'}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--base-url');parser.add_argument('--evidence-dir',type=Path,required=True);args=parser.parse_args();server=None
    if args.base_url:
        p=urlsplit(args.base_url)
        if p.scheme!='https' or p.netloc!='mauriciotaguchi.com.br' or p.path not in ('','/') or p.query or p.fragment:raise ValueError('Unexpected deployed URL')
        base=args.base_url.rstrip('/')+'/'
    else:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'docs')));Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/'
    try:
        result=check(base,args.evidence_dir);(args.evidence_dir/'results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    finally:
        if server:server.shutdown();server.server_close()
if __name__=='__main__':main()
