"""Smoke-test the built portfolio without sending messages or opening external sites."""
from __future__ import annotations

import argparse
import csv
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
from threading import Thread
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import Page, expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass


def check_homepage(page: Page, lang: str) -> None:
    locale = 'pt-BR' if lang == 'pt' else lang
    expect(page.locator('html')).to_have_attribute('lang', locale)
    expect(page.locator('.site-header .wordmark')).to_have_text('TM.')
    if page.viewport_size['width'] > 1000:
        expect(page.locator('.site-header nav a[href*="resume/"]')).to_have_attribute('href', f'/resume/?lang={lang}')
        expect(page.locator('.site-header nav a[href="#servicos"]')).to_be_visible()
    expect(page.locator('h1')).to_have_count(1)
    heading = page.locator('.hero h1')
    expect(heading).to_be_visible()
    expect(heading).to_have_text('Maurício Taguchi', use_inner_text=True)
    expect(heading).to_have_accessible_name('Maurício Taguchi')
    expect(heading).to_be_in_viewport(ratio=0.99)
    require(heading.evaluate('(el) => el.scrollWidth <= el.clientWidth + 1'), 'Clipped name in ' + lang)
    require(page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), 'Homepage overflow in ' + lang)

    remote, quote_label, sample_label = {
        'en': ('Fully remote freelance work', 'Request a quote by email', 'See a reconciliation example'),
        'pt': ('Projetos 100% remotos', 'Pedir orçamento por e-mail', 'Ver um exemplo de conciliação'),
        'ja': ('フルリモートで案件を承ります', 'メールで見積もりを依頼', '入金照合の例を見る'),
    }[lang]
    expect(page.locator('.hero').get_by_text(remote, exact=True)).to_be_in_viewport(ratio=0.99)
    actions = page.locator('.hero-project-links')
    quote = actions.get_by_role('link', name=quote_label, exact=True)
    expect(quote).to_have_attribute('href', 'mailto:mauricioryotoitataguchi@gmail.com')
    expect(quote).to_be_in_viewport(ratio=0.99)
    sample = actions.locator('a.text-link')
    expect(sample).to_have_accessible_name(sample_label)
    expect(sample).to_have_attribute('href', f'/demos/reconciliation/?lang={lang}')
    expect(sample).to_be_in_viewport(ratio=0.99)
    fipe = page.locator('.hero-bio a[href="https://downloads.fipe.org.br/publicacoes/boletim-salariometro-202407.pdf#page=20"]')
    expect(fipe).to_be_visible()
    expect(fipe).to_have_accessible_name(re.compile(r'FIPE.*PDF.*20'))
    expect(fipe).to_have_attribute('hreflang', 'pt-BR')
    if page.viewport_size['width'] <= 600:
        theme = page.locator('.theme-control')
        toggle = theme.locator('.theme-control-toggle')
        toggle.click()
        reset = theme.locator('.theme-control-reset')
        expect(reset).to_be_visible()
        box = theme.bounding_box()
        logo = page.locator('.site-header .wordmark').bounding_box()
        languages = page.locator('.site-header .language-switch').bounding_box()
        require(logo['x'] + logo['width'] <= box['x'] and box['x'] + box['width'] <= languages['x'],
                'Theme controls overlap the header in ' + lang)
        require(box['y'] + box['height'] <= page.locator('.site-header').bounding_box()['height'],
                'Theme controls cover page content in ' + lang)
        reset.click()
        expect(reset).to_be_hidden()
    expect(page.locator('.hero .scroll-hint')).to_have_attribute('href', '#projetos')

    expect(page.locator('#sobre .availability')).to_be_visible()
    resumes = page.locator('#sobre .hiring-links a[download]')
    expect(resumes).to_have_count(2)
    for index, language in enumerate(('pt-BR', 'en') if lang == 'pt' else ('en', 'pt-BR')):
        expect(resumes.nth(index)).to_have_attribute('hreflang', language)
        expect(resumes.nth(index)).to_have_attribute('type', 'application/pdf')
        expect(resumes.nth(index)).to_be_visible()
    comparison = page.locator('.income-comparison')
    links = comparison.locator('dt a')
    expect(links).to_have_count(2)
    gaps = []
    for i, (edition, filename) in enumerate([('2026q1', 'income.csv'), (None, 'income-2026q3.csv')]):
        source = Path(__file__).resolve().parents[1] / 'public/case-studies/data' / filename
        with source.open(encoding='utf-8-sig') as csv_file:
            values = {r['state_code']: float(r['income_real_brl']) for r in csv.DictReader(csv_file)
                      if r['quarter_code'] == '202601'}
        df, ma = values['53'], values['21']
        url = urlsplit(links.nth(i).get_attribute('href'))
        query = parse_qs(url.query)
        require(url.path == '/demos/income/' and url.fragment == 'df-ma-gap-title', 'Missing comparison anchor')
        require(query.get('lang') == [lang] and query.get('quarter') == ['202601'], 'Wrong income period')
        require(query.get('edition', [None])[0] == edition, 'Mixed up income snapshots')
        displayed = comparison.locator('dd').nth(i).inner_text().splitlines()
        amounts = [int(n.replace(',', '').replace('.', '')) for n in re.findall(r'\d[.,]\d{3}', ' '.join(displayed))]
        require(amounts == [df - ma, df, ma], 'Earnings comparison disagrees with ' + filename)
        gaps.append(int(df - ma))
    difference = gaps[1] - gaps[0]
    summary = comparison.locator('p').last
    for term in {
        'en': ('August', 'December', f'R${difference}'),
        'pt': ('agosto', 'dezembro', f'R$ {difference}'),
        'ja': ('8月', '12月', f'{difference}レアル'),
    }[lang]:
        expect(summary).to_contain_text(term)
    validation = page.locator('#projetos .income-intro a[href$="#power-bi-validation"]')
    expect(validation).to_have_attribute('href', f'/case-studies/brazil-income.html?lang={lang}#power-bi-validation')
    for term in ('Power BI', 'DAX', '15'):
        expect(validation).to_contain_text(term)
    expect(validation).to_be_visible()


