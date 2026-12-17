"""Check localized resume downloads and the examples linked from each edition."""
import html
import re
import unittest
from pathlib import Path

RESUME = Path(__file__).resolve().parents[1] / 'public/resume'
EN = 'mauricio-taguchi-resume.pdf'
PT = 'mauricio-taguchi-curriculo-pt.pdf'


class ResumeNavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        page = (RESUME / 'index.html').read_text(encoding='utf-8')
        cls.editions = {'en': page.partition('<template')[0]}
        cls.editions.update(re.findall(r'<template id="resume-(\w+)"[^>]*>(.*?)</template>', page, re.S))

    def test_local_download_comes_first(self):
        for language, expected in [('en', [EN, PT]), ('pt', [PT, EN]), ('ja', [EN, PT])]:
            with self.subTest(language=language):
                self.assertEqual(re.findall(r'href="([^"]+\.pdf)"', self.editions[language]), expected)

    def test_examples_keep_language_and_comparable_quarter(self):
        for language, filename in [('en', EN), ('pt', PT), ('ja', None)]:
            with self.subTest(language=language):
                body = html.unescape(self.editions[language])
                urls = [f'demos/reconciliation/?lang={language}',
                        f'case-studies/brazil-income.html?lang={language}',
                        f'demos/income/?lang={language}&quarter=202601',
                        f'demos/dataflow/?lang={language}&case=sales-replay',
                        'blog/index-pt.html' if language == 'pt' else 'blog/']
                for path in urls:
                    url = 'https://mauriciotaguchi.com.br/' + path
                    self.assertIn(f'href="{url}"', body)
                    if filename:
                        self.assertIn(b'(' + url.encode('ascii') + b')', (RESUME / filename).read_bytes())

    def test_personal_example_follows_fipe_reference(self):
        bulletin = 'https://downloads.fipe.org.br/publicacoes/boletim-salariometro-202407.pdf#page=20'
        for language, heading in [('en', 'Selected personal projects'),
                                  ('pt', 'Projetos pessoais selecionados'),
                                  ('ja', '主な個人プロジェクト')]:
            with self.subTest(language=language):
                body = self.editions[language]
                experience, separator, projects = body.partition(f'<h2>{heading}</h2>')
                self.assertTrue(separator)
                self.assertIn(f'href="{bulletin}"', experience)
                self.assertNotIn('demos/reconciliation/', experience)
                self.assertLess(projects.index('demos/reconciliation/'), projects.index('demos/income/'))
                if language != 'ja':
                    document = (RESUME / (PT if language == 'pt' else EN)).read_bytes()
                    self.assertIn(b'(' + bulletin.encode('ascii') + b')', document)
                    self.assertEqual(len(re.findall(rb'/Type\s*/Page\b', document)), 1)
