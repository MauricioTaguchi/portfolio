"""Publish consistent English and Portuguese résumés from supplied career facts."""
from __future__ import annotations
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import registerFont, stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

SITE = 'https://mauriciotaguchi.com.br/'
PDFS = {'en': 'mauricio-taguchi-resume.pdf', 'pt': 'mauricio-taguchi-curriculo-pt.pdf'}
RECONCILIATION = SITE + 'demos/reconciliation/'
FIPE_BULLETIN = 'https://downloads.fipe.org.br/publicacoes/boletim-salariometro-202407.pdf#page=20'
PDF_LABELS = {
    'en': {
        'experience': 'EXPERIENCE', 'projects': 'PERSONAL PROJECTS', 'skills': 'TOOLS',
        'education': 'EDUCATION AND LANGUAGES',
        'income': ['Power BI study', 'Revised dashboard', 'Source code'],
        'dataflow': ['DataFlow', 'Sales simulation', 'DataFlow code', 'Brazilian retail'],
    },
    'pt': {
        'experience': 'EXPERIÊNCIA', 'projects': 'PROJETOS PESSOAIS', 'skills': 'FERRAMENTAS',
        'education': 'FORMAÇÃO E IDIOMAS',
        'income': ['Estudo em Power BI', 'Painel com a série revisada', 'Código-fonte'],
        'dataflow': ['DataFlow', 'Vendas simuladas', 'Código-fonte', 'Varejo brasileiro'],
    },
}


def localized(url, language):
    return f'{url}?lang={language}'


def remove_pdf_comments(path):
    # Leave the binary marker and byte offsets of the cross-reference table intact.
    content = path.read_bytes()
    cleaned = re.sub(rb'(?im)^(%\S*) \S+ generated PDF document[^\r\n]*',
                     lambda match: match[1].ljust(len(match[0])), content)
    path.write_bytes(cleaned)


def project_links(project, language):
    labels = HTML_LABELS[language]
    demo = localized(project['demo'], language)
    if project['demo'].endswith('/income/'):
        # Open the revised series at the same quarter used in the archived study.
        demo += '&quarter=202601'
    elif project['demo'].endswith('/dataflow/'):
        # Start with the sample used in the project description.
        demo += '&case=sales-replay'
    yield project.get('case_label', labels['case']), localized(project['url'], language)
    yield project.get('demo_label', labels['demo']), demo
    yield labels['code'], project['repo']
    if study := project.get('retail_study'):
        yield study['label'], study['url']


def print_links(project, language, key):
    """Use compact labels for the same destinations in both editions."""
    return [(label, url) for label, (_, url) in
            zip(PDF_LABELS[language][key], project_links(project, language), strict=True)]


