# rallydot-rest

Home page for **Rallydot — Pixel Volley Arcade · 랠리닷 배구**, served at <https://rallydot.ipe.rest>.

| Field | Value |
|---|---|
| Status | In development (the game is not on any store yet) |
| Site | <https://rallydot.ipe.rest> (GitHub Pages) |
| Languages | 12 — en, ko, ja, zh-Hant, es, pt-BR, fr, de, id, th, vi, tr |
| Operator | Davy Kim (ipe Studio) |
| Foundry | F-045 |
| Stack | Python 3.8+ standard library only, plus the vendored `ipe_web_kit` |

## 개요 (Overview)

`rallydot-rest` is the static marketing and journal site for the mobile game **Rallydot**
(`name_ko`: 랠리닷 배구). It is not the game itself — it holds the home page, the play
page, the privacy policy, the terms and the journal.

The site is written in Python and driven by data, with no framework and no build daemon:

- `games.json` is the single source of truth for the game's name, domain, operator,
  languages, theme colour and asset version.
- `content/` holds the sources — one i18n JSON per language, Markdown page sources, and
  journal posts written as `en` + `ko` pairs.
- `scripts/build_site.py` reads those sources and writes the static output into the repo
  root: the English site at `/`, every other language under `/<lang>/`.
- GitHub Pages serves the committed output; `.github/workflows/deploy.yml` rebuilds and
  publishes on every push to `main`.

Everything under the generated URLs (`index.html`, `/<lang>/…`, `privacy/`, `terms/`,
`contact/`, `play/`, `journal/`, `404.html`, `sitemap.xml`, `robots.txt`, `llms.txt`,
`assets/ipe-lang.js`) is output. Never edit it by hand — edit the source and rebuild.

## 빠른 시작 (Quick start)

There is nothing to install: the build uses only the Python standard library. The one
exception is the private kit, which must be synced once from a local kit clone.

```sh
# 0) one-time: install the private kit pinned in vendor/ipe_web_kit.lock
python3 scripts/kit_lock.py sync --kit ~/Developer/ipe_web_kit

# 1) validate the sources without writing anything
python3 scripts/build_site.py --check

# 2) build the site into the repo root (or a scratch folder)
python3 scripts/build_site.py
# --root builds into a *repo-shaped* copy: the target must itself contain games.json,
# content/ and assets/ (e.g. `rsync -a --exclude=.git ./ /tmp/rallydot-build/` first);
# --root is how the gate writes a throwaway copy — use it when you must not touch the repo root.
python3 scripts/build_site.py --root /tmp/rallydot-build

# 3) preview locally (any static server works)
python3 -m http.server 8000     # open http://localhost:8000/
```

## 폴더 구조 (Structure)

| Path | What it is |
|---|---|
| `games.json` | the single source of truth (name, `name_ko`, domain, operator, `langs`, `main_langs`, theme colour, `asset_version`) |
| `content/i18n/<lang>.json` | UI strings + home copy, one file per language (the same `KEYS` in every file) |
| `content/pages/<lang>/{privacy,terms,contact}.md` | page sources (front matter + Markdown, `{{GAME}}` `{{DOMAIN}}` `{{OPERATOR}}` `{{EMAIL}}` `{{EFFECTIVE}}` placeholders) |
| `content/journal/<slug>.en.md` + `<slug>.ko.md` | journal posts — en + ko only, one slug per pair |
| `content/journal/.gitkeep` | keeps the (otherwise empty) journal source folder in git |
| `assets/` | `site.css`, `site.js`, `favicon.svg`, `logo.svg`, `hero.svg`, `icon-180.png`, `og-image.png` — hand-written; `assets/ipe-lang.js` is generated |
| `scripts/build_site.py` | the generator (home, play page, pages, journal, 404, sitemap, robots, llms) |
| `scripts/check.sh` | the green gate (kit pin, sources, unit tests, up-to-date build, sitemap) |
| `scripts/check_sitemap.py` | validates `sitemap.xml` against the built site (offline; `--live` also checks HTTP 200) |
| `scripts/kit_lock.py` | installs / verifies the private `ipe_web_kit` against `vendor/ipe_web_kit.lock` |
| `scripts/indexnow.py` | notifies IndexNow (Bing, Naver, Yandex) about new or changed URLs — run after deploy |
| `scripts/frontmatter.py` | shared front-matter parser for the page and journal sources |
| `tests/` | the `unittest` suite run by `check.sh` |
| `vendor/ipe_web_kit.lock` | the pin (tag + commit + manifest hash) of the private `ipe_web_kit` |
| `vendor/ipe_web_kit/` | the installed private kit (never committed; see 「설정·비밀」) |
| `.github/workflows/deploy.yml` | the green gate, then GitHub Pages publish on push to `main` |
| `.github/actions/ipe-web-kit/` | composite action that checks out the private kit with a deploy key |

