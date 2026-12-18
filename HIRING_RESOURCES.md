# Hiring resources

Edit the case links in [projects.tsx](src/projects.tsx) and the résumé downloads in [portfolio.tsx](src/portfolio.tsx). Update `content/hiring/resume.json`, `resume-pt.json` and `resume-ja.json` together. Each version of the résumé page lists both PDFs, with Portuguese first on the Portuguese page.

## Rebuild the pages, PDFs and income lab

```sh
pnpm install --frozen-lockfile
python -m pip install reportlab==4.4.9 playwright==1.57.0
python -m playwright install chromium
python -B scripts/build_power_bi_source.py
python -B scripts/build_hiring_resources.py
pnpm build
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s content/hiring/income-lab -v
python -B scripts/check_hiring_browser.py --evidence-dir ../hiring-evidence
```

The standalone income lab uses a pinned historical CSV. Do not substitute refreshed values while retaining the old source date or checksum. Refresh the original income pipeline, review its metadata, and replace the snapshot intentionally.

The [Power BI validation record](content/hiring/income-lab/power-bi/README.md) covers the reviewed desktop report and snapshot. A source or data change requires a new Desktop refresh, DAX run and visual review before replacing the saved PBIX and its evidence. The Python generator rebuilds the editable source only.

DataFlow's isolated frontend is built from an explicit commit with `python -B scripts/build_dataflow_demo.py`. This requires public GitHub access and the declared Node/pnpm toolchain. It adds a demo-only request interceptor, disables file input and API connection, and preserves third-party notices. It does not deploy the backend, create accounts or verify durable process recovery. Review the pin before rebuilding. Normal portfolio builds reuse the checked-in static demo assets.

The published hiring checks compare the public files with the build. They also exercise the three languages, the PDF downloads and the example data. CI stores the screenshots as temporary artifacts. The two Power BI screenshots in the income lab accompany the specific report they document.

### Updating the sales example

Pin the same reviewed DataFlow revision in both build scripts. Run `python -B scripts/build_dataflow_demo.py --source-checkout ../data-analytics-platform` before rebuilding the hiring resources and the site. The guided table and the full demo now take their orders from the same CSV. The guide exports only order IDs, product positions, channels and amounts in cents.

The tests compare the replayed price and the change in leadership with the English, Portuguese and Japanese project descriptions. If the fixture changes, review the explanation and the missing price before accepting the new figures. The browser check verifies which four orders remain and restores the five original rows.
