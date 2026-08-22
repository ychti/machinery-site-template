# Machinery Site Template

Premium static heavy-machinery website template designed for GitHub Pages deployment with a **content-driven handover architecture**.

## What this repository provides

- Fully generated static site in `docs/`
- Editable content sources in `content/`
- Deterministic build script in `scripts/build_site.py`
- Shared front-end assets in `src-assets/`
- GitHub Pages deployment workflow in `.github/workflows/deploy-pages.yml`

The design language is intentionally industrial and premium: dark steel palette, safety yellow accents, strong headings, technical listing cards, and responsive layout behavior.

## Directory structure

```text
content/
  site.json
  inventory.json
  testimonials.json
scripts/
  build_site.py
src-assets/
  styles.css
  app.js
  logo.svg
  hero-yard.svg
.github/workflows/
  deploy-pages.yml
docs/                  # generated output (commit this for Pages)
```

## Content handover contract

### `content/site.json`
Global site metadata and section content:
- brand/site info
- base path (`site.base_path`) for GitHub Pages project sites
- hero copy
- trust badges
- FAQs

### `content/inventory.json`
Inventory source of truth:
- `categories`: category slugs and descriptions
- `listings`: machine records with technical details  
  (hours, power, operating weight, serial, price, location, date added, etc.)

### `content/testimonials.json`
Customer testimonials rendered on the home page.

## Build and regenerate docs

```bash
python3 scripts/build_site.py
```

This command:
1. Deletes and recreates `docs/`
2. Copies shared assets from `src-assets/` to `docs/assets/`
3. Generates local placeholder SVG machine images per listing
4. Renders:
   - `docs/index.html` (home)
   - `docs/about.html`
   - `docs/contact.html`
   - category pages (`docs/categories/*.html`)
   - listing detail pages (`docs/listings/*.html`)
5. Writes `docs/.nojekyll` to avoid Jekyll processing issues

## Update workflow (handover steps)

1. Edit content in `content/*.json` (no HTML editing required for normal updates).
2. Run `python3 scripts/build_site.py`.
3. Review generated pages in `docs/`.
4. Commit both content changes and regenerated `docs/`.
5. Push branch and open/update PR.

## Front-end behavior included

- Home page inventory search/filter/sort:
  - category
  - newest
  - price
  - hours
- Listing detail image gallery controls (prev/next + thumbnails)
- Mailto-based enquiry forms (no backend dependency)

## GitHub Pages deployment

Workflow file: `.github/workflows/deploy-pages.yml`

- Triggers on push to `main` and manual dispatch
- Rebuilds site with `python3 scripts/build_site.py`
- Uploads `docs/` as Pages artifact and deploys

### Important: base path handling

Set `site.base_path` in `content/site.json` to your project site path:

- For repo `https://github.com/<owner>/machinery-site-template`, use:
  - `"/machinery-site-template"`
- For root-domain/user pages, set `"/"` or empty string.

All internal links and assets are generated using that base path.