def build_resume_pdf(path: Path, resume: dict, language: str) -> None:
    """Keep the two printed editions on one page, independent of host fonts."""
    labels = PDF_LABELS[language]
    short = resume['print']
    width, height = A4
    left, right = 42, width - 42
    regular, bold = 'Vera', 'VeraBd'
    registerFont(TTFont(regular, 'Vera.ttf'))
    registerFont(TTFont(bold, 'VeraBd.ttf'))
    ink, body, muted, blue = '#172233', '#26364A', '#47566B', '#2346B0'
    pdf = Canvas(str(path), pagesize=A4, lang='pt-BR' if language == 'pt' else 'en',
                 invariant=1, pageCompression=1)
    pdf.setTitle(f'Maurício Taguchi | {resume["headline"]}')
    pdf.setAuthor(resume['name'])
    pdf.setCreator('Maurício Taguchi')
    pdf.setProducer('Maurício Taguchi')
    pdf.setSubject(resume['summary'])
    revision = datetime.fromisoformat(resume['revised']).astimezone(timezone.utc)
    pdf.setDateFormatter(lambda *_: revision.strftime('D:%Y%m%d%H%M%SZ'))

    # Positions are baselines measured in points from the top of the sheet.
    def draw(text, y, font=regular, size=11, color=ink, x=left):
        end = x + stringWidth(text, font, size)
        if end > right + 0.1 or y > height - 30:
            raise ValueError(f'{path.name} exceeds the page margins at {text!r}')
        pdf.setFont(font, size)
        pdf.setFillColor(colors.HexColor(color))
        pdf.drawString(x, height - y, text)
        return end

    def links(entries, y, size=9.5, gap=20):
        x = left
        for label, url in entries:
            end = draw(label, y, regular, size, blue, x)
            pdf.setLineWidth(0.37)
            pdf.setStrokeColor(colors.HexColor('#748CD4'))
            pdf.line(x, height - y - 1.8, end, height - y - 1.8)
            pdf.linkURL(url, (x, height - y - 3.5, end, height - y + size), thickness=0)
            x = end + gap

    def paragraph(text, y, size=10.05):
        for line in simpleSplit(text, regular, size, right - left):
            draw(line, y, regular, size, body)
            y += size * 1.5
        return y

    def heading(text, y, aside=None, size=10.7, color=ink):
        end = draw(text, y, bold, size, color)
        if aside:
            x = right - stringWidth(aside, regular, 9.1)
            if x - end < 10:
                raise ValueError(f'{path.name} has an overlapping heading at {text!r}')
            draw(aside, y, regular, 9.1, muted, x)
        return y + 17.2

    def section(key, y):
        end = draw(labels[key], y, bold, 10.5, blue)
        pdf.setLineWidth(0.5)
        pdf.setStrokeColor(colors.HexColor('#C8D1E3'))
        pdf.line(end + 12, height - y + 3.7, right, height - y + 3.7)
        return y + 21.5

    draw(resume['name'], 55, bold, 24)
    heading(resume['headline'], 77, short['location'], 13, blue)
    contacts = [(resume['email'], 'mailto:' + resume['email'])]
    contacts += [(label, localized(url, language) if url == SITE else url)
                 for label, url in resume['links'].items() if url != SITE + 'case-studies/']
    links(contacts, 98)
    y = paragraph(resume['summary'], 127, 10.4)

    freelance, fipe = resume['experience']
    y = section('experience', y + 21)
    y = heading(freelance['role'], y, short['freelance_dates'])
    y = paragraph(' '.join(freelance['bullets']), y)
    y = heading(fipe['organization'], y + 11, short['fipe_dates'])
    draw(fipe['role'], y, regular, 9.8, muted)
    y = paragraph(short['fipe'][0], y + 19)
    y = paragraph(short['fipe'][1], y + 4)
    links([(fipe['source_label'], FIPE_BULLETIN)], y + 3)

    example = resume['reconciliation']
    income, dataflow = resume['projects']
    y = section('projects', y + 39)
    y = heading(example['name'], y)
    y = paragraph(example['text'], y)
    links([(example['demo_label'], localized(RECONCILIATION, language))], y + 1)
    y = heading(income['name'], y + 31)
    y = paragraph(income['text'], y)
    links(print_links(income, language, 'income'), y + 1)

    y = section('skills', y + 37)
    y = paragraph(short['skills'], y)
    y = section('education', y + 17)
    y = heading(short['education'], y, short['degree'])
    y = paragraph(resume['training'][0], y)
    y = paragraph(resume['languages'], y + 2)

    # Keep supporting work accessible without crowding the two featured projects.
    more = [(label, localized(url, language)) for label, url in resume['links'].items()
            if url == SITE + 'case-studies/']
    more += print_links(dataflow, language, 'dataflow')
    more.append((resume['communication']['label'], resume['communication']['url']))
    if y > height - 63:
        raise ValueError(f'{path.name} has no room for the supporting links')
    pdf.setLineWidth(0.5)
    pdf.setStrokeColor(colors.HexColor('#C8D1E3'))
    pdf.line(left, 56, right, 56)
    links(more, height - 38, size=8.7, gap=12)
    pdf.showPage()
    pdf.save()
    remove_pdf_comments(path)


