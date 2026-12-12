# rallydot-rest

Home page for **Rallydot — Pixel Volley Arcade · 도트 랠리 배구**, served at <https://rallydot.ipe.rest>.

A static site built by a Python 3.8+ stdlib-only generator (`scripts/build_site.py`) driven by `games.json`.
No framework, no build daemon: source in, static HTML out, deployed by GitHub Pages.

## Layout

| Path | What |
|---|---|
| `games.json` | the single source of truth (name, domain, operator, languages, theme colour, asset version) |
| `content/i18n/<lang>.json` | UI strings + home copy, one file per language (same `KEYS` in every file) |
| `content/pages/<lang>/{privacy,terms,contact}.md` | page sources (front matter + Markdown) |
| `content/journal/` | journal posts as `<slug>.en.md` + `<slug>.ko.md` pairs (en + ko only) |
| `assets/` | `site.css`, `site.js`, SVGs and PNGs (hand-written; `assets/ipe-lang.js` is generated) |
| `scripts/` | `build_site.py`, `check.sh`, `check_sitemap.py`, `kit_lock.py`, `indexnow.py` |
| `tests/` | `unittest` suite run by `check.sh` |
| `vendor/ipe_web_kit.lock` | the pin (tag + commit + manifest hash) of the private `ipe_web_kit` |

Generated output (never edit by hand): `index.html`, `/<lang>/…`, `privacy/`, `terms/`, `contact/`, `journal/`,
`404.html`, `sitemap.xml`, `robots.txt`, `llms.txt`, `assets/ipe-lang.js`.

## Build and check

```sh
python3 scripts/build_site.py            # write the site into the repo root
python3 scripts/build_site.py --check    # validate sources only
bash scripts/check.sh                     # the green gate (kit pin, sources, tests, up-to-date build, sitemap)
bash scripts/check.sh --all-langs         # also require every language in games.json
```

## The private kit

`ipe_web_kit` is private and is **never** committed — only its pin (`vendor/ipe_web_kit.lock`) is.
To install it locally, with a clone of the kit at `~/Developer/ipe_web_kit`:

```sh
python3 scripts/kit_lock.py sync --kit ~/Developer/ipe_web_kit
```

CI does the same through `.github/actions/ipe-web-kit` using the `IPE_WEB_KIT_DEPLOY_KEY` secret.
The kit is vendor-only: never edit it here — propose module changes to the kit owner instead.

## Deploy

`.github/workflows/deploy.yml` runs the green gate, then publishes to GitHub Pages on push to `main`.
`CNAME` must equal the domain in `games.json` (the build fails otherwise).
