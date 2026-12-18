"""Build the pinned DataFlow frontend with a sample-only, network-free API boundary."""
from __future__ import annotations
import argparse, hashlib, io, json, shutil, subprocess, tempfile, urllib.request, zipfile
import csv
from decimal import Decimal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
COMMIT='734c33b896af626b31093fea64729c3c12ff8e4a'

def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError('Pinned demo boundary changed: ' + before)
    return source.replace(before, after)

def adapt_app(source):
    for before, after in [
        ('onConnect={() => openSignIn()}', 'onConnect={() => setNotice("Explore synthetic sales or published IBGE figures. Accounts and API connections are unavailable here.")}'),
        ('const uploadDisabled = combinedBusy || (auth.live && !auth.project);', 'const uploadDisabled = true;'),
        ('disabled={uploadDisabled} onChange={(event) => { const file = event.currentTarget.files?.[0]; event.currentTarget.value = ""; void upload(file); }}', 'disabled={uploadDisabled}'),
        ('Explore the sample, or sign in to save your datasets and return to your work later.', 'Explore the sample data here. To save datasets, jobs, and lineage, run the full platform.'),
        ('Explore the sample, or sign in to save and reopen your own work.', 'The sample is ready to explore. Changes stay in this tab and reset when you reload.'),
        ('The service is unavailable right now. You can keep exploring the sample.', 'This demo runs without a backend. Use the full platform for server features.'),
        ('className={`primary file-button${uploadDisabled ? " disabled" : ""}`} aria-disabled={uploadDisabled}', 'className="primary file-button disabled" aria-disabled={uploadDisabled} title="File uploads are available in the full platform."'),
        ('"Upload dataset"', '"Upload disabled"'),
    ]:
        source = replace_once(source, before, after)
    return source

def adapt_main(source):
    source = replace_once(source,
        'const passwordResetToken = consumePasswordResetToken(window.location, window.history);',
        'consumePasswordResetToken(window.location, window.history);')
    source = replace_once(source, '<App initialResetToken={passwordResetToken} />', '<App />')
    return 'import "./demo-boundary";\n' + source

def add_portuguese_retail(front):
    """Reuse the pinned component's comparison, React state and dataset export in both editions."""
    components = front / 'src/components'
    resources = ROOT / 'scripts/dataflow-retail'
    source = (components / 'BrazilRetailCase.tsx').read_text(encoding='utf-8')
    labels = json.loads((resources / 'pt-BR.json').read_text(encoding='utf-8'))
    for original, translation in labels.items():
        source = replace_once(source, original, translation)
    (components / 'BrazilRetailCasePt.tsx').write_text(source, encoding='utf-8')
    shutil.copyfile(resources / 'RetailDemoPt.tsx', components / 'RetailDemoPt.tsx')

    path = front / 'src/App.tsx'
    app = path.read_text(encoding='utf-8')
    app = 'import { RetailDemoPt } from "./components/RetailDemoPt";\n' + app
    app = replace_once(app, '  const { theme, toggleTheme } = useTheme();',
        '''  const portugueseRetail = initialSample === "brazil-retail" &&
    new URLSearchParams(window.location.search).get("lang") === "pt-BR";
  const { theme, toggleTheme } = useTheme();''')
    app = replace_once(app, '      setNotice(workspace.dataset ? "The current dataset version is ready for download."',
        '      setNotice(portugueseRetail ? "O CSV das oito atividades está pronto para baixar." : workspace.dataset ? "The current dataset version is ready for download."')
    app = replace_once(app, '''    } catch (error) { setNotice(describeApiError(error)); }
  }

  const content =''', '''    } catch (error) {
      setNotice(portugueseRetail ? "Não foi possível baixar o CSV. Tente novamente." : describeApiError(error));
    }
  }

  if (portugueseRetail) {
    return <RetailDemoPt rows={workspace.rows} columns={workspace.columns} onExport={exportDataset}
      notice={notice === caseNotices["brazil-retail"] ? "" : notice} />;
  }

  const content =''')
    path.write_text(app, encoding='utf-8')

def verify_chart_scope(source):
    if ' chart records loaded' not in source or ' from the local preview' not in source:
        raise ValueError('Pinned dashboard no longer identifies its preview scope')
    if 'Remaining data is not plotted.' not in source:
        raise ValueError('Pinned dashboard no longer identifies truncated results')
    if 'Pie charts support sum or count only.' not in source or 'Metric definition' not in source:
        raise ValueError('Pinned dashboard no longer explains additive metric semantics')
    if 'View chart values' not in source or 'ChartValuesTable' not in source or '<caption' not in source:
        raise ValueError('Pinned dashboard no longer exposes semantic chart values')

