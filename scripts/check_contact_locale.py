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
        self.page.route("**/*", lambda route: route.continue_()
                        if route.request.url.startswith(self.base) and route.request.method == "GET"
                        else route.abort())
        self.page.goto(self.base + "?lang=pt")
        self.page.locator('input[name="name"]').fill("Ana Teste")
        self.page.locator('input[name="email"]').fill("ana@example.org")
        self.page.locator("select.contact-select").select_option("automation")
        self.body = self.page.locator("textarea[name=message]")
        self.submit = self.page.locator(".contact-submit")

    def test_validation_follows_the_current_language(self):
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
        self.body.fill("Preciso conferir as vendas do mês.")
        self.submit.click()
        draft = self.page.locator(".prepared-message textarea").input_value()
        link = self.page.locator("a.open-email").get_attribute("href")
        fields = parse_qs(urlsplit(link).query)
        self.assertEqual(fields["subject"], ["Automação"])
        self.assertEqual(fields["body"], [draft])
        self.assertIn("vendas do mês", draft)
        self.assertIn("ana@example.org", draft)


if __name__ == "__main__":
    unittest.main()