Generated output (never edit by hand): `index.html`, `/<lang>/…`, `play/`, `privacy/`,
`terms/`, `contact/`, `journal/`, `404.html`, `sitemap.xml`, `robots.txt`, `llms.txt`,
`assets/ipe-lang.js`.

## 아키텍처 (Architecture)

One Python module, one pass, data in → static HTML out.

- **`games.json` first.** `load_game()` runs at import time and requires every key in
  `GAME_KEYS`. Name, domain, operator, languages, theme colour and `asset_version` are read
  from it — nothing downstream hard-codes them.
- **Context, then build.** `make_ctx()` loads the i18n files, the page sources and the
  journal posts, computes the set of complete languages, and collects validation errors.
  `build_all(ctx)` returns a `{relative path: text}` mapping. `main()` cleans the generated
  paths and writes that mapping — so a build is deterministic and `--check` can compare.
- **en at the root, the rest under `/<lang>/`.** `LANGS` comes from `games.json`; `MAIN_LANGS`
  (`en`, `ko`) must be complete. Languages are ordered as in `games.json`, which is also the
  language-switcher order.
- **Journal is en + ko only.** `JOURNAL_LANGS = ("en", "ko")`. Posts are `<slug>.<lang>.md`
  pairs sharing one slug; the other ten languages show no journal pages and their nav/footer
  link to the English journal. Output: `/journal/`, `/journal/<slug>/`, `/journal/feed.xml`
  and the same under `/ko/`.
- **The private kit drives cross-cutting bits.** `assets/ipe-lang.js` is copied from
  `ipe_web_kit.langswitch`, and the language names come from `ipe_web_kit.languages`.
- **SEO surface.** `build_sitemap()` writes `sitemap.xml` with reciprocal `hreflang` plus
  `x-default`; `build_llms()` writes `llms.txt`; `robots.txt` lists the AI crawler rules.
  `404.html` is generated too. `check_sitemap.py` re-reads the built tree and checks it.

## 테스트·품질 (Tests)

The gate is `scripts/check.sh`; it exits non-zero on the first failure and prints `GREEN`
when everything passes.

```sh
bash scripts/check.sh                # kit pin, sources, tests, up-to-date build, sitemap
bash scripts/check.sh --all-langs    # also require every language in games.json for every page
```

Inside the gate:

1. `scripts/kit_lock.py check` — `vendor/ipe_web_kit/` is present, untouched and exactly
   the locked kit.
2. `build_site.py --check` — validates sources only (with `--all-langs`, `--require-all`).
3. `python3 -m unittest discover -s tests -q` — the unit suite.
4. Up-to-date build — the generator writes into a temp copy and the committed output must
   match byte for byte (a stale `index.html` / `sitemap.xml` fails here). The diff skips
   `assets/` (plus `content/`, `scripts/`, `tests/`, `docs/`, `ops/`, `.github/`, `*.md`,
   `CNAME`, `.nojekyll`): `assets/` holds hand-written `site.css` / `site.js` / SVGs / PNGs
   that the build does not regenerate, and `assets/ipe-lang.js` is a copy of the pinned kit,
   so the kit pin step covers it instead. Only `llms.txt` and `robots.txt` are compared
   individually.
5. `scripts/check_sitemap.py` — sitemap validity, on-domain URLs, files on disk, `hreflang`
   reciprocity, and no future `<lastmod>`.

The unit suite in `tests/` covers the generator (`tests/test_build_site.py`), the sitemap
checker (`tests/test_check_sitemap.py`) and the kit pin (`tests/test_kit_lock.py`).

`scripts/check_sitemap.py --live` additionally fetches every URL and requires HTTP 200 — run
it after the site is published, not in the gate.

## 빌드·배포 (Build & release)

Deploy is automated and the gate is mandatory.

- `.github/workflows/deploy.yml` runs on every push to `main` (and on manual dispatch). The
  `check` job installs the private kit through `.github/actions/ipe-web-kit` and runs
  `bash scripts/check.sh`. Only if that is green does the `deploy` job assemble the site
  (repo root minus `content/`, `scripts/`, `tests/`, `vendor/`, `games.json` and `*.md`) and
  publish it to GitHub Pages.
