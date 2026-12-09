"""Publish consistent English and Portuguese résumés from supplied career facts."""
from __future__ import annotations
import html
import json
from pathlib import Path
from typing import Callable
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, KeepTogether

rl_config.invariant = 1
LABELS = {
    'en': ['PROFILE', 'TECHNICAL SKILLS', 'PROFESSIONAL EXPERIENCE', 'SELECTED PERSONAL PROJECTS', 'EDUCATION', 'SELECTED TRAINING', 'LANGUAGES'],
    'pt': ['PERFIL', 'COMPETÊNCIAS TÉCNICAS', 'EXPERIÊNCIA PROFISSIONAL', 'PROJETOS PESSOAIS SELECIONADOS', 'FORMAÇÃO', 'FORMAÇÃO COMPLEMENTAR', 'IDIOMAS'],
}

def build_resumes(root: Path, page: Callable) -> None:
    out = root / 'public/resume'
    out.mkdir(parents=True, exist_ok=True)
    for language, filename, source in [
        ('en', 'mauricio-taguchi-resume.pdf', 'resume.json'),
        ('pt', 'mauricio-taguchi-curriculo-pt.pdf', 'resume-pt.json'),
    ]:
        r = json.loads((root / 'content/hiring' / source).read_text(encoding='utf-8'))
        labels = LABELS[language]
        body = ParagraphStyle('body', fontName='Helvetica', fontSize=10, leading=12.7,
                              textColor=colors.HexColor('#212735'), spaceAfter=2.3)
        small = ParagraphStyle('small', parent=body, fontSize=9.2, leading=11.6, spaceAfter=2)
        heading = ParagraphStyle('heading', parent=body, fontName='Helvetica-Bold', fontSize=10,
                                 leading=12, spaceBefore=6, spaceAfter=3, textColor=colors.HexColor('#233de5'))
        name = ParagraphStyle('name', parent=body, fontName='Helvetica-Bold', fontSize=20,
                              leading=24, spaceAfter=2.3)
        escape = html.escape
        def para(text: str, style=body) -> Paragraph:
            return Paragraph(text, style)
        def link(label: str, url: str) -> str:
            return f'<link href="{escape(url, quote=True)}" color="#233de5">{escape(label)}</link>'
        story = [para(escape(r['name']), name), para('<b>' + escape(r['headline']) + '</b>'),
                 para(escape(r['location']), small),
                 para(link(r['email'], 'mailto:' + r['email']) + ' | ' + ' | '.join(link(k, v) for k, v in r['links'].items()), small)]
        story += [para(labels[0], heading), para(escape(r['summary']))]
        story.append(para(labels[1], heading))
        for label, text in r['skills']:
            story.append(para('<b>' + escape(label) + ':</b> ' + escape(text)))
        story.append(para(labels[2], heading))
        for ex in r['experience']:
            story.append(para('<b>' + escape(ex['role']) + '</b> | ' + escape(ex['organization'])))
            story.append(para(escape(ex['dates']), small))
            for text in ex['bullets']:
                story.append(para('• ' + escape(text)))
        story.append(para(labels[3], heading))
        def project_links(project):
            case = 'Case study' if language == 'en' else 'Estudo de caso'
            code = 'Source code' if language == 'en' else 'Código-fonte'
            if project['demo'].endswith('/income/'):
                demo = 'Interactive dashboard' if language == 'en' else 'Dashboard interativo'
            else:
                demo = 'Interactive demo' if language == 'en' else 'Demonstração interativa'
            links = [link(case, project['url']), link(demo, project['demo']), link(code, project['repo'])]
            if study := project.get('retail_study'):
                links.insert(0, link(study['label'], study['url']))
            return ' · '.join(links)
        for project in r['projects']:
            story.append(KeepTogether([
                para('<b>' + escape(project['name']) + '</b>'),
                para(escape(project['text'])), para(project_links(project), small),
            ]))
        com = r['communication']
        story.append(para('<b>' + link(com['label'], com['url']) + ':</b> ' + escape(com['text']), small))
        story += [para(labels[4], heading), para(escape(r['education']))]
        story.append(para(labels[5], heading))
        for item in r['training']:
            story.append(para('• ' + escape(item), small))
        story += [para(labels[6], heading), para(escape(r['languages']))]
        doc = SimpleDocTemplate(str(out / filename), pagesize=A4, leftMargin=42, rightMargin=42,
                                topMargin=30, bottomMargin=31, title=('Maurício Taguchi - Data Analyst Résumé' if language == 'en' else 'Maurício Taguchi - Currículo de Analista de Dados'),
                                author=r['name'], creator='Maurício Taguchi', subject=r['headline'], pageCompression=1)
        def footer(canvas, document):
            canvas.setAuthor(r['name']); canvas.setCreator('Maurício Taguchi')
            canvas.setFillColor(colors.HexColor('#233de5')); canvas.setFont('Helvetica-Bold', 9)
            canvas.drawString(42, 18, 'TM.')
            canvas.setFillColor(colors.HexColor('#555b65')); canvas.setFont('Helvetica', 8)
            canvas.drawRightString(A4[0] - 42, 18, 'mauriciotaguchi.com.br')
        doc.build(story, onFirstPage=footer, onLaterPages=footer)
    build_resume_html(root, page)
    print('Built English and Portuguese résumés, with selected courses and consistent career facts.')


