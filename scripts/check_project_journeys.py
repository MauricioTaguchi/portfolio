"""Browser checks for localized project links and the MarketPulse replay."""
from urllib.parse import parse_qs, urljoin, urlsplit

from playwright.sync_api import expect


def check_demo_contact(page, selector, subject):
    contact = page.locator(selector)
    expect(contact).to_be_visible()
    address = page.locator('.contact-email')
    expect(address).to_be_visible()
    expect(address).to_have_text('mauricioryotoitataguchi@gmail.com')
    email = urlsplit(contact.get_attribute('href'))
    assert email.scheme == 'mailto' and email.path == address.inner_text(), email
    assert parse_qs(email.query) == {'subject': [subject]}, email


def check_shareable_income_view(page, base):
    url = base + 'demos/income/?lang=pt&quarter=202501&region=Southeast&state=35&ref=proposal#content'
    page.goto(url, wait_until='domcontentloaded')
    expect(page.locator('#quarter')).to_have_value('202501')
    expect(page.locator('#region')).to_have_value('Southeast')
    expect(page.locator('#state')).to_have_value('35')
    expect(page.locator('#coverage')).to_have_text('1')
    expect(page.locator('#details tr')).to_contain_text('São Paulo')

    history_length = page.evaluate('history.length')
    page.locator('#quarter').select_option('202502')
    page.locator('#language').select_option('en')
    shared_url = urlsplit(page.url)
    assert parse_qs(shared_url.query) == {
        'lang': ['en'], 'quarter': ['202502'], 'region': ['Southeast'], 'state': ['35'], 'ref': ['proposal']
    }, shared_url
    assert shared_url.fragment == 'content' and page.evaluate('history.length') == history_length
    page.reload(wait_until='domcontentloaded')
    expect(page.locator('#quarter')).to_have_value('202502')
    expect(page.locator('#state')).to_have_value('35')
    expect(page.locator('#details tr')).to_have_count(1)
    page.locator('#reset').click()
    expect(page.locator('#coverage')).to_have_text('27')
    assert parse_qs(urlsplit(page.url).query) == {'lang': ['en'], 'ref': ['proposal']}
    assert urlsplit(page.url).fragment == 'content'

    page.goto(base + 'demos/income/?lang=en&quarter=invalid&region=Southeast&state=53')
    newest_quarter = page.locator('#quarter option').first.get_attribute('value')
    expect(page.locator('#quarter')).to_have_value(newest_quarter)
    expect(page.locator('#state')).to_have_value('')
    expect(page.locator('#coverage')).to_have_text('4')

    page.goto(base + 'demos/income/')
    page.locator('#state').select_option('35')
    shared = parse_qs(urlsplit(page.url).query)
    assert shared['quarter'] == [newest_quarter] and shared['lang'] == [page.locator('#language').input_value()]
    assert shared['state'] == ['35']


def check_income_gap(page, base):
    # The résumé and the case study link to the revised Q1 figures.
    page.goto(base + 'demos/income/?lang=pt&quarter=202601#df-ma-gap-title')
    heading = page.locator('#df-ma-gap-title')
    rows = page.locator('#gap-values tr')
    expect(heading).to_contain_text('aumentou R$ 882')
    expect(rows.first.locator('td')).to_have_text(['5.906', '2.224', '3.682'])
    expect(rows.last.locator('td')).to_have_text(['6.881', '2.317', '4.564'])
    expect(page.locator('#gap-sql')).to_contain_text('3º tri. 2026')

    page.locator('#edition-link').click()
    expect(page.locator('#quarter')).to_have_value('202601')
    expect(heading).to_contain_text('aumentou R$ 863')
    expect(rows.last.locator('td')).to_have_text(['6.720', '2.240', '4.480'])
    page.locator('#language').select_option('ja')
    expect(heading).to_contain_text('863レアル拡大')
    page.locator('#edition-link').click()
    expect(page.locator('#quarter')).to_have_value('202601')
    expect(heading).to_contain_text('882レアル拡大')

    page.locator('#quarter').select_option('202104')
    expect(rows).to_have_count(1)
    expect(page.locator('#gap-finding')).to_contain_text('前年同期')
    expect(rows.first.locator('td')).to_have_text(['5,283', '1,832', '3,451'])
    page.locator('#language').select_option('en')
    expect(heading).to_contain_text('BRL 3,451 in Q4 2021')
    page.locator('#reset').click()
    expect(heading).to_contain_text('narrowed by BRL 105')
    expect(page.locator('#gap-finding')).to_contain_text('fell by BRL 124 in Distrito Federal and fell by BRL 19 in Maranhão')
    expect(rows).to_have_count(2)
    expect(rows.last.locator('td')).to_have_text(['6,306', '2,280', '4,026'])


