# Maintaining the technical blog

The source lives in `public/blog/`. GitHub Pages serves the copy in `docs/blog/`. Vite replaces the output directory on each build, so edit the source first. Keep the custom domain in `public/CNAME` and commit the build output with the source.

## Article URLs

The blog index and three articles have English and Brazilian Portuguese editions. Use the base filename for English and the `-pt.html` suffix for Portuguese. Each edition needs its own canonical URL, a reciprocal language link and matching section IDs.

`edition.js` handles links that carry `?lang=pt` or `?lang=en`. It preserves the section fragment and other query parameters. When changing a heading, retain the previous anchor. Update `public/blog/sitemap.xml` for new pages. The five legacy addresses redirect directly to their canonical targets and stay out of the sitemap.

## Rebuild the downloads

Edit the slide titles, examples and notes in `content/slides.json`. Keep the notes in sync with `content/presentation-script.md`. The exercise on duplicate sales keeps its original download path, `downloads/learning-plan.md`, so older links still work. The build script uses an explicit list of files for the ZIP.

Run these commands from the repository root with Python 3.11 or later and the version of pnpm pinned in `package.json`.

```sh
python -m pip install python-pptx==1.0.2
python -B scripts/build_learning_resources.py
pnpm install --frozen-lockfile
pnpm build
python -B scripts/check_blog.py
python -B scripts/check_publication.py
python -B -m unittest discover -s tests -v
python -B public/blog/exemplos/run_examples.py
```

The runner checks both Python examples, their exit codes and the resulting JSON. It compares the input files before and after each run. Systems that restrict file links may skip individual output tests.

By default, the report goes into a temporary directory. To keep it, pass `--output-dir` with an existing directory that does not already contain `invalid-report.json`. The CSV command creates the file exclusively. An interrupted write may leave partial JSON, so check the exit code before reading a saved report.

## Check navigation and downloads

```sh
python -m pip install playwright==1.57.0
python -m playwright install chromium
python -B scripts/check_blog_browser.py
```

The browser script serves the build locally and checks both editions at 1440 × 1000 and 390 × 844. It follows shared links, switches languages, tests the older addresses and compares downloaded files with their local copies. Use `BROWSER_EXECUTABLE` to select an installed Chromium or `--screenshots` to choose an output directory.

## Publish and verify

Review changes on a branch and check the pull request tests before merging. After the Pages deployment, the published blog workflow waits up to three minutes for the files on the domain to match the build. It then runs the browser checks against the public address. The equivalent commands are below.

```sh
python -B scripts/check_publication.py --remote
python -B scripts/check_blog_browser.py --base-url https://mauriciotaguchi.com.br/blog/
```

If the content differs, compare the deployed revision, asset path and response bytes. For a rollback, revert the affected change in a new commit so later work stays intact.
