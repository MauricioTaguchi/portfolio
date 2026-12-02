"""Verify recruiter entry points, snapshot filters and the isolated DataFlow demo."""
from __future__ import annotations
import argparse,csv,io,json,os,tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def check(base,evidence):
    evidence.mkdir(parents=True,exist_ok=True);records=[]
    with sync_playwright() as pw:
        opts={'headless':True}
        if os.environ.get('BROWSER_EXECUTABLE'):opts['executable_path']=os.environ['BROWSER_EXECUTABLE']
        browser=pw.chromium.launch(**opts)
        try:
            for width,height in [(1440,1000),(390,844)]:
                context=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce',locale='en-US',accept_downloads=True)
                page=context.new_page();page.set_default_timeout(20000);errors=[];mutations=[];api_requests=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                def protect(route):
                    if urlsplit(route.request.url).path.startswith('/api/'):
                        api_requests.append(route.request.url)
                    if route.request.method not in ('GET','HEAD','OPTIONS'):
                        mutations.append(route.request.method+' '+route.request.url);route.abort()
                    else:route.continue_()
                context.route('**/*',protect)
                try:
                    response=page.goto(base,wait_until='networkidle');assert response.status==200
                    expect(page.locator('.hero h1')).to_be_visible()
                    assert page.locator('a[href="mailto:mauricioryotoitataguchi@gmail.com"]').count()>=2
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
                    page.screenshot(path=str(evidence/f'{width}-home.png'))
                    sales_entry = page.get_by_role('link', name='Which sales channel leads?', exact=True)
                    expect(sales_entry).to_be_in_viewport()
                    sales_entry.click()
                    sales = page.frame_locator('iframe').get_by_role('region', name='Which sales channel leads?')
                    expect(sales.get_by_text('Retail leads Online', exact=False)).to_be_visible()
                    sales.get_by_role('button', name='Remove duplicate sale', exact=True).click()
                    expect(sales.get_by_text('Online leads Retail', exact=False)).to_contain_text('498')
                    expect(sales.get_by_text('4 rows', exact=False)).to_contain_text('1 missing')
                    sales.get_by_role('button', name='Undo last change', exact=True).click()
                    expect(sales.get_by_text('Retail leads Online', exact=False)).to_be_visible()
                    expect(sales.get_by_text('5 rows', exact=False)).to_be_visible()
                    page.get_by_role('navigation', name='Demo navigation').get_by_role('link', name='Portfolio', exact=True).click()
                    for label, filename in [('Resume in Portuguese', 'mauricio-taguchi-curriculo-pt.pdf'), ('Resume in English', 'mauricio-taguchi-resume.pdf')]:
                        link = page.get_by_role('link', name=label, exact=True)
                        expect(link).to_be_in_viewport()
                        with page.expect_download() as d:
                            link.click()
                        with tempfile.TemporaryDirectory() as temp:
                            target = Path(temp) / filename
                            d.value.save_as(target)
                            assert d.value.suggested_filename == filename
                            assert target.read_bytes() == (ROOT / 'docs/resume' / filename).read_bytes()
                    power_bi = page.get_by_role('link', name='Power BI report and 15 DAX checks', exact=True)
                    expect(power_bi).to_be_in_viewport()
                    power_bi.click()
                    expect(page.locator('#power-bi-validation')).to_be_in_viewport()
                    expect(page.get_by_role('link', name='Download the verified Power BI report')).to_be_visible()
                    expect(page.get_by_role('link', name='View the 15 DAX results')).to_be_visible()
                    page.go_back()
                    if width<600:
                        page.get_by_role('button',name='Open menu',exact=True).click()
                        page.screenshot(path=str(evidence/f'{width}-menu.png'))
                        page.get_by_role('navigation',name='Mobile menu',exact=True).get_by_role('link',name='Case studies',exact=True).click()
                    else:page.get_by_role('navigation',name='Main navigation',exact=True).get_by_role('link',name='Case studies',exact=True).click()
                    expect(page.get_by_role('link',name='Read income case study',exact=True)).to_be_visible()
                    page.get_by_role('link', name='Read retail analysis', exact=True).click()
                    expect(page.get_by_role('heading', level=1)).to_have_text('Where did retail revenue rise as sales volume fell?')
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
                    retail_figure = page.get_by_role('figure', name='Revenue and volume by retail segment')
                    expect(retail_figure).to_be_visible()
                    retail_table = retail_figure.get_by_role('table')
                    expect(retail_table).to_be_visible()
                    expect(retail_table.locator('tbody tr')).to_have_count(8)
                    book_sector = retail_table.get_by_role('row').filter(has_text='stationery')
                    expect(book_sector.get_by_role('cell', name='+4.8%', exact=True)).to_be_visible()
                    expect(book_sector.get_by_role('cell', name='−0.9%', exact=True)).to_be_visible()
                    with page.expect_download() as retail_csv:
                        page.get_by_role('link', name='Download the eight-sector CSV', exact=True).click()
                    with tempfile.TemporaryDirectory() as temp:
                        target = Path(temp) / 'ibge-retail.csv'
                        retail_csv.value.save_as(target)
                        with target.open(encoding='utf-8-sig', newline='') as source:
                            sectors = list(csv.DictReader(source))
                    assert len(sectors) == 8
                    matches = [row['activity_id'] for row in sectors if float(row['nominal_revenue_change_pct']) > 0 and float(row['sales_volume_change_pct']) < 0]
                    assert matches == ['6']
                    page.get_by_role('link', name='Explore the eight sectors in DataFlow', exact=True).click()
                    retail_frame = page.frame_locator('iframe')
                    retail_case = retail_frame.get_by_role('region', name='Where did revenue rise as sales volume fell?')
                    activity_table = retail_case.get_by_role('table', name='Annual change by retail activity')
                    expect(activity_table.locator('tbody tr')).to_have_count(8)
                    for sector in sectors:
                        row = activity_table.locator('tbody tr').filter(has_text=sector['activity_pt'])
                        expected = [
                            f"{float(sector[field]):+.1f}{unit}".replace('-', '−')
                            for field, unit in [('nominal_revenue_change_pct', '%'), ('sales_volume_change_pct', '%'), ('gap_pp', ' pp')]
                        ]
                        expect(row.get_by_role('cell')).to_have_text(expected)
                    activity_filter = retail_case.get_by_role('checkbox', name='Show only sectors with rising revenue and falling volume')
                    activity_filter.check()
                    expect(activity_table.locator('tbody tr')).to_have_count(1)
                    match = activity_table.locator('tbody tr').first
                    expect(match).to_contain_text('Livros, jornais, revistas e papelaria')
                    expect(match).to_contain_text('+4.8%')
                    expect(match).to_contain_text('−0.9%')
                    expect(match).to_contain_text('+5.7 pp')
                    activity_filter.uncheck()
                    expect(activity_table.locator('tbody tr')).to_have_count(8)
                    expect(retail_frame.get_by_label('Upload dataset file', exact=True)).to_be_disabled()
                    page.screenshot(path=str(evidence/f'{width}-dataflow-retail.png'))
                    page.get_by_role('navigation', name='Demo navigation').get_by_role('link', name='Case study', exact=True).click()
                    expect(page.get_by_role('heading', level=1)).to_have_text('Where did retail revenue rise as sales volume fell?')
                    for path in ['case-studies/','case-studies/brazil-income.html','case-studies/dataflow.html','resume/']:
                        response=page.goto(base+path,wait_until='networkidle');assert response.status==200
                        expect(page.locator('html')).to_have_attribute('lang','en');assert page.locator('h1').count()==1
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
                    page.goto(base+'case-studies/brazil-income.html');page.get_by_role('link',name='Open interactive dashboard',exact=True).click()
                    expect(page.locator('#income')).to_have_text('3,437.41')
                    expect(page.locator('#coverage')).to_have_text('27')
                    page.locator('#state').select_option('53');expect(page.locator('#income')).to_have_text('6,720.00');expect(page.locator('#coverage')).to_have_text('1')
                    with page.expect_download() as d:page.get_by_role('button',name='Export displayed rows').click()
                    with tempfile.TemporaryDirectory() as temp:
                        target=Path(temp)/'view.csv';d.value.save_as(target);rows=list(csv.DictReader(io.StringIO(target.read_text())));assert len(rows)==1 and rows[0]['state_code']=='53'
                    page.locator('#quarter').select_option('202102');expect(page.locator('#change')).to_have_text('Unavailable')
                    page.get_by_role('button',name='Reset filters').click();expect(page.locator('#coverage')).to_have_text('27')
                    page.locator('#region').select_option('North');expect(page.locator('#coverage')).to_have_text('7')
                    page.get_by_role('button',name='Reset filters').click()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');page.screenshot(path=str(evidence/f'{width}-income.png'),full_page=True)
                    page.goto(base+'case-studies/brazil-income.html')
                    with page.expect_download() as d:page.get_by_role('link',name='Download SQL lab',exact=True).click()
                    with tempfile.TemporaryDirectory() as temp:
                        target=Path(temp)/'lab.zip';d.value.save_as(target);assert target.read_bytes()==(ROOT/'docs/case-studies/downloads/income-analysis-lab.zip').read_bytes()
                    page.goto(base+'demos/dataflow/',wait_until='networkidle');frame=page.frame_locator('iframe')
                    frame.get_by_role('button',name='Skip tour',exact=True).click()
                    expect(frame.get_by_label('Upload dataset file',exact=True)).to_be_disabled()
                    menu=frame.get_by_role('button',name='Open menu',exact=True)
                    if menu.is_visible():menu.click()
                    frame.get_by_role('button',name='About this demo',exact=True).click()
                    expect(frame.get_by_role('status')).to_contain_text('Accounts and API connections are unavailable here.')
                    expect(frame.get_by_role('dialog',name='Sign in to DataFlow',exact=True)).to_have_count(0)
                    if menu.is_visible():menu.click()
                    frame.get_by_role('navigation',name='Workspace',exact=True).get_by_role('button',name='Transformations',exact=True).click()
                    frame.get_by_role('button',name='Preview impact').click();expect(frame.locator('.comparison')).to_contain_text('5 rows')
                    frame.get_by_role('button',name='Apply transformation').click();expect(frame.get_by_role('status')).to_contain_text('The transformation was applied to the local demo.');expect(frame.locator('.footer-summary strong')).to_contain_text('5 preview rows')
                    frame.get_by_role('button',name='Undo latest transformation').click();expect(frame.get_by_role('status')).to_contain_text('The latest completed transformation was reversed.');expect(frame.locator('.footer-summary strong')).to_contain_text('6 preview rows')
                    with page.expect_download() as download:
                        frame.get_by_role('button',name='Export preview CSV (up to 100 rows)',exact=True).click()
                    with tempfile.TemporaryDirectory() as temp:
                        target=Path(temp)/'dataflow-preview.csv';download.value.save_as(target)
                        with target.open(encoding='utf-8',newline='') as exported:
                            sample=list(csv.DictReader(exported,strict=True))
                        assert len(sample)==6 and sample[0]['customer']=='Ana Silva'
                        assert sample[3]['total']=='' and sample[4]==sample[5]
                    if menu.is_visible():menu.click()
                    frame.get_by_role('navigation',name='Workspace',exact=True).get_by_role('button',name='Dashboards',exact=True).click()
                    frame.get_by_label('Chart type',exact=True).select_option('scatter')
                    frame.get_by_label('X value',exact=True).select_option('order_id')
                    frame.get_by_label('Y value',exact=True).select_option('total')
                    expect(frame.get_by_label('Aggregation',exact=True)).to_be_disabled()
                    frame.get_by_role('button',name='Build chart',exact=True).click()
                    expect(frame.get_by_role('img',name='Generated scatter chart',exact=True)).to_be_visible()
                    expect(frame.locator('.line-chart circle')).to_have_count(5)
                    positions=frame.locator('.line-chart circle').evaluate_all('(points) => points.map(point => Number(point.getAttribute("cx")))')
                    assert positions==[30,165,300,570,570],positions
                    expect(frame.locator('.chart-notice').filter(has_text='without a finite numeric X/Y pair')).to_contain_text('1 rows without a finite numeric X/Y pair were excluded.')
                    expect(frame.locator('[aria-label="Metric definition"]')).to_contain_text('5 usable X/Y pairs')
                    expect(frame.locator('.chart-canvas .panel-header p')).to_contain_text('from the local preview')
                    values=frame.locator('.chart-values');summary=values.locator('summary');summary.focus();page.keyboard.press('Enter')
                    expect(values).to_have_attribute('open','')
                    table=values.get_by_role('table');expect(table).to_be_visible()
                    expect(table.get_by_role('columnheader')).to_have_text(['X: order_id','Y: total'])
                    expect(table.locator('tbody tr')).to_have_count(5)
                    expect(table.get_by_role('row',name='100005 1299',exact=True)).to_have_count(2)
                    expect(table.get_by_role('row',name='100001 5299',exact=True)).to_be_visible()
                    summary.focus();page.keyboard.press('Space');expect(values).not_to_have_attribute('open','');expect(summary).to_be_focused()
                    frame.get_by_label('Chart type',exact=True).select_option('bar')
                    frame.get_by_label('Aggregation',exact=True).select_option('mean')
                    frame.get_by_label('Chart type',exact=True).select_option('pie')
                    expect(frame.get_by_role('button',name='Build chart',exact=True)).to_be_disabled()
                    expect(frame.get_by_label('Aggregation',exact=True).get_by_role('option',name='mean',exact=True)).to_have_attribute('disabled','')
                    frame.get_by_label('Aggregation',exact=True).select_option('sum')
                    frame.get_by_label('Dimension',exact=True).select_option('category')
                    frame.get_by_role('button',name='Build chart',exact=True).click()
                    expect(frame.locator('.pie-chart span')).to_have_text('9,495.9')
                    expect(frame.locator('[aria-label="Metric definition"]')).to_contain_text('share of the sum')
                    summary.focus();page.keyboard.press('Enter');expect(values).to_have_attribute('open','')
                    expect(table.get_by_role('columnheader')).to_have_text(['category','sum of total','Share of total'])
                    expect(table.get_by_role('row',name='Total 9495.9 100%',exact=True)).to_be_visible()
                    expect(table.get_by_role('cell',name='5998',exact=True)).to_be_visible()
                    expect(table.get_by_role('cell',name='3497.9',exact=True)).to_be_visible()
                    assert table.evaluate('(element) => element.scrollWidth <= element.clientWidth + 1')
                    page.screenshot(path=str(evidence/f'{width}-dataflow.png'))
                    page.goto(base + 'case-studies/dataflow.html')
                    page.get_by_role('link', name='Replay the sales case', exact=True).click()
                    case_workspace = page.frame_locator('iframe').get_by_role('region', name='Which sales channel leads?')
                    expect(case_workspace.get_by_text('Retail leads Online', exact=False)).to_be_visible()
                    page.goto(base+'demos/dataflow/app/#reset_token=synthetic-demo-boundary-check',wait_until='networkidle')
                    assert 'reset_token' not in page.url
                    expect(page.get_by_role('button',name='Skip tour',exact=True)).to_be_visible()
                    expect(page.get_by_role('dialog',name='Choose a new password',exact=True)).to_have_count(0)
                    expect(page.locator('input[type="password"]')).to_have_count(0)
                    assert not errors,errors;assert not mutations,mutations;assert not api_requests,api_requests
                    records.append({'viewport':f'{width}x{height}','passed':['resume download bytes','email target','case study navigation','English pages','income scope and reset','exact prior-year absence','filtered CSV export','SQL archive bytes','DataFlow preview, apply and undo','homepage sales case ranking reversal and restoration','eight-sector retail evidence and reproducible CSV download','retail study opens a filterable eight-sector DataFlow workspace','sample CSV export','numeric scatter pairs and omitted row notice','additive pie restriction and complete total','visible metric definition','keyboard-accessible exact chart tables','disabled real-file input','account actions unavailable','reset fragment removed without account form'],'runtime_errors':errors,'outbound_mutations':mutations,'api_requests':api_requests})
                except Exception as error:
                    (evidence/f'{width}-failure.json').write_text(json.dumps({'error':str(error),'runtime_errors':errors,'outbound_mutations':mutations,'api_requests':api_requests},indent=2))
                    page.screenshot(path=str(evidence/f'{width}-failure.png'),full_page=True);raise
                finally:context.close()
        finally:browser.close()
    return {'status':'passed','base_url':base,'checks':records,'limits':'Chromium smoke coverage; no Power BI native runtime or DataFlow backend integration.'}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--base-url');parser.add_argument('--evidence-dir',type=Path,required=True);args=parser.parse_args();server=None
    if args.base_url:
        p=urlsplit(args.base_url)
        if p.scheme!='https' or p.netloc!='mauriciotaguchi.com.br' or p.path not in ('','/') or p.query or p.fragment:raise ValueError('Unexpected deployed URL')
        base=args.base_url.rstrip('/')+'/'
    else:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'docs')));Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/'
    try:
        result=check(base,args.evidence_dir);(args.evidence_dir/'results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    finally:
        if server:server.shutdown();server.server_close()
if __name__=='__main__':main()