def build_resumes(root: Path, page: Callable) -> None:
    out = root / 'public/resume'
    out.mkdir(parents=True, exist_ok=True)
    for language, filename in PDFS.items():
        source = 'resume.json' if language == 'en' else 'resume-pt.json'
        resume = json.loads((root / 'content/hiring' / source).read_text(encoding='utf-8'))
        build_resume_pdf(out / filename, resume, language)
    build_resume_html(root, page)
    print('Built one-page English and Portuguese résumés and a trilingual web edition.')


HTML_LABELS = {
    'en': {
        'title': 'Resume', 'description': 'Data analysis experience, selected training, personal projects and English or Portuguese resume downloads.',
        'switch': 'Resume language',
        'downloads': 'English and Portuguese PDF downloads', 'pdf_en': 'Download resume (PDF)',
        'pdf_pt': 'Portuguese resume (PDF)', 'email': 'Email me',
        'skills': 'Technical skills', 'experience': 'Professional experience',
        'projects': 'Selected personal projects', 'code': 'Source code', 'case': 'Case study', 'demo': 'Interactive demo',
        'education': 'Education', 'training': 'Completed courses and modules', 'languages': 'Languages',
    },
    'pt': {
        'title': 'Currículo', 'description': 'Experiência em análise de dados, formação, projetos e currículo para baixar em inglês ou português.',
        'switch': 'Idioma do currículo',
        'downloads': 'Currículo em PDF', 'pdf_en': 'Baixar currículo em inglês (PDF)',
        'pdf_pt': 'Baixar currículo em português (PDF)', 'email': 'Enviar e-mail',
        'skills': 'Competências técnicas', 'experience': 'Experiência profissional',
        'projects': 'Projetos pessoais selecionados', 'code': 'Código-fonte', 'case': 'Estudo de caso', 'demo': 'Demonstração interativa',
        'education': 'Formação', 'training': 'Cursos e módulos concluídos', 'languages': 'Idiomas',
    },
    'ja': {
        'title': '履歴書', 'description': 'データ分析の職歴、スキル、学歴、個人プロジェクトを紹介します。英語版とポルトガル語版の履歴書をPDFでダウンロードできます。',
        'switch': '履歴書の表示言語',
        'downloads': '履歴書PDFのダウンロード', 'pdf_en': '英語版をダウンロード（PDF）',
        'pdf_pt': 'ポルトガル語版をダウンロード（PDF）', 'email': 'メールで連絡する',
        'skills': '技術スキル', 'experience': '職歴', 'projects': '主な個人プロジェクト',
        'code': 'GitHubでソースコードを見る', 'case': '事例を読む', 'demo': 'デモを操作する',
        'education': '学歴', 'training': '修了した講座とモジュール', 'languages': '言語',
    },
}


def japanese_resume(english: dict, translation: dict) -> dict:
    """Reuse the contact details and project links from the canonical résumé."""
    result = {**english, **translation}
    result['communication'] = {**english['communication'], **translation['communication']}
    projects = []
    for source, translated in zip(english['projects'], translation['projects'], strict=True):
        project = {key: source[key] for key in ('url', 'demo', 'repo')}
        project.update(translated)
        if study := source.get('retail_study'):
            project['retail_study'] = {**study, 'label': translated['retail_label']}
        projects.append(project)
    result['projects'] = projects
    return result


