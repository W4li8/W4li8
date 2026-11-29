# Resume site

The page at [www.filzak.dev](https://www.filzak.dev) is generated from
[`resume.yml`](resume.yml). Edit the YAML, push to `main`, and the
**Resume site** workflow rebuilds and redeploys it. Visitors print the page
(Ctrl/Cmd+P, or the button on the page) to get the paper version.

```
site/
  resume.yml               content: the only file you normally edit
  build.py                 YAML -> _site/index.html + style.css
  templates/resume.html.j2 page structure
  static/style.css         screen layout + @media print (US Letter)
```

## Editing content

- The data follows the [JSON Resume](https://jsonresume.org/schema) schema.
- `hidden: true` on any list item keeps it in the file but off the page.
  Keys ending in `_archive` (e.g. `highlights_archive`) are never shown.
- Dates are `YYYY-MM`. Leave out `endDate` for "Present"; durations such as
  "(3+ years)" are computed at build time, and the workflow rebuilds monthly
  so they stay current.
- Where one line needs two links, write them inline: `[text](https://...)`.

## Preview locally

```bash
pip install -r site/requirements.txt
python site/build.py --out _site
python -m http.server -d _site 8000   # open http://localhost:8000
```

Every pull request also uploads `print-preview` (a PDF printed by headless
Chrome) under the workflow run's artifacts.

## One-time GitHub setting

Settings > Pages > Build and deployment > Source: **GitHub Actions**.
The custom domain (`www.filzak.dev`) is kept in that same settings page.
