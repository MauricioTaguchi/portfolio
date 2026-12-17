"""Exercise real HTTP navigation and a download in Chromium; never silently skip."""
from __future__ import annotations
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import tempfile
from threading import Thread
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright, expect
from check_blog import EDITIONS, Page, expected_language, require

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check_routing(page, base: str) -> None:
    for suffix, language in [('', 'en'), ('-pt', 'pt-BR')]:
        page.goto(f'{base}index{suffix}.html')
        article = f'csv-validation{suffix}.html'
        page.locator(f'h2 a[href="{article}"]').click()
        expect(page).to_have_url(base + article)
        expect(page.locator('html')).to_have_attribute('lang', language)
    for source in ['', *(stem + '.html' for stem in EDITIONS)]:
        stem = Path(source).stem if source else 'index'
        fragment = 'problem' if stem == 'csv-validation' else 'content'
        page.goto(f'{base}{source}?lang=pt&ref=blog#{fragment}', wait_until='commit')
        for step, (suffix, language) in enumerate([('-pt', 'pt-BR'), ('', 'en'), ('-pt', 'pt-BR')]):
            if step:
                page.locator('a.lang-link').click()
            target = f'{base}{stem}{suffix}.html'
            expect(page.locator('html')).to_have_attribute('lang', language)
            require(page.url.split('?')[0] == target, f'Incorrect edition for {source}: {page.url}')
            url = urlsplit(page.url)
            params = parse_qs(url.query, keep_blank_values=True)
            require(params.get('ref') == ['blog'], f'Query lost: {page.url}')
            require(not step or 'lang' not in params, f'Stale language parameter: {page.url}')
            require(url.fragment == fragment, f'Anchor lost: {page.url}')
            expect(page.locator(f'#{fragment}')).to_have_count(1)
            if language == 'pt-BR':
                expect(page.locator('nav a[href="../?lang=pt"]')).to_be_visible()


def exercise(base: str, screenshots: Path | None) -> dict:
    all_pages = sorted((ROOT/'docs/blog').glob('*.html'))
    pages = [p for p in all_pages if Page(p.read_text(encoding='utf-8')).redirect is None]
    aliases = [p for p in all_pages if Page(p.read_text(encoding='utf-8')).redirect is not None]
    if screenshots:
        screenshots.mkdir(parents=True, exist_ok=True)
    downloads = 0
    states = 0
    with sync_playwright() as playwright:
        options = {'headless': True}
        if os.environ.get('BROWSER_EXECUTABLE'):
            options['executable_path'] = os.environ['BROWSER_EXECUTABLE']
        browser = playwright.chromium.launch(**options)
        for width, height in [(1440, 1000), (390, 844)]:
            context = browser.new_context(viewport={'width': width, 'height': height}, accept_downloads=True)
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('console', lambda message: errors.append(message.text) if message.type == 'error' and 'favicon.ico' not in message.location.get('url', '') else None)
            for local in pages:
                expected = Page(local.read_text(encoding='utf-8'))
                response = page.goto(base+local.name, wait_until='networkidle', timeout=30000)
                require(response is not None and response.status == 200, f'HTTP failure: {local.name}')
                require(page.title() == expected.title, f'Wrong title: {local.name}')
                expect(page.locator('html')).to_have_attribute('lang', expected_language(local))
                require(page.locator('h1').count() == 1, f'Missing main heading: {local.name}')
                require(len(page.locator('main').inner_text()) > 100, f'Blank content: {local.name}')
                require(page.locator('vite-error-overlay').count() == 0, 'Framework error overlay')
                require(page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'Horizontal overflow: {local.name} at {width}')
                require('Arial' in page.locator('body').evaluate('(el) => getComputedStyle(el).fontFamily'), 'Stylesheet was not applied')
                if screenshots:
                    page.screenshot(path=str(screenshots/f'{width}-{local.stem}.png'), full_page=True)
                states += 1
            check_routing(page, base)
            for alias in aliases:
                target = Page(alias.read_text(encoding='utf-8')).redirect
                page.goto(base+alias.name)
                expect(page).to_have_url(base+target)
                require(page.locator('html').get_attribute('lang') == 'en', 'Legacy route did not reach English content')
            page.goto(base+'reproduce.html')
            page.locator('.toc a[href="#run"]').click()
            require(urlsplit(page.url).fragment == 'run', 'Contents anchor failed')
            page.locator('summary').first.click()
            require(page.locator('details').first.get_attribute('open') is not None, 'Practice answer did not open')
            for filename in ['technical-examples.zip','csv-validation-slides.pptx','study-guide.md','presentation-script.md','learning-plan.md']:
                with page.expect_download() as event:
                    page.locator(f'.downloads a[download][href="downloads/{filename}"]').click()
                download = event.value
                require(download.failure() is None, 'Browser download failed: '+filename)
                with tempfile.TemporaryDirectory() as directory:
                    target = Path(directory)/filename
                    download.save_as(target)
                    require(target.read_bytes() == (ROOT/'docs/blog/downloads'/filename).read_bytes(), 'Downloaded resource differs: '+filename)
                downloads += 1
            # This additionally verifies every downloadable resource over HTTP.
            for local in pages:
                for href in Page(local.read_text(encoding='utf-8')).links:
                    if href.startswith(('exemplos/', 'downloads/')):
                        response = page.request.get(base+href, timeout=30000)
                        require(response.status == 200, f'Resource HTTP error: {href}')
                        require(response.body() == (ROOT/'docs/blog'/href).read_bytes(), f'Resource mismatch: {href}')
            require(not errors, 'Browser errors: '+'; '.join(errors))
            context.close()
        browser.close()
    return {'status': 'passed', 'base_url': base, 'page_viewports': states,
            'browser_downloads': downloads, 'viewports': ['1440x1000', '390x844'],
            'flows': ['index-to-article', 'English and Portuguese content', 'language routing with query and fragment',
                      'legacy redirects', 'contents anchor', 'practice answer', 'ZIP, slides and guide download bytes']}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', help='Optional deployed blog URL; default serves docs locally.')
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    server = None
    try:
        if args.base_url:
            parsed = urlsplit(args.base_url)
            require(parsed.scheme == 'https' and parsed.hostname == 'mauriciotaguchi.com.br' and parsed.path.rstrip('/') == '/blog' and not parsed.query and not parsed.fragment and not parsed.username and not parsed.port, 'Unexpected deployed URL')
            base = args.base_url.rstrip('/')+'/'
        else:
            server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT/'docs')))
            Thread(target=server.serve_forever, daemon=True).start()
            base = f'http://127.0.0.1:{server.server_port}/blog/'
        print(json.dumps(exercise(base, args.screenshots), indent=2))
        return 0
    finally:
        if server:
            server.shutdown()
            server.server_close()


if __name__ == '__main__':
    raise SystemExit(main())