- **`CNAME` must equal the domain in `games.json`** — `make_ctx()` fails the build otherwise.
  Today both are `rallydot.ipe.rest`.
- Bumping `asset_version` in `games.json` changes the `?v=` cache-busting query on
  `assets/site.css` and `assets/site.js`; bump it whenever those files change.
- After a publish, `python3 scripts/indexnow.py --today` (or explicit URLs) notifies IndexNow.

Local release of a small edit is therefore: `bash scripts/check.sh` → commit source +
regenerated output → push to `main`.

## 설정·비밀 (Config)

No `.env` and no runtime configuration file.

- **Public, in-repo config** lives in `games.json` (name, domain, operator, email, languages,
  `theme_color`, `asset_version`).
- **The one secret** is `IPE_WEB_KIT_DEPLOY_KEY` — a read-only deploy key for the private kit
  repo (`blessu76/ipe_web_kit`). It is held in GitHub repository secrets and used only by
  `.github/actions/ipe-web-kit`. It is not needed for a local build.
- **Locally**, the private kit is installed once with
  `python3 scripts/kit_lock.py sync --kit ~/Developer/ipe_web_kit` (see 「빠른 시작」). The
  kit source is never committed — only `vendor/ipe_web_kit.lock` (tag + commit + manifest
  hash) is.
- The IndexNow key is a public file: a repo-root `<32 hex>.txt` whose single line is the key
  (not a secret; see `scripts/indexnow.py`).

## 다국어·에셋 (i18n & assets)

**Languages.** The list and its order come from `langs` in `games.json`; `en` is the human
original and lives at the root, `ko` is the human Korean original under `/ko/`, and the
other ten are AI translations. `main_langs` (`en`, `ko`) are mandatory; a language is built
only once it has `content/i18n/<lang>.json` and all three `content/pages/<lang>/*.md`. Every
i18n file must define the same `KEYS` (see `build_site.py`).

**Journal.** Written in en + ko only, as `content/journal/<slug>.en.md` + `<slug>.ko.md`
pairs. Front matter: `title`, `description`, `published` (`YYYY-MM-DDTHH:MM+09:00`, KST), and
optional `updated` / `excerpt`. A post dated after today (KST) is validated but not written.

**Assets.** `assets/` is hand-written except `assets/ipe-lang.js`, which the build copies
from the kit's language switcher. `CNAME` and `.nojekyll` are static.

**Text safety.** `build_site.py` refuses `FORBIDDEN` strings in public text (local paths,
internal tool names, secret markers) and both the build and `check_sitemap.py` cross-check
the sitemap against the files on disk, so a language cannot silently go half-built.

## 결정 기록 (Decisions)

The choices that shape this repo, and why:

- **Static, generated, committed output.** No framework, no server, no build daemon. GitHub
  Pages serves committed files, so the generated output is committed too and the gate
  enforces that it is up to date.
- **Python standard library only.** One less toolchain to install and pin; the only external
  dependency is the vendored, hash-pinned `ipe_web_kit`.
- **`games.json` as the single source of truth.** A name, domain, language list or asset
  version changes in exactly one place, and the build, the CNAME check, `llms.txt`, JSON-LD
  and the sitemap all read from there.
- **The private kit is vendored, never committed.** Only its pin is in the repo; this keeps
  the public repo free of private source while staying reproducible (tag + commit +
  manifest hash).
- **en at the root.** The English site is the canonical URLs; the other languages are
  prefixed and marked as AI translations, which keeps `hreflang` and the sitemap simple.
- **Journal in en + ko only.** Posts ship in the two human-written languages; AI-translated
  languages link to the English journal instead of carrying a machine translation.
- **`scripts/check.sh` is the single green gate.** Local and CI run the same script, so
  "green" means the same thing on both.

## AI 작업 안내 (For AI agents)

Start with **[AGENTS.md](AGENTS.md)** — commands, a code map, the rules, what not to do, and
the definition of done for this repo. **[CLAUDE.md](CLAUDE.md)** is the Claude-specific
entry point and begins with `@AGENTS.md`.

In short: read `games.json` and the relevant `scripts/` / `content/` files before changing
anything, never hand-edit generated output (rebuild instead), never edit the vendored
`ipe_web_kit`, keep docs describing the site in the foundry rather than this repo, and run
`bash scripts/check.sh` (it must print `GREEN`) before committing.
