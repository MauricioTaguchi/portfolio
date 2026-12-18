"""Keep the public sample isolated while retaining the upstream chart behavior."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import io
import ast
import json

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('dataflow_demo', ROOT/'scripts/build_dataflow_demo.py')
demo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(demo)

APP = '''onConnect={() => openSignIn()}
const uploadDisabled = combinedBusy || (auth.live && !auth.project);
disabled={uploadDisabled} onChange={(event) => { const file = event.currentTarget.files?.[0]; event.currentTarget.value = ""; void upload(file); }}
Explore the sample, or sign in to save your datasets and return to your work later.
Explore the sample, or sign in to save and reopen your own work.
The service is unavailable right now. You can keep exploring the sample.
className={`primary file-button${uploadDisabled ? " disabled" : ""}`} aria-disabled={uploadDisabled}
"Upload dataset"
"Export preview CSV (up to 100 rows)"
'''


class DataFlowDemoTests(unittest.TestCase):
    def test_case_study_and_public_demo_pin_the_same_source(self):
        assignments=ast.parse((ROOT/'scripts/build_hiring_resources.py').read_text()).body
        pin=next(ast.literal_eval(node.value) for node in assignments if isinstance(node,ast.Assign)
                 and any(isinstance(target,ast.Name) and target.id=='DATAFLOW_COMMIT' for target in node.targets))
        self.assertEqual(pin,demo.COMMIT)
        self.assertEqual(json.loads((ROOT/'public/demos/dataflow/source.json').read_text())['commit'],demo.COMMIT)
        self.assertIn(pin, (ROOT/'public/case-studies/dataflow.html').read_text())

    def test_guide_matches_the_sales_figures_in_all_three_languages(self):
        folder = ROOT / 'public/demos/dataflow'
        html = (folder / 'guide.html').read_text()
        self.assertLess(html.index('sales-replay.js'), html.index('guide.js'))
        script = (folder / 'sales-replay.js').read_text().strip()
        rows = json.loads(script.removeprefix('window.salesReplay = ').removesuffix(';'))
        self.assertEqual([row['id'] for row in rows], [100002, 100003, 100004, 100005, 100002])
        self.assertEqual(rows[0], rows[-1])
        self.assertEqual(rows[0]['amount'], 89990)
        self.assertEqual([r['id'] for r in rows if r['amount'] is None], [100004])
        for row in rows:
            self.assertEqual(set(row), {'id', 'product', 'channel', 'amount'})

        def retail_lead(orders):
            return sum(r['amount'] if r['channel'] == 'Retail' else -r['amount']
                       for r in orders if r['amount'] is not None)

        self.assertEqual(retail_lead(rows), 40180)
        self.assertEqual(retail_lead({r['id']: r for r in rows}.values()), -49810)
        projects = (ROOT / 'src/projects.tsx').read_text()
        for figure in ('R$899.90', 'R$498.10', 'R$ 899,90', 'R$ 498,10'):
            self.assertIn(figure, projects)
        japanese = (ROOT / 'src/japanese.ts').read_text()
        for figure in ('899.90レアル', '498.10レアル'):
            self.assertIn(figure, japanese)

    def test_sales_builder_rejects_changes_that_invalidate_the_explanation(self):
        sample = """order_id,product,total,channel
