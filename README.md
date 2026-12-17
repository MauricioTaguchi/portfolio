# Maurício Taguchi — Portfolio

Personal portfolio and technical blog covering data analytics, automation, engineering and development. The portfolio, résumé and case studies support English, Brazilian Portuguese and Japanese. The technical articles are available in English and Brazilian Portuguese.

- [Reconcile nine sample payments](https://mauriciotaguchi.com.br/demos/reconciliation/?lang=en) and inspect the rows that need review.
- [Compare the two income releases](content/hiring/demonstration-script.md) for the same quarter.
- [Check a duplicate sale](https://mauriciotaguchi.com.br/blog/csv-validation.html) in Python. The [download page](https://mauriciotaguchi.com.br/blog/reproduce.html#downloads) includes the files, exercises and slides.
- Read the articles in [English](https://mauriciotaguchi.com.br/blog/) or [Portuguese](https://mauriciotaguchi.com.br/blog/index-pt.html).

## Development

Use Node.js 24 and the package manager declared in `package.json`.

```sh
pnpm install --frozen-lockfile
pnpm dev
```

## Build and publish

```sh
python -m pip install python-pptx==1.0.2
python -B scripts/build_learning_resources.py
pnpm build
python -B scripts/check_blog.py
python -B scripts/check_publication.py
```

The static site is generated into `docs/`. GitHub Pages publishes `main` and `/docs`. The custom domain is preserved through `public/CNAME`. Commit the regenerated publication files with each source change. Keep the existing dependency lockfile and restricted build-hook approval.

## Maintenance

[Blog checks](BLOG_MAINTENANCE.md) cover the article editions, shared links and learning downloads. [Project and résumé checks](HIRING_RESOURCES.md) cover the two income extracts, the PDF files and the interactive examples.

The contact form prepares a local draft. The visitor can copy it or open an email app. Project screenshots use demonstration data. Third-party licenses and notices remain applicable.