def sandbox_entry(app):
    """Load the single Vite bundle in an opaque iframe without requiring CORS headers."""
    scripts = list((app / 'assets').glob('*.js'))
    if len(scripts) != 1:
        raise ValueError('The isolated demo requires a single self-contained JavaScript bundle')
    # Parse as a classic script, without executing it. Fail the build if a new version
    # depends on ESM imports, exports, top-level await or import.meta.
    subprocess.run(['node', '-e', 'new (require("node:vm").Script)(require("node:fs").readFileSync(0,"utf8"))'],
                   input=scripts[0].read_bytes(), check=True)
    html = (app / 'index.html').read_text(encoding='utf-8')
    html = replace_once(html, '<script type="module" crossorigin src=', '<script defer src=')
    html = replace_once(html, '<link rel="stylesheet" crossorigin href=', '<link rel="stylesheet" href=')
    # Omit the server health check from the offline sidebar. Keep the About action.
    return replace_once(html, '</head>', '  <style>.sidebar-actions > .sidebar-action:not(.sidebar-action-primary){display:none}</style>\n  </head>')


def source_archive(checkout=None):
    if checkout is not None:
        # Archive the pinned commit, never uncommitted files from a working tree.
        return subprocess.run(['git', '-C', str(checkout), 'archive', '--format=zip', '--prefix=dataflow/', COMMIT, 'frontend', 'LICENSE'], check=True, capture_output=True).stdout
    request=urllib.request.Request(f'https://api.github.com/repos/MauricioTaguchi/data-analytics-platform/zipball/{COMMIT}',headers={'User-Agent':'portfolio-demo-build'})
    with urllib.request.urlopen(request,timeout=60) as response:
        data=response.read(30_000_001)
    if len(data)>30_000_000:
        raise ValueError('Source archive exceeds the size limit')
    return data

def guided_sales(csv_text):
    """Share the upstream sales fixture without publishing customer fields in the guide."""
    products = ("Office Chair", "24-inch Monitor", "Mechanical Keyboard")
    records = list(csv.DictReader(io.StringIO(csv_text)))
    if len(records) != 5 or records[0] != records[-1]:
        raise ValueError("Expected five rows with the chair order replayed last")
    orders = []
    for row in records:
        amount = Decimal(row["total"]) * 100 if row["total"] else None
        if amount is not None and (not amount.is_finite() or amount != amount.to_integral_value() or amount < 0):
            raise ValueError("Expected a non-negative price in whole cents")
        if row["channel"] not in ("Retail", "Online"):
            raise ValueError("Unknown channel in the sales example")
        orders.append({
            "id": int(row["order_id"]),
            "product": products.index(row["product"]),
            "amount": int(amount) if amount is not None else None,
            "channel": row["channel"],
        })
    if [o["id"] for o in orders] != [100002, 100003, 100004, 100005, 100002]:
        raise ValueError("The sales example no longer matches the order IDs in the guide")
    if [(o["product"], o["channel"], o["amount"] is None) for o in orders[:-1]] != [
        (0, "Retail", False), (1, "Online", False), (2, "Online", True), (1, "Online", False)
    ]:
        raise ValueError("The products, channels or unpriced order changed in the guide")
    if orders[1]["amount"] != orders[3]["amount"]:
        raise ValueError("The two monitor orders must have the same price")
    return orders


def sales_script(front):
    sample = front / "src/samples/sales-replay.csv"
    orders = guided_sales(sample.read_text(encoding="utf-8-sig"))
    return "window.salesReplay = " + json.dumps(orders, indent=2) + ";\n"


