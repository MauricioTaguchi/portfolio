"""Publish consistent English and Portuguese résumés from supplied career facts."""
from __future__ import annotations
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, KeepTogether

rl_config.invariant = 1
SITE = 'https://mauriciotaguchi.com.br/'
PDFS = {'en': 'mauricio-taguchi-resume.pdf', 'pt': 'mauricio-taguchi-curriculo-pt.pdf'}
RECONCILIATION = SITE + 'demos/reconciliation/'
LABELS = {
    'en': ['PROFILE', 'TECHNICAL SKILLS', 'PROFESSIONAL EXPERIENCE', 'SELECTED PERSONAL PROJECTS', 'EDUCATION', 'COMPLETED COURSES AND MODULES', 'LANGUAGES'],
    'pt': ['PERFIL', 'COMPETÊNCIAS TÉCNICAS', 'EXPERIÊNCIA PROFISSIONAL', 'PROJETOS PESSOAIS SELECIONADOS', 'FORMAÇÃO', 'CURSOS E MÓDULOS CONCLUÍDOS', 'IDIOMAS'],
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


def build_resumes(root: Path, page: Callable) -> None:
    out = root / 'public/resume'
    out.mkdir(parents=True, exist_ok=True)
    for language, filename in PDFS.items():
        source = 'resume.json' if language == 'en' else 'resume-pt.json'
        r = json.loads((root / 'content/hiring' / source).read_text(encoding='utf-8'))
        labels = LABELS[language]
        body = ParagraphStyle('body', fontName='Helvetica', fontSize=10, leading=13.2,
                              textColor=colors.HexColor('#212735'), spaceAfter=2.8)
        small = ParagraphStyle('small', parent=body, fontSize=9.2, leading=12, spaceAfter=2.5)
        bullet = ParagraphStyle('bullet', parent=body, leftIndent=10, firstLineIndent=-10)
        entry = ParagraphStyle('entry', parent=body, spaceBefore=6)
        heading = ParagraphStyle('heading', parent=body, fontName='Helvetica-Bold', fontSize=10,
                                 leading=12, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor('#233de5'))
        name = ParagraphStyle('name', parent=body, fontName='Helvetica-Bold', fontSize=20,
                              leading=24, spaceAfter=2.3)
        escape = html.escape
        def para(text: str, style=body) -> Paragraph:
            return Paragraph(text, style)
        def link(label: str, url: str) -> str:
            return f'<link href="{escape(url, quote=True)}" color="#233de5">{escape(label)}</link>'
        story = [para(escape(r['name']), name), para('<b>' + escape(r['headline']) + '</b>'),
                 para(escape(r['location']), small),
                 para(link(r['email'], 'mailto:' + r['email']) + ' | ' + ' | '.join(
                     link(k, localized(v, language) if v.startswith(SITE) else v) for k, v in r['links'].items()), small)]
        story += [para(labels[0], heading), para(escape(r['summary']))]
        story.append(para(labels[1], heading))
        for label, text in r['skills']:
            story.append(para('<b>' + escape(label) + '</b> · ' + escape(text)))
        story.append(para(labels[2], heading))
        for ex in r['experience']:
            story.append(para('<b>' + escape(ex['role']) + '</b> | ' + escape(ex['organization']), entry))
            story.append(para(escape(ex['dates']), small))
            for text in ex['bullets']:
                story.append(para('•&#160;&#160;' + escape(text), bullet))
            if example := ex.get('example'):
                story.append(para(link(example, localized(RECONCILIATION, language)), small))
        story.append(para(labels[3], heading))
        for project in r['projects']:
            story.append(KeepTogether([
                para('<b>' + escape(project['name']) + '</b>', entry),
                para(escape(project['text'])),
                para(' · '.join(link(label, url) for label, url in project_links(project, language)), small),
            ]))
        com = r['communication']
        story.append(para('<b>' + link(com['label'], com['url']) + '</b> · ' + escape(com['text']), small))
        story += [para(labels[4], heading), para(escape(r['education']))]
        story.append(para(labels[5], heading))
        for item in r['training']:
            story.append(para('•&#160;&#160;' + escape(item), small))
        story += [para(labels[6], heading), para(escape(r['languages']))]
        doc = SimpleDocTemplate(str(out / filename), pagesize=A4, leftMargin=42, rightMargin=42,
                                topMargin=30, bottomMargin=31, title=('Maurício Taguchi - Data Analyst Résumé' if language == 'en' else 'Maurício Taguchi - Currículo de Analista de Dados'),
                                author=r['name'], creator='Maurício Taguchi', subject=r['headline'], pageCompression=1)
        revision = datetime.fromisoformat(r['revised']).astimezone(timezone.utc)
        def footer(canvas, document):
            canvas.setAuthor(r['name']); canvas.setCreator('Maurício Taguchi')
            canvas.setProducer('Maurício Taguchi')
            canvas.setDateFormatter(lambda *_: revision.strftime('D:%Y%m%d%H%M%SZ'))
            canvas.setFillColor(colors.HexColor('#233de5')); canvas.setFont('Helvetica-Bold', 9)
            canvas.drawString(42, 18, 'TM.')
            canvas.setFillColor(colors.HexColor('#555b65')); canvas.setFont('Helvetica', 8)
            canvas.drawRightString(A4[0] - 42, 18, 'mauriciotaguchi.com.br')
        doc.build(story, onFirstPage=footer, onLaterPages=footer)
        remove_pdf_comments(out / filename)
    build_resume_html(root, page)
    print('Built English and Portuguese résumés, with selected courses and consistent career facts.')


HTML_LABELS = {
    'en': {
        'title': 'Resume', 'description': 'Data analysis experience, selected training, personal projects and English or Portuguese resume downloads.',
        'eyebrow': 'DATA ANALYTICS & BUSINESS INTELLIGENCE', 'switch': 'Resume language',
        'downloads': 'English and Portuguese PDF downloads', 'pdf_en': 'Download resume (PDF)',
        'pdf_pt': 'Portuguese resume (PDF)', 'email': 'Email me',
        'skills': 'Technical skills', 'experience': 'Professional experience',
        'projects': 'Selected personal projects', 'code': 'Source code', 'case': 'Case study', 'demo': 'Interactive demo',
        'education': 'Education', 'training': 'Completed courses and modules', 'languages': 'Languages',
    },
    'pt': {
        'title': 'Currículo', 'description': 'Experiência em análise de dados, formação, projetos e currículo para baixar em inglês ou português.',
        'eyebrow': 'ANÁLISE DE DADOS E BUSINESS INTELLIGENCE', 'switch': 'Idioma do currículo',
        'downloads': 'Currículo em PDF', 'pdf_en': 'Baixar currículo em inglês (PDF)',
        'pdf_pt': 'Baixar currículo em português (PDF)', 'email': 'Enviar e-mail',
        'skills': 'Competências técnicas', 'experience': 'Experiência profissional',
        'projects': 'Projetos pessoais selecionados', 'code': 'Código-fonte', 'case': 'Estudo de caso', 'demo': 'Demonstração interativa',
        'education': 'Formação', 'training': 'Cursos e módulos concluídos', 'languages': 'Idiomas',
    },
    'ja': {
        'title': '履歴書', 'description': 'データ分析の職歴、スキル、学歴、個人プロジェクトを紹介します。英語版とポルトガル語版の履歴書をPDFでダウンロードできます。',
        'eyebrow': 'データ分析とビジネスインテリジェンス', 'switch': '履歴書の表示言語',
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
        project = {**source, **translated}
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
    parts = [
        f'<nav class="resume-languages" aria-label="{labels["switch"]}">' + ' · '.join(choices) + '</nav>',
        f'<div class="eyebrow">{escape(labels["eyebrow"])}</div>',
        f'<h1>{escape(resume["name"])}</h1><p class="lead" style="text-wrap:balance">{headline}</p>',
        f'<p>{escape(resume["location"])}</p><p class="small">{labels["downloads"]}</p>',
        '<div class="actions">',
        *downloads,
        f'<a class="button secondary" href="mailto:{escape(resume["email"])}">{labels["email"]}</a></div>',
        f'<p>{escape(resume["summary"])}</p>', heading('skills'),
    ]
    for label, value in resume['skills']:
        parts.append(f'<p><strong>{escape(label)}</strong> · {escape(value)}</p>')
    parts.append(heading('experience'))
    for job in resume['experience']:
        parts.extend([f'<h3>{escape(job["role"])} | {escape(job["organization"])}</h3>',
                      f'<p>{escape(job["dates"])}</p>', items(job['bullets'])])
        if example := job.get('example'):
            parts.append('<p>' + link(localized(RECONCILIATION, language), example) + '</p>')
    parts.append(heading('projects'))
    for project in resume['projects']:
        parts.extend(['<h3>' + escape(project['name']) + '</h3>',
                      f'<p>{escape(project["text"])}</p>'])
        links = [link(url, label) for label, url in project_links(project, language)]
        parts.append('<p>' + ' · '.join(links) + '</p>')
    writing = resume['communication']
    parts.extend(['<p><strong>' + link(writing['url'], writing['label']) + '</strong> · ' + escape(writing['text']) + '</p>',
                  heading('education'), '<p>' + escape(resume['education']) + '</p>',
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
                    alternate_pages={'en': 'resume/?lang=en', 'pt-BR': 'resume/?lang=pt', 'ja': 'resume/?lang=ja'})
    (root / 'public/resume/index.html').write_text(document, encoding='utf-8')
