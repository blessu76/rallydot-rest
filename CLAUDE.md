@AGENTS.md

# Claude notes — rallydot-rest

The line above pulls in `AGENTS.md`; everything there applies. Only Claude-specific points
are repeated here.

- This is the static site repo for **Rallydot** (랠리닷 배구) at <https://rallydot.ipe.rest>.
  It is not the game — the game lives elsewhere; keep site docs in the foundry.
- `games.json` is the single source of truth; the build is `python3 scripts/build_site.py`.
- Never hand-edit generated output (`index.html`, `/<lang>/…`, `sitemap.xml`, `robots.txt`,
  `llms.txt`, `404.html`, `assets/ipe-lang.js`) — rebuild instead.
- Never edit the vendored private `ipe_web_kit` — propose a module change to its owner.
- `bash scripts/check.sh` must print `GREEN` before you commit.
