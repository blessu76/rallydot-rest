# AGENTS.md — rallydot-rest

Notes for AI agents working in this repo. It is the static site for the mobile game
**Rallydot** (랠리닷 배구) at <https://rallydot.ipe.rest>. Read `README.md` first; this file is
the short version you must follow.

## 명령 (Commands)

Run everything from the repo root. The build uses only the Python standard library.

```sh
python3 scripts/kit_lock.py sync --kit ~/Developer/ipe_web_kit   # one-time: install the private kit
python3 scripts/build_site.py --check       # validate sources, write nothing
python3 scripts/build_site.py               # build the site into the repo root
python3 scripts/build_site.py --require-all # also require every language in games.json
bash scripts/check.sh                       # the green gate — must print GREEN before a commit
bash scripts/check.sh --all-langs           # the gate plus every-language completeness
python3 -m unittest discover -s tests -q    # just the unit tests
python3 scripts/check_sitemap.py            # just the sitemap check (add --live after deploy)
python3 scripts/indexnow.py --today         # notify IndexNow — only after a publish, and ask first (outbound)
```

The key is a repo-root file named `<32 hex>.txt` whose single line is the key itself (public,
not a secret). Keep the key value out of documentation. Commit and publish the key file before
submitting URLs to IndexNow; `--dry-run` only reads the local file (see 「규칙」).

## 코드 지도 (Code map)

| Path | What |
|---|---|
| `games.json` | single source of truth: name, `name_ko`, domain, operator, `langs`, `main_langs`, `theme_color`, `asset_version` |
| `scripts/build_site.py` | the generator — `load_game()`, `make_ctx()`, `build_all()`, `main()`; walks home, play page, pages, journal, 404, sitemap, robots, llms |
| `scripts/check.sh` | the gate: kit pin → sources → unit tests → up-to-date build → sitemap |
| `scripts/check_sitemap.py` | validates `sitemap.xml` against the built tree (offline; `--live` also checks HTTP 200) |
| `scripts/kit_lock.py` | installs / verifies `vendor/ipe_web_kit` against `vendor/ipe_web_kit.lock` |
| `scripts/indexnow.py` | IndexNow notification after deploy |
| `scripts/frontmatter.py` | shared front-matter parser |
| `content/i18n/<lang>.json` | UI strings + home copy, one file per language, same `KEYS` everywhere |
| `content/pages/<lang>/{privacy,terms,contact}.md` | page sources (front matter + Markdown) |
| `content/journal/<slug>.{en,ko}.md` | journal posts — en + ko pairs sharing one slug |
| `assets/` | `site.css`, `site.js`, SVGs, PNGs (hand-written); `assets/ipe-lang.js` is generated |
| `tests/` | `unittest` suite run by `check.sh` |
| `vendor/ipe_web_kit.lock` | the pin (tag + commit + manifest hash) of the private kit |
| `.github/workflows/deploy.yml` | green gate, then GitHub Pages publish on push to `main` |
| `.github/actions/ipe-web-kit/` | composite action that fetches the private kit with a deploy key |

Generated output — never edit by hand: `index.html`, `/<lang>/…`, `play/`, `privacy/`,
`terms/`, `contact/`, `journal/`, `404.html`, `sitemap.xml`, `robots.txt`, `llms.txt`,
`assets/ipe-lang.js`.

## 규칙 (Rules)

- `games.json` is the single source of truth. Change a name, domain, language list, theme
  colour or asset version there, never in code or in generated HTML.
- A content change is made in `content/` and then **rebuilt** — the committed output must
  match `python3 scripts/build_site.py` byte for byte (the gate enforces this). The gate's
  diff skips `assets/`: those files are hand-written (`site.css`, `site.js`, SVGs, PNGs) and
  the generated `assets/ipe-lang.js` output copy is left out of the comparison too, so what
  the kit pin step verifies is the installed kit source under `vendor/ipe_web_kit/` (its
  files decided by `vendor/ipe_web_kit/MANIFEST.sha256`), not the deployed `assets/ipe-lang.js`.
  `llms.txt` and `robots.txt` are compared on their own.
