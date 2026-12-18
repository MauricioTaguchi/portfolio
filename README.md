# Maurício Taguchi — Portfolio

I use this site to show how I check the numbers behind a report. You can follow each example from the source records to the decision I made.

- [Review nine reconciliation cases](https://mauriciotaguchi.com.br/demos/reconciliation/?lang=en). Two deposits match their invoices. The other seven cases need a closer look.
- [Compare two releases of the same earnings data](content/hiring/demonstration-script.md). The gap was R$84 wider in the December extract than in the August extract.
- [Check a duplicate sale](https://mauriciotaguchi.com.br/blog/csv-validation.html) in Python. The [download page](https://mauriciotaguchi.com.br/blog/reproduce.html#downloads) includes the files, exercises and slides.
- Read the articles in [English](https://mauriciotaguchi.com.br/blog/) or [Portuguese](https://mauriciotaguchi.com.br/blog/index-pt.html).

## Run the site locally

Use Node.js 24 and pnpm 11.19.0. The checked-in examples and downloads are ready to use.

```sh
pnpm install --frozen-lockfile
pnpm dev
```

The project cards live in [projects.tsx](src/projects.tsx). [portfolio.tsx](src/portfolio.tsx) contains the navigation, résumé links and contact section. The [contact form](src/contact-form.tsx) prepares a draft that a visitor can copy or open in an email app.

## Build and verify a release

For a change confined to the React site, run `pnpm build` and check the output in `docs/`. To reproduce the full release, use Python 3.13 in a virtual environment and run the generators before building.

```sh
python -m pip install python-pptx==1.0.2 reportlab==4.4.9
python -B scripts/build_learning_resources.py
python -B scripts/build_power_bi_source.py
python -B scripts/build_hiring_resources.py
pnpm build
python -B scripts/check_blog.py
python -B scripts/check_publication.py
python -B -m unittest discover -s tests
python -B -m unittest discover -s content/hiring/income-lab
```

The browser checks start a local server. Run them from the repository root after the build. The commands below save screenshots outside the checkout.

```sh
python -m pip install playwright==1.57.0
python -m playwright install chromium
python -B scripts/check_contact_locale.py
python -B scripts/check_portfolio_browser.py --evidence-dir ../portfolio-evidence
python -B scripts/check_hiring_browser.py --evidence-dir ../portfolio-evidence/hiring
python -B scripts/check_blog_browser.py
```

GitHub Pages publishes `docs/` from `main`. Review the generated diff alongside the source changes and check that [the custom domain](public/CNAME) survived the build. For a toolchain update, run `pnpm audit` and review any new dependency build scripts before enabling them.

## Source material

[Blog maintenance](BLOG_MAINTENANCE.md) covers the English and Portuguese editions, shared links and downloads. [Project and résumé checks](HIRING_RESOURCES.md) explain how to update the earnings data, PDFs and interactive examples. The Power BI report preserves the original data release. Rebuilding its editable source does not refresh the saved report.

Project screenshots use demonstration data. Third-party licenses and notices remain applicable.
