import json
import re
import shutil
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from helpers import REPO
import build_site as bs
import check_sitemap as cs


class SiteTests(unittest.TestCase):
    def test_games_json_drives_names(self):
        g = json.loads((REPO / "games.json").read_text(encoding="utf-8"))
        self.assertEqual(bs.DOMAIN, g["domain"])
        self.assertEqual((REPO / "CNAME").read_text().strip(), g["domain"])

    def test_all_languages_complete(self):
        ctx, errs = bs.make_ctx(REPO, require_all=True)
        self.assertEqual(errs, [])
        self.assertEqual(set(ctx.langs), set(bs.LANGS))

    def test_build_has_required_files(self):
        ctx = bs.make_ctx(REPO, require_all=True)[0]
        files = bs.build_all(ctx)
        for want in ("index.html", "404.html", "sitemap.xml", "robots.txt", "llms.txt"):
            self.assertIn(want, files)
        for l in ctx.langs:
            self.assertIn((bs.lp(l).lstrip("/") + "/" if l != "en" else "") + "index.html".lstrip("/") or "index.html", files)
            for slug in bs.PAGE_SLUGS:
                rel = bs.path_page(l, slug).lstrip("/") + "index.html"
                self.assertIn(rel, files, "%s/%s" % (l, slug))

    def test_play_page_is_generated_for_every_language(self):
        ctx = bs.make_ctx(REPO, require_all=True)[0]
        files = bs.build_all(ctx)
        for lang in ctx.langs:
            rel = (lang + "/" if lang != "en" else "") + "play/index.html"
            with self.subTest(lang=lang):
                self.assertIn(rel, files)
                self.assertIn(bs.esc(ctx.t(lang, "play_side_title")), files[rel])
                self.assertIn(bs.esc(ctx.t(lang, "play_top_title")), files[rel])
                self.assertIn(bs.esc(ctx.t(lang, "play_coming_soon")), files[rel])
                self.assertIn('id="daily"', files[rel])
                self.assertIn('id="pro"', files[rel])
                self.assertIn('href="/"' if lang == "en" else 'href="/%s/"' % lang, files[rel])
                home = files["index.html" if lang == "en" else lang + "/index.html"]
                prefix = "" if lang == "en" else "/" + lang
                self.assertIn('href="%s/play/#daily"' % prefix, home)
                self.assertIn('href="%s/play/#pro"' % prefix, home)
        self.assertIn(bs.SITE + "/play/", bs.build_sitemap(ctx))

    def test_every_page_lists_all_hreflang(self):
        ctx = bs.make_ctx(REPO)[0]
        files = bs.build_all(ctx)
        h = files["index.html"]
        for l in ctx.langs:
            self.assertIn('hreflang="%s"' % l, h, l)
        self.assertIn('hreflang="x-default"', h)

    def test_translated_pages_point_to_original(self):
        ctx = bs.make_ctx(REPO)[0]
        files = bs.build_all(ctx)
        jp = files["ja/privacy/index.html"]
        self.assertIn("ai-note", jp)
        self.assertIn(bs.path_page("en", "privacy"), jp)

    def test_no_forbidden_text_in_output(self):
        ctx = bs.make_ctx(REPO)[0]
        for rel, text in bs.build_all(ctx).items():
            for bad in bs.FORBIDDEN:
                self.assertNotIn(bad, text, "%s leaked %r" % (rel, bad))

    def test_head_has_no_css_text_outside_style_or_script(self):
        class HeadTextParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.in_head = False
                self.skip_tag = None
                self.parts = []

            def handle_starttag(self, tag, attrs):
                if tag == "head":
                    self.in_head = True
                elif self.in_head and tag in ("style", "script"):
                    self.skip_tag = tag

            def handle_endtag(self, tag):
                if tag == self.skip_tag:
                    self.skip_tag = None
                elif tag == "head":
                    self.in_head = False

            def handle_data(self, data):
                if self.in_head and self.skip_tag is None:
                    self.parts.append(data)

        ctx = bs.make_ctx(REPO)[0]
        for rel, text in bs.build_all(ctx).items():
            if not rel.endswith(".html"):
                continue
            parser = HeadTextParser()
            parser.feed(text)
            with self.subTest(page=rel):
                self.assertNotRegex("".join(parser.parts), r"\{[^{}]*\}",
                                    "%s has CSS text outside <style>/<script>" % rel)

    def test_sitemap_is_consistent(self):
        errs, urls = cs.check(REPO)
        self.assertEqual(errs, [])
        self.assertTrue(urls)

    def test_retro_copy_is_localized(self):
        labels = (
            "console_power", "console_select", "section_rally", "section_courts", "section_dots", "section_daily",
            "section_pro", "section_journal", "score_score", "score_best", "score_chain", "mode_side_price", "daily_start", "daily_score",
        )
        ctx, errs = bs.make_ctx(REPO, require_all=True)
        self.assertEqual(errs, [])
        files = bs.build_all(ctx)
        for lang in ctx.langs:
            text = files["index.html" if lang == "en" else lang + "/index.html"]
            for key in labels:
                self.assertIn(bs.esc(ctx.t(lang, key)), text, "%s: %s" % (lang, key))
            if lang != "en":
                for english in ("POWER ON", "SELECT YOUR COURT", "TEAM A", "TEAM B", "PERFECT CHAIN", "COURT 01", "STAGE 012", "DAILY HIGH SCORE"):
                    self.assertNotIn(english, text, lang)

    def test_home_copy_matches_game_rules(self):
        ctx, errs = bs.make_ctx(REPO, require_all=True)
        self.assertEqual(errs, [])
        for lang in ctx.langs:
            text = bs.build_home(ctx, lang)[1]
            with self.subTest(lang=lang):
                self.assertIn("<small>$1.99</small>", text)
                self.assertIn("<b>×1</b>" + bs.esc(ctx.t(lang, "daily_start")), text)
                self.assertIn("<b>×5</b>" + bs.esc(ctx.t(lang, "daily_goal")), text)
                self.assertNotRegex(text, r"daily-stats.*<b>20</b>")
                self.assertIn("<small>" + bs.esc(ctx.t(lang, "daily_score")) + "</small>", text)

    def test_scoring_copy_uses_rally_rules_in_every_language(self):
        ctx, errs = bs.make_ctx(REPO, require_all=True)
        self.assertEqual(errs, [])
        for lang in ctx.langs:
            text = bs.build_home(ctx, lang)[1]
            with self.subTest(lang=lang):
                for key in ("score_dig", "score_set", "score_spike", "score_aria"):
                    self.assertIn(bs.esc(ctx.t(lang, key)), text)
                self.assertNotIn("+2", text)
                self.assertNotIn("+3", text)

    def test_perfect_and_ace_match_the_game_rules(self):
        # Source of truth (foundry style-tokens.md): PERFECT = well-timed DIG (receive),
        # ACE = a spike the rival cannot return. The judgement letters stay English in every language.
        ctx, errs = bs.make_ctx(REPO, require_all=True)
        self.assertEqual(errs, [])
        for lang in ctx.langs:
            with self.subTest(lang=lang):
                dig = ctx.t(lang, "score_dig")
                self.assertIn("PERFECT", dig, "%s: PERFECT must be tied to the DIG line" % lang)
                spike = ctx.t(lang, "score_spike")
                self.assertIn("ACE", spike, "%s: ACE must be tied to the spike line" % lang)
                for k in ("score_dig", "score_spike", "score_aria", "card1_p", "play_side_body"):
                    self.assertNotIn("wind", ctx.t(lang, k).lower())

    def test_home_scoreboard_is_arcade_not_head_to_head(self):
        # This is a solo score-chasing arcade: no YOU/RIVAL team board, but a SCORE/BEST panel.
        ctx, errs = bs.make_ctx(REPO, require_all=True)
        self.assertEqual(errs, [])
        for lang in ctx.langs:
            text = bs.build_home(ctx, lang)[1]
            with self.subTest(lang=lang):
                self.assertIn(bs.esc(ctx.t(lang, "score_score")), text)
                self.assertIn(bs.esc(ctx.t(lang, "score_best")), text)
                self.assertNotRegex(text, r"scoreboard.*\b12\b", "no 12 : 09 head-to-head board")

    def test_daily_copy_has_no_wind_and_announces_coming_soon(self):
        # The game has no wind mechanic; 'Today's rally' is one rally a day, same serve pattern for all,
        # and the site is pre-release so the daily reads as "coming soon".
        ctx, errs = bs.make_ctx(REPO, require_all=True)
        self.assertEqual(errs, [])
        for lang in ctx.langs:
            daily = ctx.t(lang, "daily_p")
            with self.subTest(lang=lang):
                self.assertNotIn("wind", daily.lower() if lang == "en" else daily)
                self.assertIn(bs.esc(ctx.t(lang, "daily_started")), bs.build_home(ctx, lang)[1])

    def test_language_switch_has_no_inline_handler(self):
        ctx = bs.make_ctx(REPO)[0]
        for rel, text in bs.build_all(ctx).items():
            if rel.endswith(".html"):
                self.assertNotIn(" onchange=", text, rel)
        js = (REPO / "assets" / "site.js").read_text(encoding="utf-8")
        self.assertIn("localStorage.setItem('ipe_lang',o.lang)", js)
        self.assertIn("location.search", js)
        self.assertIn("location.hash", js)

    def test_journal_lists_built_and_noindex_while_empty(self):
        ctx = bs.make_ctx(REPO)[0]
        files = bs.build_all(ctx)
        for l in ("en", "ko"):
            rel = bs.path_journal(l).lstrip("/") + "index.html"
            self.assertIn(rel, files)
            self.assertIn("noindex", files[rel])

    def test_robots_and_llms(self):
        ctx = bs.make_ctx(REPO)[0]
        files = bs.build_all(ctx)
        self.assertIn("Sitemap: %s/sitemap.xml" % bs.SITE, files["robots.txt"])
        self.assertIn(bs.NAME, files["llms.txt"])

    def test_unlisted_language_is_simply_not_built(self):
        # a language folder with no i18n/pages is skipped, not an error
        tmp = Path(tempfile.mkdtemp(prefix="rd-langs-"))
        try:
            for p in REPO.iterdir():
                if p.name in (".git", "vendor", "__pycache__"):
                    continue
                (shutil.copytree if p.is_dir() else shutil.copy2)(p, tmp / p.name)
            (tmp / "content" / "i18n" / "de.json").unlink()
            ctx, errs = bs.make_ctx(tmp)
            self.assertEqual(errs, [])
            self.assertNotIn("de", ctx.langs)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class HomeScrollTests(unittest.TestCase):
    """Guard the two narrow widths the owner called out: nothing may opt into a min width."""

    def setUp(self):
        self.css = (REPO / "assets" / "site.css").read_text(encoding="utf-8")

    def test_no_fixed_min_width_larger_than_viewport(self):
        # @media (min-width:...) breakpoints are fine; only element min-width could force a page scroll,
        # and the single wide one (the table) is contained by .table-wrap{overflow-x:auto}
        for m in re.finditer(r"(?<![\w-])min-width:\s*(\d+)px", self.css):
            if "@media" in self.css[max(0, m.start() - 12):m.start()]:
                continue
            if int(m.group(1)) > 420:
                self.assertIn("table", self.css[m.start():m.start() + 200],
                              "min-width %s outside a clipped table could force horizontal scroll" % m.group(1))

    def test_table_clip_allows_all_widths(self):
        self.assertIn(".table-wrap{overflow-x:auto", self.css.replace(" ", ""))

    def test_generated_pages_responsive(self):
        # every page must be width=device-width and free of inline fixed pixel widths that
        # could push past 320px; a table (if ever added) must sit inside .table-wrap
        ctx = bs.make_ctx(REPO)[0]
        for rel, text in bs.build_all(ctx).items():
            if not rel.endswith(".html"):
                continue
            self.assertIn('content="width=device-width,initial-scale=1"', text, rel)
            self.assertNotIn("<table", text.replace(".table-wrap", ""), rel)
            for m in re.finditer(r"style=[\"'][^\"']*\bwidth:\s*(\d{3,})px", text):
                self.assertLessEqual(int(m.group(1)), 420, "%s inline width %s" % (rel, m.group(1)))


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rd-journal-"))
        self.jdir = self.tmp / "content" / "journal"
        self.jdir.mkdir(parents=True)
        (self.tmp / "games.json").write_text((REPO / "games.json").read_text(encoding="utf-8"), encoding="utf-8")
        (self.tmp / "CNAME").write_text((REPO / "CNAME").read_text(encoding="utf-8"), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def post(self, slug, lang, published="2026-12-12T09:00+09:00"):
        body = "---\ntitle: Note %s\ndescription: A short note about Rallydot.\npublished: %s\n---\nBody text.\n" % (lang, published)
        (self.jdir / ("%s.%s.md" % (slug, lang))).write_text(body, encoding="utf-8")

    def test_en_ko_pair_is_accepted(self):
        self.post("hello", "en")
        self.post("hello", "ko")
        posts, errs = bs.load_journal(self.tmp)
        self.assertEqual(errs, [])
        self.assertEqual(posts[0]["slug"], "hello")

    def test_en_only_post_is_rejected(self):
        self.post("hello", "en")
        posts, errs = bs.load_journal(self.tmp)
        self.assertTrue(any("missing the ko version" in e for e in errs))

    def test_bad_slug_is_rejected(self):
        self.post("Hello_World", "en")
        self.post("Hello_World", "ko")
        posts, errs = bs.load_journal(self.tmp)
        self.assertTrue(any("slug" in e for e in errs))

    def test_bad_published_time_is_rejected(self):
        self.post("hello", "en", published="2026-12-12 09:00")
        self.post("hello", "ko", published="2026-12-12 09:00")
        posts, errs = bs.load_journal(self.tmp)
        self.assertTrue(any("published must be" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