- After editing `assets/site.css` or `assets/site.js`, bump `asset_version` in
  `games.json` (it is the `?v=` cache-busting query).
- Every i18n file must define the same `KEYS`; a new key in `en` needs the key in the other
  eleven files. A language is built only with its `i18n/<lang>.json` and all three
  `content/pages/<lang>/*.md`.
- Journal posts are en + ko only, as `<slug>.en.md` + `<slug>.ko.md`. `published` is
  `YYYY-MM-DDTHH:MM+09:00` (KST); a future-dated post is validated but not written.
- `CNAME` must always equal the domain in `games.json`.
- IndexNow: `scripts/indexnow.py` reads the repo-root key file (`<32 hex>.txt`) locally.
  Commit and publish the key file before submitting URLs to IndexNow — a real submission
  gets HTTP 403 until the file is reachable on the site. Keep the key value out of
  documentation (see 「명령」).
- Keep the docs describing the site in the foundry, not in this repo — the web source of
  truth is `~/Developer/_ipe/foundry/F-045_rallydot/web/`.
- Before committing: `bash scripts/check.sh` must print `GREEN`.
- **Group-branch integration and `push` happen only when explicitly instructed.** Agents and
  helpers do not merge a group branch or push on their own; the owner ships.
- **Before any push, `git diff --stat` must show 0 deleted files.** A push that silently
  drops files is a failure to fix, not to work around.
- **A push to `main` starts the GitHub Actions deploy** — it is the release action, not an
  ordinary save.
- **If the change is a UI change** (layout or styles), render the affected pages with
  Playwright at **320, 375, 768 and 1280 px** and confirm them *before* pushing — the gate
  checks content and a stale build, not how the page renders.

## 하지 말 것 (Don't)

- **Never edit generated files by hand** — `index.html`, `404.html`, `sitemap.xml`,
  `robots.txt`, `llms.txt`, `assets/ipe-lang.js`, `/<lang>/`, `play/`, `privacy/`, `terms/`,
  `contact/`, `journal/`. Edit the source and rebuild.
- **Never edit the private kit** — `vendor/ipe_web_kit/` (and its source repo) is read-only
  here. Propose a module change to the kit owner instead; the gate fails if the kit differs
  from the lock.
- **Never commit kit source.** Only `vendor/ipe_web_kit.lock` is tracked; the kit itself is
  installed locally and ignored.
- **Never put local paths or internal tool names in public text.** `build_site.py` refuses
  `FORBIDDEN` strings (e.g. `/Users/`, `ipe-harness`, `ipe-room`, secret markers) in built
  output.
- **Never read, print or commit secrets** (`.env`, keys, tokens). The only secret this repo
  uses is the CI `IPE_WEB_KIT_DEPLOY_KEY`; it is not needed locally.
- **Never skip the gate.** A stale build, a wrong `CNAME` or a bad sitemap must be fixed, not
  worked around.

## 완료 기준 (Definition of done)

- `bash scripts/check.sh` prints `GREEN` (and `bash scripts/check.sh --all-langs` if the
  change touches languages or completeness).
- The regenerated output is committed with the source change that caused it.
- No generated file was edited by hand, and `git diff --stat` shows 0 deleted files.
- If the change is a UI change, the pages were render-checked with Playwright at 320, 375,
  768 and 1280 px before the push.
- If you published, `python3 scripts/check_sitemap.py --live` passes afterwards.

## 브랜치·커밋

- Work happens on a feature branch; the default line lives on `main`, and a push to `main`
  is what starts the GitHub Pages deploy (the deploy job copies the committed output, it does
  not rebuild). Do not force-push shared history.
- Group-branch integration and `push` happen only when explicitly instructed.
- Keep a commit to one idea; write the message in the imperative ("fix:", "design:", "docs:"),
  matching the existing log.
- Commit the source change and the regenerated output together, so the tree stays green.

`CLAUDE.md` is the Claude-specific entry point and starts with `@AGENTS.md`.