def check_early_market_links(page, base):
    # Links must preserve the requested language even before the modules are available.
    modules = ['**/marketpulse/study.js', '**/marketpulse/replay.js']

    def empty_module(route):
        route.fulfill(status=200, content_type='text/javascript', body='')

    try:
        for path in modules:
            page.route(path, empty_module)
        for language in ('pt', 'ja'):
            for path in ('case-studies/marketpulse.html', 'demos/marketpulse/'):
                page.goto(base + path + '?lang=' + language, wait_until='domcontentloaded')
                links = page.locator('a[data-link]').evaluate_all('items => items.map(link => link.href)')
                assert links and all(parse_qs(urlsplit(link).query).get('lang') == [language]
                                     for link in links), links
    finally:
        for path in modules:
            page.unroute(path, empty_module)


def check_project_journeys(page, base):
    projects = (
        ('article.income-project', 'brazil-income.html', 'income'),
        ('article.dataflow', 'dataflow.html', 'dataflow'),
        ('article.marketpulse', 'marketpulse.html', 'marketpulse'),
    )
    locale_headings = {'en': 'Market replay', 'pt': 'Simulação de mercado', 'ja': '市場データリプレイ'}
    sales_subjects = {
        'en': 'DataFlow – checking my sales report for duplicate orders',
        'pt': 'DataFlow – verificação de pedidos duplicados no meu relatório de vendas',
        'ja': 'DataFlow – 売上レポートの注文重複チェックについて',
    }
    descriptions = []
    income_subjects = {
        'en': "A dashboard for our team's KPIs",
        'pt': 'Painel para acompanhar os indicadores da nossa equipe',
        'ja': '自社のKPIを可視化するダッシュボードのご相談',
    }
    market_subjects = {
        'en': 'MarketPulse - Monitoring data delays',
        'pt': 'MarketPulse - Monitoramento de atrasos nos dados',
        'ja': 'MarketPulse - データの遅延監視について',
    }
    for language, html_language in [('en', 'en'), ('pt', 'pt-BR'), ('ja', 'ja')]:
        page.goto(base + '?lang=' + language, wait_until='domcontentloaded')
        expect(page.locator('html')).to_have_attribute('lang', html_language)
        for selector, case_name, demo_name in projects:
            card = page.locator(selector)
            for path in ('case-studies/' + case_name, 'demos/' + demo_name + '/'):
                link = card.locator(f'a[href*="{path}"]').first
                expect(link).to_be_visible()
                url = urlsplit(urljoin(base, link.get_attribute('href')))
                assert url.netloc == urlsplit(base).netloc and url.path == '/' + path, url
                assert parse_qs(url.query).get('lang') == [language], url
                if demo_name == 'marketpulse':
                    continue  # Follow the whole MarketPulse journey below.
                link.click()
                expect(page.locator('html')).to_have_attribute('lang', html_language)
                if path.startswith('case-studies/'):
                    expect(page.locator('main h1')).to_be_visible()
                elif demo_name == 'income':
                    expect(page.locator('#coverage')).to_have_text('27')
                    page.locator('#state').select_option('53')
                    expect(page.locator('#coverage')).to_have_text('1')
                    check_demo_contact(page, '#income-contact', income_subjects[language])
                else:
                    frame = page.frame_locator('#sample-workspace')
                    expect(frame.locator('html')).to_have_attribute('lang', html_language)
                    order_rows = frame.locator('#order-rows tr')
                    expect(order_rows).to_have_count(5)
                    frame.locator('#apply').click()
                    expect(order_rows).to_have_count(4)
                    frame.locator('#undo').click()
                    expect(order_rows).to_have_count(5)
                    check_demo_contact(page, '#sales-contact-link', sales_subjects[language])
                page.go_back(wait_until='domcontentloaded')
                expect(page.locator('html')).to_have_attribute('lang', html_language)

        market = page.locator('article.marketpulse')
        expect(market.locator('.project-copy p')).to_contain_text('BTC/USDT')
        market.locator('a[href*="case-studies/marketpulse.html"]').click()
        expect(page.locator('html')).to_have_attribute('lang', html_language)
        expect(page.get_by_role('heading', level=1)).to_contain_text('MarketPulse')
        lead = page.locator('main .lead')
        descriptions.append(lead.inner_text())
        for value in ('125', '145', '890'):
            expect(page.locator('[data-copy="tryText"]')).to_contain_text(value)
        image = page.locator('#screen')
        assert image.evaluate('''async img => {
          await img.decode();
          return img.naturalWidth === Number(img.getAttribute('width')) &&
                 img.naturalHeight === Number(img.getAttribute('height'));
        }''')
        page.locator('main a[data-link="demo"]').first.click()
        expect(page).to_have_url(base + 'demos/marketpulse/?lang=' + language)
        expect(page.locator('html')).to_have_attribute('lang', html_language)
        expect(page.locator(f'button[data-lang="{language}"]')).to_have_attribute('aria-pressed', 'true')
        expect(page.get_by_role('heading', level=1)).to_have_text(locale_headings[language])
        check_demo_contact(page, '#latency-contact', market_subjects[language])
        expect(page.locator('a[data-copy="provider"]')).to_have_attribute(
            'href', 'https://github.com/MauricioTaguchi/marketpulse-live-dashboard#run-the-dashboard'
        )

        cursor = page.get_by_role('slider')
        rows = page.locator('#rows tr')
        expect(cursor).to_have_value('6')
        expect(rows).to_have_count(6)
        expect(rows.first.locator('td').last).to_have_text('125')
        expect(page.locator('#latency')).to_have_text('145')
        page.locator('#step').click()
        expect(cursor).to_have_value('7')
        expect(rows).to_have_count(7)
        expect(page.locator('#position')).to_contain_text('09:06')
        expect(rows.first.locator('td').last).to_have_text('890')
        expect(page.locator('#latency')).to_have_text('890')
        alternate = 'pt' if language == 'ja' else 'ja'
        page.locator(f'button[data-lang="{alternate}"]').click()
        expect(page.get_by_role('heading', level=1)).to_have_text(locale_headings[alternate])
        check_demo_contact(page, '#latency-contact', market_subjects[alternate])
        expect(cursor).to_have_value('7')
        page.locator(f'button[data-lang="{language}"]').click()
        expect(page.locator('html')).to_have_attribute('lang', html_language)
        cursor.press('End')
        expect(rows).to_have_count(12)
        expect(page.locator('#step')).to_be_disabled()
        page.locator('#reset').click()
        expect(cursor).to_have_value('1')
        expect(rows).to_have_count(1)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')

        page.locator('nav a[data-link="study"]').click()
        expect(page).to_have_url(base + 'case-studies/marketpulse.html?lang=' + language)
        page.locator('nav a[data-link="home"]').click()
        expect(page).to_have_url(base + '?lang=' + language + '#projetos')
        expect(page.locator('html')).to_have_attribute('lang', html_language)

    assert len(set(descriptions)) == 3, descriptions
    check_shareable_income_view(page, base)
    check_income_gap(page, base)
    check_early_market_links(page, base)