def license_notices(work):
    """Retain all package attributions and print identical license texts only once."""
    modules = work / "frontend/node_modules"
    store = modules / ".pnpm"
    licenses = {}

    def include(label, path):
        if path.is_file():
            lines = path.read_text(encoding="utf-8").splitlines()
            body = "\n".join(line.rstrip() for line in lines).rstrip()
            licenses.setdefault(body, []).append(label)

    include("DataFlow project", work / "LICENSE")
    paths = [*store.glob("*/node_modules/*/LICENSE*"), *store.glob("*/node_modules/@*/*/LICENSE*")]
    for path in sorted(paths):
        include(path.relative_to(modules).as_posix(), path)
    return "\n\n".join("\n".join(labels) + "\n" + body for body, labels in licenses.items()).rstrip() + "\n"


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=ROOT/'public/demos/dataflow');parser.add_argument('--source-checkout',type=Path,help='Read the pinned commit from a local Git checkout instead of downloading it');args=parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        work=Path(temp)
        data=source_archive(args.source_checkout)
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for item in archive.infolist():
                parts=Path(item.filename).parts[1:]
                if not parts or item.is_dir():continue
                relative=Path(*parts)
                if '..' in relative.parts:raise ValueError('Unsafe source archive path')
                if relative.parts[0]=='frontend' or relative==Path('LICENSE'):
                    dest=work/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archive.read(item))
        front=work/'frontend';app=front/'src/App.tsx'
        app.write_text(adapt_app(app.read_text(encoding='utf-8')),encoding='utf-8')
        add_portuguese_retail(front)
        sidebar=front/'src/components/WorkspaceSidebar.tsx'
        sidebar_text=sidebar.read_text(encoding='utf-8')
        sidebar.write_text(replace_once(sidebar_text,'"Sign in"','"About this demo"'),encoding='utf-8')
        styles=front/'src/styles.css'
        styles.write_text(styles.read_text(encoding='utf-8')+'\n'+(ROOT/'scripts/dataflow-demo.css').read_text(encoding='utf-8'),encoding='utf-8')
        dashboard=front/'src/components/DashboardWorkspace.tsx'
        verify_chart_scope(dashboard.read_text(encoding='utf-8'))
        main=front/'src/main.tsx';main.write_text(adapt_main(main.read_text(encoding='utf-8')),encoding='utf-8')
        (front/'src/demo-boundary.ts').write_text('import { apiClient } from "./api-client";\napiClient.interceptors.request.use(() => { throw new Error("The public demonstration has no API connection. Use a local checkout for server-backed workflows."); });\n')
        pnpm=shutil.which('pnpm') or 'pnpm'
        subprocess.run([pnpm,'install','--frozen-lockfile'],cwd=front,check=True)
        subprocess.run([pnpm,'typecheck'],cwd=front,check=True)
        subprocess.run([pnpm,'exec','vite','build','--base','/demos/dataflow/app/'],cwd=front,check=True)
        guide_data = sales_script(front)
        output=args.output;output.mkdir(parents=True,exist_ok=True)
        if (output/'app').exists():shutil.rmtree(output/'app')
        shutil.copytree(front/'dist',output/'app')
        (output / 'sales-replay.js').write_text(guide_data, encoding='utf-8')
        # No upload/account endpoint is reachable; the CSP is additional defense.
        p=output/'app/index.html';html=sandbox_entry(output/'app');html=html.replace('<head>','<head>\n<meta http-equiv="Content-Security-Policy" content="connect-src \'none\'; form-action \'none\'; object-src \'none\'; base-uri \'self\'">',1);p.write_text(html)
        (output/'THIRD-PARTY-NOTICES.txt').write_text(license_notices(work), encoding="utf-8")
        (output/'source.json').write_text(json.dumps({'repository':'MauricioTaguchi/data-analytics-platform','commit':COMMIT,'mode':'Synthetic sales examples and the December 2025 IBGE retail release; in-memory transformations; account actions, API requests and file upload disabled.','adaptations':['About this demo button displays a scope notice','File input disabled and its file-selection handler removed', 'The guided view and the workspace use the same five sales records from the pinned CSV', 'Eight retail activities from the IBGE release are available for local comparison', 'Portuguese retail view shares the pinned filter, source rows and native CSV export','Password reset fragments are removed without opening account actions','API interceptor rejects all requests','connect-src and form-action disabled','Upstream metric definitions, chart limits, totals and preview scope remain unchanged','Expandable tables retain the actual displayed chart values','Guided tour and status explain the sample-only scope','Supporting labels use readable sizes on small screens'],'source_archive_sha256':hashlib.sha256(data).hexdigest()},indent=2))
        if any(p.suffix.lower() in {'.ttf','.woff','.woff2','.otf'} for p in output.rglob('*')):raise ValueError('Unexpected font files in output')
        print('Built isolated sample-only DataFlow frontend from '+COMMIT)
if __name__=='__main__':main()
