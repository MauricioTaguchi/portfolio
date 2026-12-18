"""Local regression checks. No form submission to a remote address or mail client."""
import os
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
ADDRESS = "mauricioryotoitataguchi@gmail.com"
LABELS = {
    "pt": ("Copiar endereço de e-mail", "Endereço de e-mail copiado.", "manualmente", "Aviso de privacidade"),
    "en": ("Copy email address", "Email address copied.", "manually", "Privacy notice"),
    "ja": ("メールアドレスをコピー", "メールアドレスをコピーしました。", "手動", "個人情報の取り扱い"),
}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class ContactLanguageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (DOCS / "index.html").is_file():
            raise RuntimeError("Build the portfolio first.")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(DOCS)))
        cls.addClassCleanup(server.server_close)
        Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.shutdown)
        cls.base = f"http://127.0.0.1:{server.server_port}/"
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=os.environ.get("BROWSER_EXECUTABLE") or None)
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        context = self.browser.new_context(
            viewport={"width": 390, "height": 844}, locale="pt-BR", reduced_motion="reduce"
        )
        self.addCleanup(context.close)
        self.page = context.new_page()
        self.requests = []
        self.page.route("**/*", self.local_assets_only)

    def local_assets_only(self, route):
        self.requests.append(route.request.url)
        if route.request.url.startswith(self.base) and route.request.method == "GET":
            route.continue_()
        else:
            route.abort()
            self.fail("Unexpected external request or form submission")

    def start_draft(self):
        self.page.goto(self.base + "?lang=pt#contato")
        self.page.locator('input[name="name"]').fill("Ana Teste")
        self.page.locator('input[name="email"]').fill("ana@example.org")
        self.page.locator("select.contact-select").select_option("automation")
        self.body = self.page.locator("textarea[name=message]")
        self.submit = self.page.locator(".contact-submit")
        self.page.wait_for_load_state("networkidle")

    def test_validation_follows_the_current_language(self):
        self.start_draft()
        self.body.fill("      abcd      ")
        self.submit.click()
        portuguese = "Escreva pelo menos 10 caracteres, sem contar os espaços no início e no fim."
        expect(self.body).to_have_js_property("validationMessage", portuguese)
        for locale, text in [
            ("en", "Please enter at least 10 characters, excluding spaces at either end."),
            ("ja", "先頭と末尾の空白を除き、10文字以上入力してください。"),
            ("pt-BR", portuguese),
        ]:
            with self.subTest(locale=locale):
                self.page.locator(f'.language-switch button[lang="{locale}"]:visible').first.click()
                expect(self.page.locator("html")).to_have_attribute("lang", locale)
                expect(self.body).to_have_value("      abcd      ")
                expect(self.body).to_have_js_property("validationMessage", text)
                self.submit.click()
                expect(self.page.locator(".prepared-message")).to_have_count(0)
        self.body.fill("Agora o texto está completo.")
        expect(self.body).to_have_js_property("validationMessage", "")
        self.submit.click()
        expect(self.page.locator(".prepared-message")).to_be_visible()

    def test_prepared_draft_matches_the_email_link(self):
        self.start_draft()
        initial_url = self.page.url
        self.requests.clear()
        self.body.fill("Preciso conferir as vendas do mês.")
        self.submit.click()
        draft = self.page.locator(".prepared-message textarea").input_value()
        link = self.page.locator("a.open-email").get_attribute("href")
        fields = parse_qs(urlsplit(link).query)
        self.assertEqual(fields["subject"], ["Automação"])
        self.assertEqual(fields["body"], [draft])
        self.assertIn("vendas do mês", draft)
        self.assertIn("ana@example.org", draft)
        self.assertEqual(self.page.url, initial_url)
        self.assertEqual(self.page.evaluate("Object.keys(sessionStorage)"), [])
        self.assertEqual(self.page.evaluate("Object.entries(localStorage)"), [["portfolio-language-v1", "pt"]])
        self.assertEqual(self.requests, [])
        self.page.reload()
        expect(self.page.locator(".prepared-message")).to_have_count(0)
        expect(self.body).to_have_value("")

    def test_draft_can_be_copied_without_clipboard_permission(self):
        self.start_draft()
        self.page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: undefined})")
        self.body.fill("Mensagem de contato fictícia.")
        self.submit.click()
        prepared = self.page.locator(".prepared-message")
        prepared.locator("button").click()
        expect(prepared.get_by_role("alert")).to_contain_text("Copie o rascunho manualmente")
        text = prepared.locator("textarea")
        expect(text).to_be_focused()
        self.assertTrue(text.evaluate("t => t.selectionStart === 0 && t.selectionEnd === t.value.length"))

    def check_address(self, container, lang):
        label, confirmation, manual, _ = LABELS[lang]
        address = container.locator(".contact-email")
        expect(address).to_be_visible()
        expect(address).to_have_text(ADDRESS)
        button = container.get_by_role("button", name=label, exact=True)
        status = container.locator(".copy-status[role=status]")
        # Exercise success and permission denial without touching the system clipboard.
        self.page.evaluate("""() => {
            navigator.clipboard.writeText = async text => { window.copied = text };
        }""")
        button.press("Enter")
        expect(status).to_have_text(confirmation)
        self.assertEqual(self.page.evaluate("window.copied"), ADDRESS)
        self.page.evaluate("""() => {
            navigator.clipboard.writeText = async () => { throw new DOMException('Denied', 'NotAllowedError') };
        }""")
        button.click()
        expect(status).to_contain_text(manual)
        expect(address).to_be_focused()
        self.assertEqual(self.page.evaluate("window.getSelection().toString()"), ADDRESS)
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))

    def test_copy_address_and_find_privacy_notice(self):
        for width in (320, 390, 1440):
            self.page.set_viewport_size({"width": width, "height": 844})
            for lang, (_, _, _, privacy) in LABELS.items():
                with self.subTest(width=width, language=lang):
                    home = self.base + "?lang=" + lang
                    self.page.goto(home)
                    hero = self.page.locator(".hero-project-links")
                    expect(hero.locator(".contact-email")).to_be_in_viewport()
                    self.check_address(hero, lang)
                    self.check_address(self.page.locator("#contato"), lang)
                    notice = self.page.get_by_role("region", name=privacy)
                    self.page.locator(".privacy-note").get_by_role("link", name=privacy).click()
                    expect(notice).to_be_in_viewport()
                    expect(notice).to_contain_text("GitHub Pages")
                    expect(notice).to_contain_text("Gmail")
                    expect(notice.locator("a")).to_have_attribute("href", "mailto:" + ADDRESS)
                    hero.locator('a[href*="reconciliation/"]').click()
                    expect(self.page.locator("#review-contact")).to_have_attribute(
                        "href", f"mailto:{ADDRESS}?subject=DataFlow%20-%20Reconciliation"
                    )
                    self.check_address(self.page.locator("main"), lang)
                    self.page.get_by_role("link", name=privacy).click()
                    expect(self.page).to_have_url(home + "#privacidade")
                    expect(notice).to_be_in_viewport()


if __name__ == "__main__":
    unittest.main()