def resume_body(resume: dict, language: str) -> str:
    labels = HTML_LABELS[language]
    escape = html.escape
    def heading(key):
        return '<h2>' + labels[key] + '</h2>'
    def link(url, text):
        return f'<a href="{escape(url, quote=True)}">{escape(text)}</a>'
    def items(values):
        return '<ul>' + ''.join('<li>' + escape(value) + '</li>' for value in values) + '</ul>'

    choices = []
    for lang, tag, name in [('en', 'en', 'English'), ('pt', 'pt-BR', 'Português'), ('ja', 'ja', '日本語')]:
        current = ' aria-current="page"' if lang == language else ''
        choices.append(f'<a lang="{tag}" hreflang="{tag}" href="?lang={lang}"{current}>{name}</a>')
    downloads = []
    for index, lang in enumerate(('pt', 'en') if language == 'pt' else ('en', 'pt')):
        style = 'button secondary' if index else 'button'
        tag = 'pt-BR' if lang == 'pt' else lang
        downloads.append(f'<a class="{style}" href="{PDFS[lang]}" hreflang="{tag}" download>{labels["pdf_" + lang]}</a>')
    headline = escape(resume["headline"]).replace('Power BI', 'Power&nbsp;BI')
    freelance, fipe = resume['experience']
    example = resume['reconciliation']
    social = [link(resume['links'][name], name) for name in ('GitHub', 'LinkedIn')]
    parts = [
        f'<nav class="resume-languages case-languages" aria-label="{labels["switch"]}">' + ''.join(choices) + '</nav>',
        f'<h1>{escape(resume["name"])}</h1><p class="role"><strong>{headline}</strong></p>',
        f'<p class="location">{escape(resume["location"])}</p>',
        f'<p class="summary">{escape(resume["summary"])}</p>',
        f'<div class="actions" role="group" aria-label="{labels["downloads"]}">',
        *downloads,
        f'<a class="button secondary" href="mailto:{escape(resume["email"])}">{labels["email"]}</a>',
        *social, '</div>',
        heading('experience'),
        f'<h3>{escape(freelance["role"])}</h3><p class="dates">{escape(freelance["dates"])}</p>',
        '<p>' + (' ' if language != 'ja' else '').join(map(escape, freelance['bullets'])) + '</p>',
        f'<h3>{escape(fipe["organization"])}</h3>',
        f'<p class="dates">{escape(fipe["role"])} · {escape(fipe["dates"])}</p>',
        items(fipe['bullets']),
        '<p>' + link(FIPE_BULLETIN, fipe['source_label']) + '</p>',
        heading('projects'),
        f'<h3>{escape(example["name"])}</h3><p>{escape(example["text"])}</p>',
        '<p>' + link(localized(RECONCILIATION, language), example['demo_label']) + '</p>',
    ]
    for project in resume['projects']:
        parts.extend(['<h3>' + escape(project['name']) + '</h3>',
                      f'<p>{escape(project["text"])}</p>'])
        if details := project.get('details'):
            parts.append('<p>' + escape(details) + '</p>')
        links = [link(url, label) for label, url in project_links(project, language)]
        parts.append('<p>' + ' · '.join(links) + '</p>')
    writing = resume['communication']
    parts.append('<p><strong>' + link(writing['url'], writing['label']) + '</strong> · ' + escape(writing['text']) + '</p>')
    parts.append(heading('skills'))
    for label, value in resume['skills']:
        parts.append(f'<p><strong>{escape(label)}</strong> · {escape(value)}</p>')
    parts.extend([heading('education'), '<p>' + escape(resume['education']) + '</p>',
                  heading('training'), items(resume['training']),
                  heading('languages'), '<p>' + escape(resume['languages']) + '</p>'])
    return ''.join(parts)


def build_resume_html(root: Path, page: Callable) -> None:
    source_dir = root / 'content/hiring'
    def load(filename):
        return json.loads((source_dir / filename).read_text(encoding='utf-8'))
    english = load('resume.json')
    body = resume_body(english, 'en')
    for lang, resume in [('pt', load('resume-pt.json')), ('ja', japanese_resume(english, load('resume-ja.json')))]:
        labels = HTML_LABELS[lang]
        body += (f'<template id="resume-{lang}" data-title="{html.escape(labels["title"])}" '
                 f'data-description="{html.escape(labels["description"], quote=True)}">'
                 f'{resume_body(resume, lang)}</template>')
    body += '<script src="/resume/language.js" defer></script>'
    labels = HTML_LABELS['en']
    document = page(labels['title'], labels['description'], body, 'resume/',
                    extra_css='<link rel="stylesheet" href="/case-studies/case-i18n.css">'
                              '<link rel="stylesheet" href="/resume/resume.css">',
                    alternate_pages={'en': 'resume/?lang=en', 'pt-BR': 'resume/?lang=pt', 'ja': 'resume/?lang=ja'})
    (root / 'public/resume/index.html').write_text(document, encoding='utf-8')
