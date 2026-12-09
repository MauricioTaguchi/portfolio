"""Browser checks for localized project links and the MarketPulse replay."""
from urllib.parse import parse_qs, urljoin, urlsplit

from playwright.sync_api import expect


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
                else:
                    frame = page.frame_locator('#sample-workspace')
                    expect(frame.locator('html')).to_have_attribute('lang', html_language)
                    order_rows = frame.locator('#order-rows tr')
                    expect(order_rows).to_have_count(5)
                    frame.locator('#apply').click()
                    expect(order_rows).to_have_count(4)
                    frame.locator('#undo').click()
                    expect(order_rows).to_have_count(5)
                    contact = page.locator('#sales-contact-link')
                    expect(contact).to_be_visible()
                    email = urlsplit(contact.get_attribute('href'))
                    assert email.scheme == 'mailto' and email.path == 'mauricioryotoitataguchi@gmail.com', email
                    assert parse_qs(email.query) == {'subject': [sales_subjects[language]]}, email
                page.go_back(wait_until='domcontentloaded')
                expect(page.locator('html')).to_have_attribute('lang', html_language)

        page.locator('article.marketpulse a[href*="case-studies/marketpulse.html"]').click()
        expect(page.locator('html')).to_have_attribute('lang', html_language)
        expect(page.get_by_role('heading', level=1)).to_contain_text('MarketPulse')
        lead = page.locator('main .lead')
        descriptions.append(lead.inner_text())
        page.locator('main a[data-link="demo"]').first.click()
        expect(page).to_have_url(base + 'demos/marketpulse/?lang=' + language)
        expect(page.locator('html')).to_have_attribute('lang', html_language)
        expect(page.locator(f'button[data-lang="{language}"]')).to_have_attribute('aria-pressed', 'true')
        expect(page.get_by_role('heading', level=1)).to_have_text(locale_headings[language])

        cursor = page.get_by_role('slider')
        rows = page.locator('#rows tr')
        expect(cursor).to_have_value('6')
        expect(rows).to_have_count(6)
        expect(page.locator('#latency')).to_have_text('145')
        page.locator('#step').click()
        expect(cursor).to_have_value('7')
        expect(rows).to_have_count(7)
        expect(page.locator('#position')).to_contain_text('09:06')
        expect(page.locator('#latency')).to_have_text('890')
        alternate = 'pt' if language == 'ja' else 'ja'
        page.locator(f'button[data-lang="{alternate}"]').click()
        expect(page.get_by_role('heading', level=1)).to_have_text(locale_headings[alternate])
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