def exercise(base: str, evidence: Path) -> dict:
    evidence.mkdir(parents=True, exist_ok=True)
    checks = []
    with sync_playwright() as runtime:
        options = {'headless': True}
        if os.environ.get('BROWSER_EXECUTABLE'):
            options['executable_path'] = os.environ['BROWSER_EXECUTABLE']
        browser = runtime.chromium.launch(**options)
        try:
            for locale, lang in [('pt-BR', 'pt-BR'), ('ja-JP', 'ja'), ('fr-FR', 'en')]:
                fresh = browser.new_page(locale=locale)
                fresh.goto(base)
                expect(fresh.locator('html')).to_have_attribute('lang', lang)
                fresh.goto(base + '?lang=en')
                expect(fresh.locator('html')).to_have_attribute('lang', 'en')
                fresh.wait_for_function("localStorage.getItem('portfolio-language-v1') === 'en'")
                fresh.goto(base)
                expect(fresh.locator('h1')).to_be_visible()
                expect(fresh.locator('html')).to_have_attribute('lang', 'en')
                fresh.close()
            for width, height in [(1440, 1000), (390, 844), (320, 844)]:
                context = browser.new_context(
                    viewport={'width': width, 'height': height},
                    reduced_motion='reduce', locale='en-US',
                    permissions=['clipboard-read', 'clipboard-write'],
                )
                page = context.new_page()
                page.set_default_timeout(15000)
                errors, mutations = [], []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)

                def read_only(route):
                    if route.request.method not in ('GET', 'HEAD', 'OPTIONS'):
                        mutations.append(route.request.method + ' ' + route.request.url)
                        route.abort()
                    else:
                        route.continue_()

                context.route('**/*', read_only)
                flows = []
                try:
                    response = page.goto(base, wait_until='networkidle', timeout=30000)
                    require(response is not None and response.status == 200, 'Homepage HTTP failure')
                    require('Taguchi' in page.title(), 'Unexpected page title')
                    check_homepage(page, 'en')
                    require(page.locator('vite-error-overlay').count() == 0, 'Framework error overlay')
                    require('Arial' in page.locator('body').evaluate('(el) => getComputedStyle(el).fontFamily'), 'Missing stylesheet')
                    page.screenshot(path=str(evidence / f'{width}-home.png'))
                    flows.append('homepage identity, content, stylesheet and overflow')
                    page.goto(base + '?lang=en#servicos', wait_until='networkidle')
                    top = page.locator('#servicos').bounding_box()['y']
                    header = page.locator('.site-header').bounding_box()['height']
                    require(abs(top - header) < 2, 'Shared services link failed to align with the fixed header')
                    flows.append('shared section link opens under the fixed header')

                    for lang, subjects in {
                        'en': ['a dashboard for regional indicators', 'automating a recurring report', 'reconciling order data', 'a live event dashboard'],
                        'pt': ['painel de indicadores por região', 'automação de relatório recorrente', 'conciliação de dados de pedidos', 'painel de eventos em tempo real'],
                        'ja': ['地域別指標ダッシュボード', '定期レポートの自動化', '注文データ照合', 'リアルタイムイベントダッシュボード'],
                    }.items():
                        page.goto(base + '?lang=' + lang + '#servicos')
                        cards = page.locator('#servicos article')
                        expect(cards).to_have_count(4)
                        paths = ['/demos/income/', '/MauricioTaguchi/analise-renda-brasil', '/demos/dataflow/', '/demos/marketpulse/']
                        for index, (subject, path) in enumerate(zip(subjects, paths)):
                            card = cards.nth(index)
                            proof, compose = card.get_by_role('link').all()
                            proof_url = urlsplit(proof.get_attribute('href'))
                            require(proof_url.path == path, 'Incorrect service example: ' + path)
                            if index == 1:
                                require(proof_url.netloc == 'github.com' and proof_url.fragment == 'run-locally', 'Missing pipeline reproduction instructions')
                            else:
                                query = parse_qs(proof_url.query)
                                require(query.get('lang') == [lang], 'The example lost its language')
                                if index == 2:
                                    require(query.get('case') == ['sales-replay'], 'Wrong DataFlow case')
                            draft = urlsplit(compose.get_attribute('href'))
                            require(draft.scheme == 'mailto' and draft.path == 'mauricioryotoitataguchi@gmail.com', 'Wrong service email recipient')
                            require(subject in parse_qs(draft.query)['subject'][0], 'Wrong service email subject')
                            require('body' not in parse_qs(draft.query), 'Service link should leave the message to the sender')
                            expect(card.get_by_role('heading')).to_be_visible()
                        require(page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), 'Services overflow in ' + lang)
                        expect(page.locator('a.forecast-study')).to_have_attribute('href', 'https://github.com/MauricioTaguchi/analise-renda-brasil/blob/main/docs/FORECAST_BACKTEST.md')
                        if lang == 'pt':
                            page.locator('#servicos').screenshot(path=str(evidence / f'{width}-services-pt.png'))
                    page.goto(base + '?lang=en')
                    flows.append('all four services: matching examples and topic-specific email subjects in English, Portuguese and Japanese')

                    if width < 600:
                        trigger = page.get_by_role('button', name='Open menu', exact=True)
                        trigger.click()
                        expect(page.get_by_role('dialog')).to_be_visible()
                        box = page.get_by_role('dialog').bounding_box()
                        require(box is not None and box['x'] >= -1 and box['y'] >= -1
                                and box['x'] + box['width'] <= width + 1
                                and box['y'] + box['height'] <= height + 1,
                                'Mobile menu extends outside the viewport')
                        page.screenshot(path=str(evidence / f'{width}-menu.png'))
                        page.get_by_role('navigation', name='Mobile menu', exact=True).get_by_role('link', name='Projects').click()
                        expect(page.get_by_role('dialog')).to_have_count(0)
                        require(urlsplit(page.url).fragment == 'projetos', 'Mobile navigation did not reach projects')
                        trigger.click()
                        page.keyboard.press('Escape')
                        expect(page.get_by_role('dialog')).to_have_count(0)
                        flows.append('mobile menu: open, anchor navigation, close, Escape')
                    else:
                        page.get_by_role('navigation', name='Main navigation', exact=True).get_by_role('link', name='Projects', exact=True).click()
                        require(urlsplit(page.url).fragment == 'projetos', 'Desktop navigation did not reach projects')
                        flows.append('desktop anchor navigation')

                    if width < 600:
                        page.get_by_role('button',name='Open menu',exact=True).click()
                        page.get_by_role('navigation',name='Mobile menu',exact=True).get_by_role('link',name='Blog',exact=True).click()
                    else:
                        page.get_by_role('navigation',name='Main navigation',exact=True).get_by_role('link',name='Blog',exact=True).click()
                    require(urlsplit(page.url).path.rstrip('/').endswith('/blog'),'Menu Blog link failed')
                    expect(page.locator('html')).to_have_attribute('lang','en')
                    page.go_back(wait_until='networkidle')
                    expect(page.locator('.hero h1')).to_be_visible()
                    flows.append('English Blog entry in the main navigation')

                    first = page.locator('.skill-trigger').nth(0)
                    second = page.locator('.skill-trigger').nth(1)
                    expect(page.locator('.skill-content a').first).to_have_attribute('href', '/demos/income/?region=Southeast&lang=en')
                    second.click()
                    expect(second).to_have_attribute('aria-expanded', 'true')
                    expect(first).to_have_attribute('aria-expanded', 'false')
                    second.click()
                    expect(second).to_have_attribute('aria-expanded', 'false')
                    flows.append('expertise accordion: expand, mutual exclusion, collapse')

                    submit = page.get_by_role('button', name='Prepare message', exact=True)
                    submit.click()
                    expect(page.locator('.prepared-message')).to_have_count(0)
                    require(not page.locator('input[name="name"]').evaluate('(el) => el.checkValidity()'), 'Required field accepted empty input')
                    name_field = page.locator('input[name="name"]')
                    name_field.fill('    ')
                    require(not name_field.evaluate('(el) => el.checkValidity()'), 'Whitespace accepted as a name')
                    name_field.fill('Demonstration Reader')
                    page.locator('input[name="email"]').fill('reader@example.invalid')
                    page.locator('textarea[name="message"]').fill('        hi      ')
                    submit.click()
                    expect(page.locator('.prepared-message')).to_have_count(0)
                    page.locator('textarea[name="message"]').fill('Synthetic message to verify the interface without external submission.')
                    page.get_by_role('combobox', name='Project type', exact=True).select_option(label='Automation')
                    submit.click()
                    prepared = page.get_by_role('textbox', name='Prepared message', exact=True)
                    expect(prepared).to_be_visible()
                    text = prepared.input_value()
                    for expected in ['Hello, Maurício! My name is Demonstration Reader.', 'I’d like to discuss automation.', 'reader@example.invalid', 'Synthetic message']:
                        require(expected in text, 'Prepared message lost a form value: ' + expected)
                    copy = page.get_by_role('button', name='Copy message', exact=True)
                    copy.click()
                    expect(page.get_by_role('button', name='Copied', exact=True)).to_be_visible()
                    clipboard = page.evaluate('navigator.clipboard.readText()')
                    require(clipboard.replace('\r\n', '\n') == text, 'Clipboard differs from prepared message')
                    page.locator('input[name="email"]').fill('revised@example.invalid')
                    expect(page.locator('.open-email')).to_have_count(0)
                    submit.click()
                    require('revised@example.invalid' in prepared.input_value(), 'Updated email is missing')
                    page.get_by_role('combobox', name='Project type', exact=True).select_option(label='Data and BI')
                    expect(page.locator('.prepared-message')).to_have_count(0)
                    page.get_by_role('combobox', name='Project type', exact=True).select_option(label='Automation')
                    submit.click()
                    expect(prepared).to_be_visible()
                    page.locator('textarea[name="message"]').fill('Updated synthetic message: the result must reflect the edit.')
                    expect(page.locator('.prepared-message')).to_have_count(0)
                    submit.click()
                    require('Updated synthetic message' in prepared.input_value(), 'Prepared message is stale after editing')
                    expect(page.get_by_role('button', name='Copy message', exact=True)).to_be_visible()
                    require(page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), 'Form state horizontal overflow')
                    page.locator('.prepared-message').scroll_into_view_if_needed()
                    page.screenshot(path=str(evidence / f'{width}-local-message.png'))
                    flows.append('form: required fields, selection, local generation, clipboard, regeneration')

                    draft = urlsplit(page.get_by_role('link', name='Open email draft', exact=True).get_attribute('href'))
                    require(draft.scheme == 'mailto' and draft.path == 'mauricioryotoitataguchi@gmail.com', 'Wrong email draft recipient')
                    require(parse_qs(draft.query)['body'] == [prepared.input_value()], 'Email draft lost prepared text')
                    fragment = urlsplit(page.url).fragment
                    page.get_by_role('button', name='Português do Brasil', exact=True).click()
                    expect(page.locator('html')).to_have_attribute('lang', 'pt-BR')
                    require(parse_qs(urlsplit(page.url).query).get('lang') == ['pt'], 'Portuguese choice missing from URL')
                    require(urlsplit(page.url).fragment == fragment, 'Language choice lost the current anchor')
                    translated = page.get_by_role('textbox', name='Mensagem preparada', exact=True)
                    require('Gostaria de conversar sobre automação.' in translated.input_value(), 'Selected topic did not translate')
                    require('Updated synthetic message' in translated.input_value(), 'Language choice lost typed message')
                    expect(page.get_by_role('button', name='Copiar mensagem', exact=True)).to_be_visible()
                    draft = urlsplit(page.get_by_role('link', name='Abrir rascunho de e-mail', exact=True).get_attribute('href'))
                    require(parse_qs(draft.query)['body'] == [translated.input_value()], 'Portuguese email draft lost text')
                    page.goto(base, wait_until='networkidle')
                    check_homepage(page, 'pt')
                    expect(page.locator('.technical-writing a')).to_have_attribute('hreflang', 'pt-BR')
                    for selector in ('.technical-writing', '.site-header'):
                        href = page.locator(f'{selector} a[href$="blog/index-pt.html"]').first.get_attribute('href')
                        require(href and href.endswith('blog/index-pt.html'), 'Portuguese blog link missing')
                    page.screenshot(path=str(evidence / f'{width}-home-pt.png'))
                    page.reload(wait_until='networkidle')
                    expect(page.locator('html')).to_have_attribute('lang', 'pt-BR')
                    if width < 600:
                        page.get_by_role('button', name='Abrir menu', exact=True).click()
                        page.get_by_role('navigation', name='Menu móvel', exact=True).get_by_role('link', name='Projetos').click()
                        expect(page.get_by_role('dialog')).to_have_count(0)
                        require(urlsplit(page.url).fragment == 'projetos', 'Portuguese mobile menu missed the section')
                        page.locator('.site-header .wordmark').click()
                    page.get_by_role('button', name='日本語', exact=True).click()
                    check_homepage(page, 'ja')
                    page.screenshot(path=str(evidence / f'{width}-home-ja.png'))
                    if width < 600:
                        page.get_by_role('button', name='メニューを開く', exact=True).click()
                    navigation = page.get_by_role('navigation', name='モバイルメニュー' if width < 600 else 'メインナビゲーション', exact=True)
                    navigation.get_by_role('link', name='プロフィール', exact=True).click()
                    expect(page.get_by_role('dialog')).to_have_count(0)
                    expect(page.locator('#sobre h2')).to_be_in_viewport()
                    require(urlsplit(page.url).fragment == 'sobre' and parse_qs(urlsplit(page.url).query).get('lang') == ['ja'],
                            'Japanese navigation lost its section or language')
                    flows.append('hero, FIPE, localized links, résumé order and navigation in English, Portuguese and Japanese')
                    page.goto(base + '?lang=en', wait_until='networkidle')
                    if width < 600:
                        page.get_by_role('button', name='Open menu', exact=True).click()
                        page.get_by_role('navigation', name='Mobile menu', exact=True).get_by_role('link', name='Projects').click()
                    else:
                        page.get_by_role('navigation', name='Main navigation', exact=True).get_by_role('link', name='Projects', exact=True).click()
                    page.get_by_role('button', name='Português do Brasil', exact=True).click()
                    page.go_back()
                    expect(page.locator('html')).to_have_attribute('lang', 'en')
                    require(parse_qs(urlsplit(page.url).query).get('lang') == ['en'], 'Back did not restore the English URL')
                    page.go_forward()
                    expect(page.locator('html')).to_have_attribute('lang', 'pt-BR')
                    page.get_by_role('button', name='English', exact=True).click()
                    expect(page.locator('html')).to_have_attribute('lang', 'en')
                    flows.append('persistent language, preserved form/anchors, Portuguese mobile menu and exact mailto draft')

                    page.get_by_role('link', name='Explore the blog', exact=True).click()
                    require(urlsplit(page.url).path.rstrip('/').endswith('/blog'), 'Homepage blog link failed')
                    expect(page.locator('h1')).to_be_visible()
                    page.go_back(wait_until='networkidle')
                    expect(page.locator('.hero h1')).to_be_visible()
                    require(not errors, 'Browser errors: ' + '; '.join(errors))
                    require(not mutations, 'Unexpected request that could send data: ' + '; '.join(mutations))
                    flows.append('homepage to blog and browser back')
                    checks.append({'viewport': f'{width}x{height}', 'status': 'passed', 'flows': flows,
                                   'runtime_errors': errors, 'outbound_mutations': mutations})
                except Exception:
                    page.screenshot(path=str(evidence / f'{width}-failure.png'), full_page=True)
                    raise
                finally:
                    context.close()
        finally:
            browser.close()
    return {'status': 'passed', 'scope': 'principal portfolio interactions after a clean build',
            'synthetic_data_only': True, 'viewports': checks,
            'limits': 'Chromium smoke coverage; not every browser, accessibility rule or animation state.'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence-dir', type=Path, required=True)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT / 'docs')))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        result = exercise(f'http://127.0.0.1:{server.server_port}/', args.evidence_dir)
        output = json.dumps(result, ensure_ascii=False, indent=2)
        (args.evidence_dir / 'results.json').write_text(output + '\n', encoding='utf-8')
        print(output)
        return 0
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    raise SystemExit(main())
