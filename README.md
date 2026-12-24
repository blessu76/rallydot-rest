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
- GitHub Pages serves the committed output; `.github/workflows/deploy.yml` publishes on every
  push to `main`. The gate only ever builds a **throwaway copy** to compare against the
  committed output, while the deploy job **copies the committed output** as-is — so what ships
  is exactly what is committed, and the source edit and its regenerated output must be
  committed together.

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

# 2) build the site into the repo root
python3 scripts/build_site.py

# ...or into a throwaway *repo-shaped* copy — the way the gate does it, so the repo root
# is left untouched. --root reads the sources from the target, so the target must contain
# games.json, content/ and assets/ first: an empty folder fails the language-completeness
# check. Copy the repo there first, then build into it (this mirrors scripts/check.sh).
tmp="$(mktemp -d)"; rsync -a --exclude='.git' ./ "$tmp/"
python3 scripts/build_site.py --root "$tmp"   # writes the generated site into "$tmp"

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
4. Up-to-date build — the gate `rsync`s the repo into a temp copy and runs
   `build_site.py --root <that copy>` there, then the committed output must match byte for
   byte (a stale `index.html` / `sitemap.xml` fails here). So the **check** path builds a
   throwaway copy, while **release** copies the committed output as-is (see 「빌드·배포」).
   The diff skips
   `assets/` (plus `content/`, `scripts/`, `tests/`, `docs/`, `ops/`, `.github/`, `*.md`,
   `CNAME`, `.nojekyll`): `assets/` holds hand-written `site.css` / `site.js` / SVGs / PNGs
   that the build does not regenerate, and the `assets/ipe-lang.js` output copy is left out
   of the comparison too, so what step 1 validates is the installed kit source under
   `vendor/ipe_web_kit/` — its files decided by `vendor/ipe_web_kit/MANIFEST.sha256`
   (`kit_lock.py` → `vendor.py verify`). Only `llms.txt` and `robots.txt` are compared
   individually.
5. `scripts/check_sitemap.py` — sitemap validity, on-domain URLs, files on disk, `hreflang`
   reciprocity, and no future `<lastmod>`.

The unit suite in `tests/` covers the generator (`tests/test_build_site.py`), the sitemap
checker (`tests/test_check_sitemap.py`) and the kit pin (`tests/test_kit_lock.py`).

`python3 scripts/check_sitemap.py --live` additionally fetches every URL and requires HTTP 200 —
run it after the site is published, not in the gate.

## 빌드·배포 (Build & release)

Deploy is automated and the gate is mandatory.

- **One branch line, and main is what deploys.** Work lands on a feature branch; a room's
  work is gathered on its group branch and only integrated upward when the owner says so.
  Agents and helpers **do not merge a group branch or push on their own** — group-branch
  integration and `push` happen only when explicitly instructed. The default line lives on
  `main`, and **a push to `main` is what starts the GitHub Actions deploy**, so treat it as
  the release action, not as an ordinary save.
- **Before any push, prove nothing was deleted:**
  `git diff --stat` (with the target branch) must show a deleted-file count of 0. A push that
  silently drops files is treated as a failure to fix, not to work around.
- **UI changes are verified before deploy.** If a change touches layout or styles
  (`assets/site.css`, `assets/site.js`, generated HTML), render the affected pages with
  Playwright at **320, 375, 768 and 1280 px** and confirm they look right *before* pushing —
  the gate checks content and a stale build, not how the page actually renders.
- `.github/workflows/deploy.yml` runs on every push to `main` (and on manual dispatch). The
  `check` job installs the private kit through `.github/actions/ipe-web-kit` and runs
  `bash scripts/check.sh` (which builds a throwaway copy; see 「테스트·품질」). Only if that is
  green does the `deploy` job **copy the committed output** — repo root minus `content/`,
  `scripts/`, `tests/`, `vendor/`, `games.json` and `*.md` — and publish it to GitHub Pages.
  The deploy job does not rebuild; it ships exactly what is committed, so the committed
  output must already be the generator's output.
- **`CNAME` must equal the domain in `games.json`** — `make_ctx()` fails the build otherwise.
  Today both are `rallydot.ipe.rest`.
- Bumping `asset_version` in `games.json` changes the `?v=` cache-busting query on
  `assets/site.css` and `assets/site.js`; bump it whenever those files change.
- **IndexNow is an outbound network call and needs approval.** After a publish,
  `python3 scripts/indexnow.py --today` (or explicit URLs) notifies IndexNow (Bing, Naver,
  Yandex) — confirm before running it, since it sends data to a third party. It also requires
  the repo-root `<32 hex>.txt` key file to already be live (see 「설정·비밀」).

Local release of a small edit is therefore: `bash scripts/check.sh` → (UI change? render-check
at 320/375/768/1280 px) → `git diff --stat` shows 0 deletions → commit source + regenerated
output → push to `main` (which triggers deploy) → after publish, `python3 scripts/check_sitemap.py --live`.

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
  (not a secret; see `scripts/indexnow.py`). Keep the key value out of documentation. Commit
  and publish the key file before submitting URLs to IndexNow; notifying IndexNow is an
  outbound network call, so ask before sending.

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
`ipe_web_kit`, keep docs describing the site in the foundry rather than this repo
(`~/Developer/_ipe/foundry/F-045_rallydot/web/`), and run `bash scripts/check.sh` (it must
print `GREEN`) before committing.