100002,Office Chair,899.90,Retail
100003,24-inch Monitor,699,Online
100004,Mechanical Keyboard,,Online
100005,24-inch Monitor,699,Online
100002,Office Chair,899.90,Retail
"""
        self.assertEqual(len(demo.guided_sales(sample)), 5)
        for old, new in [('899.90', '899.901'), ('899.90', 'Infinity'), ('100005', '100003'),
                         ('699', '695'), ('Keyboard,,', 'Keyboard,0,'), ('Retail', 'Online')]:
            with self.subTest(change=new), self.assertRaises(ValueError):
                demo.guided_sales(sample.replace(old, new, 1))

    def test_license_grouping_keeps_each_attribution(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            store = work / 'frontend/node_modules/.pnpm'
            for name in ('a', '@org/b'):
                path = store / 'pkg/node_modules' / name / 'LICENSE'
                path.parent.mkdir(parents=True)
                path.write_text('shared license text\n')
            notices = demo.license_notices(work)
            self.assertIn('/a/LICENSE', notices)
            self.assertIn('/@org/b/LICENSE', notices)
            self.assertEqual(notices.count('shared license text'), 1)

    def test_public_boundary_disables_uploads_and_connections(self):
        adapted = demo.adapt_app(APP)
        self.assertIn('const uploadDisabled = true;', adapted)
        self.assertIn('disabled={uploadDisabled}', adapted)
        self.assertNotIn('void upload(file)', adapted)
        self.assertIn('Accounts and API connections are unavailable here.', adapted)
        self.assertIn('aria-disabled={uploadDisabled}', adapted)
        self.assertNotIn('onConnect={() => openSignIn()}', adapted)
        self.assertIn('Export preview CSV (up to 100 rows)', adapted)
        self.assertIn('reset when you reload', adapted)

    def test_changed_or_duplicated_upload_hook_fails_closed(self):
        hook = 'disabled={uploadDisabled} onChange={(event) => { const file = event.currentTarget.files?.[0]; event.currentTarget.value = ""; void upload(file); }}'
        for source in (APP.replace(hook, 'changed'), APP + hook):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, 'boundary changed'):
                demo.adapt_app(source)

    def test_changed_connection_hook_fails_closed(self):
        with self.assertRaisesRegex(ValueError, 'boundary changed'):
            demo.adapt_app(APP.replace('onConnect={() => openSignIn()}', 'changed'))

    def test_reset_fragments_are_consumed_but_do_not_open_account_actions(self):
        source = '''const passwordResetToken = consumePasswordResetToken(window.location, window.history);
<App initialResetToken={passwordResetToken} />'''
        adapted = demo.adapt_main(source)
        self.assertIn('consumePasswordResetToken(window.location, window.history);', adapted)
        self.assertIn('<App />', adapted)
        self.assertNotIn('initialResetToken=', adapted)
        self.assertNotIn('const passwordResetToken', adapted)
        self.assertTrue(adapted.startswith('import "./demo-boundary";'))
        with self.assertRaisesRegex(ValueError, 'boundary changed'):
            demo.adapt_main(source.replace('initialResetToken=', 'changed='))

    def test_chart_scope_and_truncation_notices_are_required(self):
        source = ' chart records loaded from the local preview. Remaining data is not plotted. Pie charts support sum or count only. Metric definition View chart values ChartValuesTable <caption'
        demo.verify_chart_scope(source)
        for phrase in (' chart records loaded', ' from the local preview', 'Remaining data is not plotted.', 'Pie charts support sum or count only.', 'Metric definition', 'View chart values', 'ChartValuesTable', '<caption'):
            with self.subTest(phrase=phrase), self.assertRaises(ValueError):
                demo.verify_chart_scope(source.replace(phrase, ''))

    def test_local_source_uses_the_pinned_commit_not_dirty_working_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            checkout = Path(temporary)
            def git(*args):
                return subprocess.run(['git', '-C', str(checkout), *args], check=True, capture_output=True, text=True).stdout.strip()
            git('init', '-q')
            (checkout/'frontend').mkdir()
            source = checkout/'frontend/source.ts'
            source.write_text('reviewed')
            (checkout/'LICENSE').write_text('license')
            git('add', 'frontend', 'LICENSE')
            git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test', 'commit', '-qm', 'Fixture source')
            commit = git('rev-parse', 'HEAD')
            source.write_text('uncommitted')
            with patch.object(demo, 'COMMIT', commit):
                archive = demo.source_archive(checkout)
            with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
                self.assertEqual(bundle.read('dataflow/frontend/source.ts'), b'reviewed')


if __name__ == '__main__':
    unittest.main()