HTML_LABELS = {
    'en': {
        'title': 'Resume', 'description': 'Data analysis experience, selected training, personal projects and English or Portuguese resume downloads.',
        'eyebrow': 'DATA ANALYTICS & BUSINESS INTELLIGENCE', 'switch': 'Resume language',
        'downloads': 'English and Portuguese PDF downloads', 'pdf_en': 'Download resume (PDF)',
        'pdf_pt': 'Portuguese resume (PDF)', 'email': 'Email me',
        'skills': 'Technical skills', 'experience': 'Professional experience',
        'projects': 'Selected personal projects', 'code': 'Source repository', 'demo': 'Interactive demonstration',
        'education': 'Education', 'training': 'Selected training', 'languages': 'Languages',
        'note': 'Listed as completed courses and modules, not as a Microsoft professional certification.',
    },
    'pt': {
        'title': 'Currículo', 'description': 'Experiência em análise de dados, formação, projetos e currículo para baixar em inglês ou português.',
        'eyebrow': 'ANÁLISE DE DADOS E BUSINESS INTELLIGENCE', 'switch': 'Idioma do currículo',
        'downloads': 'Currículo em PDF', 'pdf_en': 'Baixar currículo em inglês (PDF)',
        'pdf_pt': 'Baixar currículo em português (PDF)', 'email': 'Enviar e-mail',
        'skills': 'Competências técnicas', 'experience': 'Experiência profissional',
        'projects': 'Projetos pessoais selecionados', 'code': 'Repositório no GitHub', 'demo': 'Demonstração interativa',
        'education': 'Formação', 'training': 'Formação complementar', 'languages': 'Idiomas',
        'note': 'Os cursos e módulos listados foram concluídos. A certificação profissional da Microsoft é uma qualificação distinta.',
    },
    'ja': {
        'title': '履歴書', 'description': 'データ分析の職歴、スキル、学歴、個人プロジェクトを紹介します。英語版とポルトガル語版の履歴書をPDFでダウンロードできます。',
        'eyebrow': 'データ分析とビジネスインテリジェンス', 'switch': '履歴書の表示言語',
        'downloads': '履歴書PDFのダウンロード', 'pdf_en': '英語版をダウンロード（PDF）',
        'pdf_pt': 'ポルトガル語版をダウンロード（PDF）', 'email': 'メールで連絡する',
        'skills': '技術スキル', 'experience': '職歴', 'projects': '主な個人プロジェクト',
        'code': 'GitHubでソースコードを見る', 'demo': 'デモを操作する',
        'education': '学歴', 'training': '主な研修', 'languages': '言語',
        'note': '上記は修了した講座とモジュールです。Microsoftのプロフェッショナル認定資格とは区別しています。',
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
    def internal(url):
        return url if language == 'en' else url + '?lang=' + language
    def link(url, text):
        return f'<a href="{escape(url, quote=True)}">{escape(text)}</a>'
    def items(values):
        return '<ul>' + ''.join('<li>' + escape(value) + '</li>' for value in values) + '</ul>'

    choices = []
    for lang, tag, name in [('en', 'en', 'English'), ('pt', 'pt-BR', 'Português'), ('ja', 'ja', '日本語')]:
        current = ' aria-current="page"' if lang == language else ''
        choices.append(f'<a lang="{tag}" hreflang="{tag}" href="?lang={lang}"{current}>{name}</a>')
    parts = [
        f'<nav class="resume-languages" aria-label="{labels["switch"]}">' + ' · '.join(choices) + '</nav>',
        f'<div class="eyebrow">{escape(labels["eyebrow"])}</div>',
        f'<h1>{escape(resume["name"])}</h1><p class="lead">{escape(resume["headline"])}</p>',
        f'<p>{escape(resume["location"])}</p><p class="small">{labels["downloads"]}</p>',
        '<div class="actions">',
        f'<a class="button" href="mauricio-taguchi-resume.pdf" hreflang="en" download>{labels["pdf_en"]}</a>',
        f'<a class="button secondary" href="mauricio-taguchi-curriculo-pt.pdf" hreflang="pt-BR" download>{labels["pdf_pt"]}</a>',
        f'<a class="button secondary" href="mailto:{escape(resume["email"])}">{labels["email"]}</a></div>',
        f'<p>{escape(resume["summary"])}</p>', heading('skills'),
    ]
    for label, value in resume['skills']:
        parts.append(f'<p><strong>{escape(label)}:</strong> {escape(value)}</p>')
    parts.append(heading('experience'))
    for job in resume['experience']:
        parts.extend([f'<h3>{escape(job["role"])} | {escape(job["organization"])}</h3>',
                      f'<p>{escape(job["dates"])}</p>', items(job['bullets'])])
    parts.append(heading('projects'))
    for project in resume['projects']:
        parts.extend(['<h3>' + link(internal(project['url']), project['name']) + '</h3>',
                      f'<p>{escape(project["text"])}</p>'])
        links = [link(project['repo'], labels['code']), link(internal(project['demo']), labels['demo'])]
        if study := project.get('retail_study'):
            links.insert(0, link(internal(study['url']), study['label']))
        parts.append('<p>' + ' · '.join(links) + '</p>')
    writing = resume['communication']
    parts.extend(['<p><strong>' + link(writing['url'], writing['label']) + ':</strong> ' + escape(writing['text']) + '</p>',
                  heading('education'), '<p>' + escape(resume['education']) + '</p>',
                  heading('training'), items(resume['training']), '<p class="small">' + labels['note'] + '</p>',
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
