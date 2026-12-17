# Hiring resources

The homepage links in `src/portfolio.tsx` open project examples and résumé downloads. Edit `content/hiring/resume.json`, `resume-pt.json` and `resume-ja.json` together. Each version of the résumé page lists both PDFs, with Portuguese first on the Portuguese page.

## Rebuild the pages, PDFs and income lab

```sh
python -m pip install reportlab==4.4.9
python -B scripts/build_power_bi_source.py
python -B scripts/build_hiring_resources.py
pnpm build
python -B -m unittest discover -s tests -v
python -B scripts/check_hiring_browser.py --evidence-dir /tmp/hiring-evidence
```

The standalone income lab has 12 additional tests, run from content/hiring/income-lab with `python -B -m unittest -v`. It uses a pinned historical CSV, not a live feed. Do not substitute refreshed values while retaining the old source date or checksum. Refresh the original income pipeline, review its metadata, and replace the snapshot intentionally.

The [Power BI validation record](content/hiring/income-lab/power-bi/README.md) covers the reviewed desktop report and snapshot. A source or data change requires a new Desktop refresh, DAX run and visual review before replacing the saved PBIX and its evidence. The Python generator rebuilds the editable source only.

DataFlow's isolated frontend is built from an explicit commit with `python -B scripts/build_dataflow_demo.py`. This requires public GitHub access and the declared Node/pnpm toolchain. It adds a demo-only request interceptor, disables file input and API connection, and preserves third-party notices. It does not deploy the backend, create accounts or verify durable process recovery. Review the pin before rebuilding. Normal portfolio builds reuse the checked-in static demo assets.

The published hiring checks compare the public files with the build. They also exercise the three languages, the PDF downloads and the example data. CI stores the screenshots as temporary artifacts. The two Power BI screenshots in the income lab accompany the specific report they document.
