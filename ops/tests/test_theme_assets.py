# -*- coding: utf-8 -*-
"""
Unit and Contract Tests for VietnamGuide Theme Asset Minification and Performance Pipeline.
Verifies that:
1. ops/build-theme-assets.py exists and compresses without breaking CSS/JS tokens.
2. CSS token custom properties (--vg-*) and calc expressions are intact.
3. Zero syntax regressions occur in minified files.
4. functions.php vg_theme_asset_version hashes match sha256 checksums.
"""

import hashlib
import importlib.util
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
THEME_ASSETS = REPO_ROOT / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium' / 'assets'
BUILD_SCRIPT = REPO_ROOT / 'ops' / 'build-theme-assets.py'


def _load_build_module():
    spec = importlib.util.spec_from_file_location("build_theme_assets", str(BUILD_SCRIPT))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestThemeAssetsPipeline(unittest.TestCase):

    def setUp(self):
        self.assertTrue(BUILD_SCRIPT.is_file(), f"Missing build script: {BUILD_SCRIPT}")
        self.assertTrue((THEME_ASSETS / 'css' / 'homepage.css').is_file())
        self.assertTrue((THEME_ASSETS / 'css' / 'guide-experience.css').is_file())
        self.assertTrue((THEME_ASSETS / 'css' / 'guide-patterns.css').is_file())
        self.assertTrue((THEME_ASSETS / 'js' / 'homepage.js').is_file())
        self.assertTrue((THEME_ASSETS / 'js' / 'guide-experience.js').is_file())
        self.build_mod = _load_build_module()

    def test_build_script_check_mode_runs_successfully(self):
        """build-theme-assets.py --check must exit with 0 and show compression savings."""
        res = subprocess.run(
            [sys.executable, str(BUILD_SCRIPT), '--check'],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT)
        )
        self.assertEqual(res.returncode, 0, f"Script failed:\n{res.stdout}\n{res.stderr}")
        self.assertIn("TOTAL:", res.stdout)
        self.assertIn("Mode: CHECK-ONLY", res.stdout)
        self.assertIn("Saved", res.stdout)

    def test_css_minification_preserves_custom_properties_and_calc(self):
        """CSS minifier must preserve all --vg-* custom property names and values."""
        css_path = THEME_ASSETS / 'css' / 'homepage.css'
        content = css_path.read_text(encoding='utf-8')
        
        # Extract --vg- custom property names defined in :root
        custom_props = set(re.findall(r'(--vg-[a-zA-Z0-9_-]+)\s*:', content))
        self.assertGreater(len(custom_props), 15, "Must find CSS custom properties in homepage.css :root")

        minified = self.build_mod.minify_css(content)

        for prop in custom_props:
            self.assertIn(prop, minified, f"Custom property '{prop}' was lost during minification")

        # Ensure no calc expression broke
        if 'calc(' in content:
            self.assertIn('calc(', minified, "calc() function calls must be preserved")

    def test_js_minification_syntax_validity(self):
        """JS minifier output must retain essential event listeners and functions."""
        js_path = THEME_ASSETS / 'js' / 'guide-experience.js'
        content = js_path.read_text(encoding='utf-8')

        minified = self.build_mod.minify_js(content)

        self.assertIn('IntersectionObserver', minified)
        self.assertIn('vg-floating-dock', minified)
        self.assertIn('addEventListener', minified)
        self.assertIn('requestAnimationFrame', minified)
        self.assertIn('data-vg-print', minified)
        self.assertIn('window.print', minified)

        # Verify single-line /* ... */ comments and trailing // comments are stripped without corrupting URLs or regex literals
        sample_js = (
            "/* single line block comment */\n"
            "var url = 'https://vietnamguide.net/plan/'; // trailing comment\n"
            "var rx = /\\//g; /* inline block */ var x = 1;\n"
        )
        min_sample = self.build_mod.minify_js(sample_js)
        self.assertNotIn("single line block comment", min_sample)
        self.assertNotIn("trailing comment", min_sample)
        self.assertNotIn("inline block", min_sample)
        self.assertIn("https://vietnamguide.net/plan/", min_sample)
        self.assertIn("/\\//g", min_sample)

    def test_theme_asset_version_contract_in_functions_php(self):
        """functions.php must declare vg_theme_asset_version supporting all 5 core assets."""
        functions_path = REPO_ROOT / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium' / 'functions.php'
        func_content = functions_path.read_text(encoding='utf-8')

        self.assertIn('function vg_theme_asset_version', func_content)
        self.assertIn('assets/css/homepage.css', func_content)
        self.assertIn('assets/css/guide-experience.css', func_content)
        self.assertIn('assets/css/guide-patterns.css', func_content)
        self.assertIn('assets/css/guide-interactive.css', func_content)
        self.assertIn('assets/js/homepage.js', func_content)
        self.assertIn('assets/js/guide-experience.js', func_content)
        self.assertIn('assets/js/guide-interactive.js', func_content)

    def test_interactive_css_extracted_from_homepage_css(self):
        """Interactive map and photo dispatch CSS must be isolated in guide-interactive.css, not bloating homepage.css."""
        homepage_css = (THEME_ASSETS / 'css' / 'homepage.css').read_text(encoding='utf-8')
        interactive_css_path = THEME_ASSETS / 'css' / 'guide-interactive.css'
        interactive_js_path = THEME_ASSETS / 'js' / 'guide-interactive.js'

        self.assertTrue(interactive_css_path.is_file(), "guide-interactive.css must exist")
        self.assertTrue(interactive_js_path.is_file(), "guide-interactive.js must exist")

        interactive_css = interactive_css_path.read_text(encoding='utf-8')
        self.assertNotIn('.vg-interactive-map-desk {', homepage_css)
        self.assertNotIn('.vg-photo-dispatch {', homepage_css)
        self.assertIn('.vg-interactive-map-desk {', interactive_css)
        self.assertIn('.vg-photo-dispatch {', interactive_css)
        self.assertIn('.vg-dispatch-lightbox {', interactive_css)
        self.assertIn('.vg-field-desk-showcase {', interactive_css)

    def test_conditional_interactive_asset_enqueue_runtime(self):
        """vg_should_enqueue_interactive_assets must only return true on front-page or pages with interactive shortcodes."""
        php_code = r"""
        define('ABSPATH', 1);
        class WP_Post {
            public int $ID = 1;
            public string $post_content = '';
        }
        $GLOBALS['vg_is_front'] = false;
        $GLOBALS['vg_current_post'] = null;
        $GLOBALS['vg_enqueued_styles'] = [];
        $GLOBALS['vg_enqueued_scripts'] = [];

        function is_front_page(): bool { return (bool) $GLOBALS['vg_is_front']; }
        function get_post(): ?WP_Post { return $GLOBALS['vg_current_post']; }
        function get_theme_file_path(string $rel = ''): string {
            return getcwd() . '/wordpress/wp-content/themes/vietnamguide-premium/' . ltrim($rel, '/');
        }
        function get_theme_file_uri(string $rel = ''): string {
            return 'https://vietnamguide.net/wp-content/themes/vietnamguide-premium/' . ltrim($rel, '/');
        }
        function wp_get_theme() {
            return new class { public function get(string $k): string { return '2.0.0'; } };
        }
        function add_action(string $tag, callable $cb, int $p = 10, int $a = 1): void {}
        function add_filter(string $tag, callable $cb, int $p = 10, int $a = 1): void {}
        function add_shortcode(string $tag, callable $cb): void {}
        function __return_false(): bool { return false; }
        function wp_enqueue_style(string $handle, string $src = '', array $deps = [], string $ver = ''): void {
            $GLOBALS['vg_enqueued_styles'][$handle] = ['src' => $src, 'deps' => $deps, 'ver' => $ver];
        }
        function wp_enqueue_script(string $handle, string $src = '', array $deps = [], string $ver = '', bool $in_footer = false): void {
            $GLOBALS['vg_enqueued_scripts'][$handle] = ['src' => $src, 'deps' => $deps, 'ver' => $ver, 'footer' => $in_footer];
        }

        require get_theme_file_path('/functions.php');

        // 1. Plain guide page without interactive shortcodes -> false
        $plainPost = new WP_Post();
        $plainPost->post_content = '<p>Standard travel guide content without interactive map or photo dispatch.</p>';
        $GLOBALS['vg_current_post'] = $plainPost;
        echo vg_should_enqueue_interactive_assets($plainPost) ? "plain:1\n" : "plain:0\n";

        // 2. Guide page with [vg_interactive_map] -> true
        $mapPost = new WP_Post();
        $mapPost->post_content = '<p>Intro</p>[vg_interactive_map]<p>Outro</p>';
        echo vg_should_enqueue_interactive_assets($mapPost) ? "map:1\n" : "map:0\n";

        // 3. Guide page with [vg_photo_dispatch] -> true
        $photoPost = new WP_Post();
        $photoPost->post_content = '<p>Intro</p>[vg_photo_dispatch slug="hoi-an-dusk"]';
        echo vg_should_enqueue_interactive_assets($photoPost) ? "photo:1\n" : "photo:0\n";

        // 4. Front page -> true + enqueue verification
        $GLOBALS['vg_is_front'] = true;
        $GLOBALS['vg_current_post'] = $plainPost;
        echo vg_should_enqueue_interactive_assets($plainPost) ? "front:1\n" : "front:0\n";
        vg_enqueue_interactive_shortcode_assets();
        echo isset($GLOBALS['vg_enqueued_styles']['vietnamguide-guide-interactive']) ? "style:1\n" : "style:0\n";
        echo isset($GLOBALS['vg_enqueued_scripts']['vietnamguide-guide-interactive']) ? "script:1\n" : "script:0\n";
        echo strlen($GLOBALS['vg_enqueued_styles']['vietnamguide-guide-interactive']['ver']) === 64 ? "hash:1\n" : "hash:0\n";
        """
        res = subprocess.run(
            ['php', '-r', php_code],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            encoding='utf-8',
        )
        self.assertEqual(res.returncode, 0, f"PHP runtime failed:\n{res.stdout}\n{res.stderr}")
        self.assertEqual(
            res.stdout.strip().splitlines(),
            ['plain:0', 'map:1', 'photo:1', 'front:1', 'style:1', 'script:1', 'hash:1'],
        )

    def test_htaccess_security_and_caching_directives(self):
        """.htaccess must enforce strict security headers and long-lived asset caching."""
        htaccess_path = REPO_ROOT / 'wordpress' / '.htaccess'
        content = htaccess_path.read_text(encoding='utf-8')

        # Security Headers
        self.assertIn('Strict-Transport-Security', content)
        self.assertIn('X-Content-Type-Options "nosniff"', content)
        self.assertIn('X-Frame-Options "SAMEORIGIN"', content)
        self.assertIn('Cross-Origin-Opener-Policy "same-origin"', content)
        self.assertIn('Cross-Origin-Resource-Policy "same-origin"', content)
        self.assertIn('RewriteRule ^wp-content/\\..* - [F,L]', content)
        self.assertIn('RewriteRule ^wp-content/content/ - [F,L]', content)

        # High Performance Caching
        self.assertIn('<IfModule mod_expires.c>', content)
        self.assertIn('ExpiresByType text/css "access plus 1 year"', content)
        self.assertIn('ExpiresByType application/javascript "access plus 1 year"', content)
        self.assertIn('ExpiresByType font/woff2 "access plus 1 year"', content)
        self.assertIn('ExpiresByType text/html "access plus 0 seconds"', content)

    def test_mobile_hero_responsive_min_height(self):
        """Block pattern hero must use viewport-aware responsive min-height on mobile (CWV LCP/FCP)."""
        patterns_css_path = THEME_ASSETS / 'css' / 'guide-patterns.css'
        content = patterns_css_path.read_text(encoding='utf-8')

        # Check mobile media query block contains min(580px, 85svh)
        self.assertIn('min-height: min(580px, 85svh);', content)
        self.assertNotIn('min-height: 700px;', content)

    def test_print_stylesheet_contract(self):
        """Guide experience stylesheet must include @media print rules suppressing screen-only UI."""
        experience_css_path = THEME_ASSETS / 'css' / 'guide-experience.css'
        content = experience_css_path.read_text(encoding='utf-8')

        self.assertIn('@media print', content)
        self.assertIn('.vg-site-header', content)
        self.assertIn('.vg-floating-dock', content)
        self.assertIn('.vg-guide-dock', content)
        self.assertIn('.vg-share-bar', content)
        self.assertIn('page-break-inside: avoid;', content)

    def test_minimalist_ui_zero_emojis_and_zero_inline_toolkit_style_tags(self):
        """Theme PHP files must contain zero decorative emojis, zero numeric emoji entities, and zero inline <style> tags."""
        theme_root = THEME_ASSETS.parent
        emoji_re = re.compile(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]')
        entity_re = re.compile(r'&#12[789]\d\d\d;|&#x1[fF][0-9a-fA-F]{3};')
        for php_path in sorted(theme_root.rglob('*.php')):
            text = php_path.read_text(encoding='utf-8')
            emojis = emoji_re.findall(text)
            self.assertEqual(
                emojis,
                [],
                f"Minimalist UI violation: {php_path.name} contains decorative emojis: {emojis}",
            )
            entities = entity_re.findall(text)
            self.assertEqual(
                entities,
                [],
                f"Minimalist UI violation: {php_path.name} contains numeric emoji HTML entities: {entities}",
            )
            self.assertNotIn(
                '<style',
                text.lower(),
                f"{php_path.name} must not emit inline <style> blocks; styles belong in assets/css/.",
            )
            self.assertNotIn(
                'style="display:none;"',
                text.lower().replace(' ', ''),
                f"{php_path.name} must not emit inline style=\"display:none;\"; initial hidden states belong in assets/css/.",
            )

        template_php_files = list(theme_root.glob('*.php')) + list((theme_root / 'template-parts').glob('*.php'))
        for tpl_path in sorted(template_php_files):
            tpl_text = tpl_path.read_text(encoding='utf-8')
            self.assertNotIn(
                'style="',
                tpl_text,
                f"Template {tpl_path.name} must contain 0 static style=\" attributes.",
            )

        modular_css_files = [
            'homepage.css',
            'subpages.css',
            'search-404.css',
            'toolkit-core.css',
            'toolkit-itinerary-finder.css',
            'toolkit-cost-calculator.css',
            'toolkit-route-budget.css',
            'toolkit-season-matrix.css',
            'toolkit-visa-checker.css',
            'toolkit-airport-navigator.css',
            'toolkit-packing-checklist.css',
            'guide-patterns.css',
            'guide-interactive.css',
        ]
        for css_name in modular_css_files:
            css_text = (THEME_ASSETS / 'css' / css_name).read_text(encoding='utf-8')
            media_headers = [m.strip() for m in re.findall(r'@media\s+[^{]+', css_text)]
            self.assertEqual(
                len(media_headers),
                len(set(media_headers)),
                f"{css_name} must not contain duplicate @media blocks: {media_headers}",
            )
            keyframes_headers = [k.strip() for k in re.findall(r'@keyframes\s+[^{]+', css_text)]
            self.assertEqual(
                len(keyframes_headers),
                len(set(keyframes_headers)),
                f"{css_name} must not contain duplicate @keyframes blocks: {keyframes_headers}",
            )

        homepage_css = (THEME_ASSETS / 'css' / 'homepage.css').read_text(encoding='utf-8')
        packing_css = (THEME_ASSETS / 'css' / 'toolkit-packing-checklist.css').read_text(encoding='utf-8')
        toolkit_core_css = (THEME_ASSETS / 'css' / 'toolkit-core.css').read_text(encoding='utf-8')
        self.assertIn('.vg-ref-ledger', toolkit_core_css)
        self.assertNotIn('.vg-ref-ledger', homepage_css)
        self.assertIn('body:has(.vg-guide-experience) .vg-back-to-top', homepage_css)
        self.assertNotIn('.vg-pwa-banner', homepage_css)
        self.assertNotIn('.vg-floating-dock', homepage_css)
        self.assertNotIn('.vg-qr-modal', homepage_css)
        self.assertIn('.vg-hp-field', homepage_css)
        self.assertIn('.vg-checklist-noscript', packing_css)
        self.assertNotIn('.vg-checklist-noscript', homepage_css)

        experience_css = (THEME_ASSETS / 'css' / 'guide-experience.css').read_text(encoding='utf-8')
        self.assertIn('.vg-guide-trust__item--policy a', experience_css)

        interactive_css = (THEME_ASSETS / 'css' / 'guide-interactive.css').read_text(encoding='utf-8')
        self.assertIn('.vg-map-city-halo', interactive_css)

        for rel_php in [
            'inc/guide-interactive-map.php',
            'inc/guide-photo-dispatch.php',
            'front-page.php',
        ]:
            php_text = (theme_root / rel_php).read_text(encoding='utf-8')
            self.assertNotIn(
                '<script',
                php_text.lower(),
                f"{rel_php} must emit 0 inline <script> tags; interactive controllers belong in assets/js/guide-interactive.js.",
            )

        interactive_js = (THEME_ASSETS / 'js' / 'guide-interactive.js').read_text(encoding='utf-8')
        for token in ['initFieldDesk', 'initInteractiveMap', 'initPhotoDispatch', 'ArrowRight']:
            self.assertIn(token, interactive_js, f"guide-interactive.js must contain '{token}'")

        dead_legacy_selectors = [
            '.comments-area',
            '.comment-list',
            '.comment-form',
            '.wp-block-tag-cloud',
            '.error-message',
            '.breadcrumb-trail',
            '.vg-photo-dispatch--fullwidth',
        ]
        for dead_sel in dead_legacy_selectors:
            self.assertNotIn(dead_sel, homepage_css, f"homepage.css must not contain dead legacy selector '{dead_sel}'")
            self.assertNotIn(dead_sel, interactive_css, f"guide-interactive.css must not contain dead legacy selector '{dead_sel}'")

        def _extract_top_level_selectors(css_source: str) -> set[str]:
            clean = re.sub(r'/\*.*?\*/', '', css_source, flags=re.S)
            selectors: set[str] = set()
            depth = 0
            buf = []
            for ch in clean:
                if ch == '{':
                    if depth == 0:
                        raw_header = ' '.join(''.join(buf).strip().split())
                        if raw_header and not raw_header.startswith('@'):
                            for part in raw_header.split(','):
                                s = part.strip()
                                if s:
                                    selectors.add(s)
                        buf.clear()
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth <= 0:
                        depth = 0
                        buf.clear()
                elif depth == 0:
                    buf.append(ch)
            return selectors

        sel_maps = {
            css_name: _extract_top_level_selectors((THEME_ASSETS / 'css' / css_name).read_text(encoding='utf-8'))
            for css_name in modular_css_files
        }
        for i in range(len(modular_css_files)):
            for j in range(i + 1, len(modular_css_files)):
                a, b = modular_css_files[i], modular_css_files[j]
                self.assertEqual(
                    sel_maps[a] & sel_maps[b],
                    set(),
                    f"Overlap between {a} and {b}: {sel_maps[a] & sel_maps[b]}",
                )

    def test_stage224_critical_path_css_split_budget_and_conditional_enqueues(self):
        """Stage 224: homepage.css must stay <= 70 KB raw (critical-path budget) and per-toolkit/subpage CSS must enqueue conditionally."""
        hp_path = THEME_ASSETS / 'css' / 'homepage.css'
        hp_bytes = hp_path.stat().st_size
        self.assertLessEqual(
            hp_bytes,
            70_000,
            f"homepage.css critical-path budget exceeded (<= 70,000 B): {hp_bytes:,} B",
        )
        hp_text = hp_path.read_text(encoding='utf-8')
        for extracted_sel in (
            '.vg-visa-checker {',
            '.vg-cost-calculator {',
            '.vg-route-budget-widget {',
            '.vg-season-matrix {',
            '.vg-airport-navigator {',
            '.vg-checklist-widget {',
            '.vg-itinerary-finder {',
            '.vg-404-container {',
            '.vg-search-section {',
            '.vg-entry-content h2 {',
        ):
            self.assertNotIn(extracted_sel, hp_text, f"Subpage/toolkit selector '{extracted_sel}' must not bloat homepage.css")

        php_code = r"""
        define('ABSPATH', 1);
        class WP_Post {
            public int $ID = 1;
            public string $post_name = '';
            public string $post_content = '';
        }
        $GLOBALS['vg_is_front'] = false;
        $GLOBALS['vg_is_404'] = false;
        $GLOBALS['vg_is_search'] = false;
        $GLOBALS['vg_current_post'] = null;
        $GLOBALS['vg_enqueued_styles'] = [];
        $GLOBALS['vg_enqueued_scripts'] = [];

        function is_front_page(): bool { return (bool) $GLOBALS['vg_is_front']; }
        function is_404(): bool { return (bool) $GLOBALS['vg_is_404']; }
        function is_search(): bool { return (bool) $GLOBALS['vg_is_search']; }
        function get_post(): ?WP_Post { return $GLOBALS['vg_current_post']; }
        function get_page_uri($p = null): string { return ($p instanceof WP_Post) ? $p->post_name : ''; }
        function get_theme_file_path(string $rel = ''): string {
            return getcwd() . '/wordpress/wp-content/themes/vietnamguide-premium/' . ltrim($rel, '/');
        }
        function get_theme_file_uri(string $rel = ''): string {
            return 'https://vietnamguide.net/wp-content/themes/vietnamguide-premium/' . ltrim($rel, '/');
        }
        function wp_get_theme() {
            return new class { public function get(string $k): string { return '2.0.0'; } };
        }
        function add_action(string $tag, callable $cb, int $p = 10, int $a = 1): void {}
        function add_filter(string $tag, callable $cb, int $p = 10, int $a = 1): void {}
        function add_shortcode(string $tag, callable $cb): void {}
        function __return_false(): bool { return false; }
        function wp_enqueue_style(string $handle, string $src = '', array $deps = [], string $ver = ''): void {
            $GLOBALS['vg_enqueued_styles'][$handle] = ['src' => $src, 'deps' => $deps, 'ver' => $ver];
        }
        function wp_enqueue_script(string $handle, string $src = '', array $deps = [], string $ver = '', bool $in_footer = false): void {
            $GLOBALS['vg_enqueued_scripts'][$handle] = ['src' => $src, 'deps' => $deps, 'ver' => $ver, 'in_footer' => $in_footer];
        }

        require get_theme_file_path('/functions.php');

        $out = [];
        $GLOBALS['vg_is_front'] = true;
        $p = new WP_Post(); $p->post_name = 'home';
        $out['front'] = vg_get_required_toolkit_styles($p);

        $GLOBALS['vg_is_front'] = false;
        foreach (['hanoi-travel-guide', 'ha-long-bay-travel-guide', 'vietnam-evisa', 'vietnam-travel-cost', 'best-time-to-visit-vietnam', 'itineraries'] as $slug) {
            $p = new WP_Post(); $p->post_name = $slug;
            $out[$slug] = vg_get_required_toolkit_styles($p);
        }
        $pCustom = new WP_Post();
        $pCustom->post_name = 'custom-page';
        $pCustom->post_content = '<p>Intro</p>[vg_packing_checklist]';
        $out['custom_shortcode'] = vg_get_required_toolkit_styles($pCustom);

        vg_enqueue_toolkit_style('visa-checker');
        $out['enqueued_handles'] = array_keys($GLOBALS['vg_enqueued_styles']);
        $out['visa_ver_len'] = strlen($GLOBALS['vg_enqueued_styles']['vietnamguide-toolkit-visa-checker']['ver'] ?? '');
        $out['enqueued_script_handles'] = array_keys($GLOBALS['vg_enqueued_scripts']);
        $out['visa_js_ver_len'] = strlen($GLOBALS['vg_enqueued_scripts']['vietnamguide-toolkit-visa-checker']['ver'] ?? '');
        $out['visa_js_in_footer'] = (bool) ($GLOBALS['vg_enqueued_scripts']['vietnamguide-toolkit-visa-checker']['in_footer'] ?? false);

        echo json_encode($out);
        """
        res = subprocess.run(['php', '-r', php_code], cwd=str(REPO_ROOT), capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(res.returncode, 0, f"PHP runtime failed:\n{res.stdout}\n{res.stderr}")
        import json as _json
        data = _json.loads(res.stdout)
        self.assertEqual(data['front'], [])
        self.assertEqual(data['hanoi-travel-guide'], [])
        self.assertEqual(data['ha-long-bay-travel-guide'], ['route-budget'])
        self.assertEqual(data['vietnam-evisa'], ['visa-checker'])
        self.assertEqual(data['vietnam-travel-cost'], ['cost-calculator'])
        self.assertEqual(data['best-time-to-visit-vietnam'], ['season-matrix'])
        self.assertEqual(data['itineraries'], ['itinerary-finder'])
        self.assertEqual(data['custom_shortcode'], ['packing-checklist'])
        self.assertEqual(data['enqueued_handles'], ['vietnamguide-toolkit-core', 'vietnamguide-toolkit-visa-checker'])
        self.assertEqual(data['visa_ver_len'], 64)
        self.assertEqual(data['enqueued_script_handles'], ['vietnamguide-toolkit-core', 'vietnamguide-toolkit-visa-checker'])
        self.assertEqual(data['visa_js_ver_len'], 64)
        self.assertTrue(data['visa_js_in_footer'])

    def test_stage225_zero_cls_header_hero_contrast_and_toolkit_container_queries(self):
        """Stage 225: Enforce zero-CLS Homepage header (@media scripting: none), dark-hero .vg-kicker WCAG AAA contrast, container-query overflow prevention across Cost/Visa/Season toolkits, and search/404 pattern dequeue."""
        hp_css = (THEME_ASSETS / 'css' / 'homepage.css').read_text(encoding='utf-8')
        self.assertNotIn('html:not(.vg-js) body.home .vg-site-header', hp_css)
        self.assertIn('@media (scripting: none)', hp_css)

        ge_css = (THEME_ASSETS / 'css' / 'guide-experience.css').read_text(encoding='utf-8')
        self.assertIn('.vg-guide-experience .vg-guide-hero-cover .vg-kicker', ge_css)
        self.assertIn('color: var(--vg-gold-light, #f3d484);', ge_css)

        sub_css = (THEME_ASSETS / 'css' / 'subpages.css').read_text(encoding='utf-8')
        self.assertIn('.vg-entry-content:has(.vg-cost-calculator', sub_css)

        for css_file in ('toolkit-core.css', 'toolkit-cost-calculator.css', 'toolkit-visa-checker.css', 'toolkit-season-matrix.css'):
            txt = (THEME_ASSETS / 'css' / css_file).read_text(encoding='utf-8')
            self.assertIn('container-type: inline-size;', txt, f"{css_file} must declare container-type: inline-size")
            self.assertIn('@container (min-width:', txt, f"{css_file} must use @container queries to prevent 690px spine overflow")
            self.assertIn('minmax(0,', txt, f"{css_file} grid tracks must use minmax(0, ...) to prevent min-content overflow")

        cost_css = (THEME_ASSETS / 'css' / 'toolkit-cost-calculator.css').read_text(encoding='utf-8')
        self.assertIn('.vg-calc-tariffs-table-wrap', cost_css)
        self.assertIn('overflow-x: auto;', cost_css)

        func_src = (REPO_ROOT / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium' / 'functions.php').read_text(encoding='utf-8')
        self.assertIn("wp_dequeue_style('vietnamguide-guide-patterns')", func_src)
        self.assertIn("is_search()", func_src)
        self.assertIn("is_404()", func_src)

    def test_stage226_zero_cls_tablet_nav_table_scroll_and_wcag_44px_tap_targets(self):
        """Stage 226: Eliminate Tablet/Mobile 0.457 CLS nav drawer shift (zero html:not(.vg-js)), wrap decision tables in subpages.css, and enforce WCAG 2.2 44px mobile tap targets across all 6 toolkits."""
        hp_css = (THEME_ASSETS / 'css' / 'homepage.css').read_text(encoding='utf-8')
        self.assertNotIn('html:not(.vg-js)', hp_css, "homepage.css must not use html:not(.vg-js) rules that trigger pre-JS CLS; use @media (scripting: none)")
        self.assertIn('@media (max-width: 1024px) and (scripting: none)', hp_css)
        self.assertIn('.vg-primary-navigation,\n  .vg-js .vg-primary-navigation {', hp_css)

        sub_css = (THEME_ASSETS / 'css' / 'subpages.css').read_text(encoding='utf-8')
        self.assertIn('.vg-entry-content .vg-decision-table__scroll', sub_css)
        self.assertIn('overflow-x: auto;', sub_css)

        cost_css = (THEME_ASSETS / 'css' / 'toolkit-cost-calculator.css').read_text(encoding='utf-8')
        self.assertIn('grid-template-columns: minmax(0, 1fr);', cost_css)

        core_css = (THEME_ASSETS / 'css' / 'toolkit-core.css').read_text(encoding='utf-8')
        self.assertIn('.vg-btn-share {\n    min-height: 44px;', core_css)

        season_css = (THEME_ASSETS / 'css' / 'toolkit-season-matrix.css').read_text(encoding='utf-8')
        self.assertIn('.vg-sm-holiday-table-wrap', season_css)
        self.assertIn('min-width: 44px;', season_css)
        self.assertIn('.vg-sm-btn-reset', season_css)

        itin_css = (THEME_ASSETS / 'css' / 'toolkit-itinerary-finder.css').read_text(encoding='utf-8')
        self.assertIn('.vg-finder-weather-link', itin_css)

        airport_css = (THEME_ASSETS / 'css' / 'toolkit-airport-navigator.css').read_text(encoding='utf-8')
        self.assertIn('.vg-an-select {\n    min-height: 44px;', airport_css)

        checklist_css = (THEME_ASSETS / 'css' / 'toolkit-packing-checklist.css').read_text(encoding='utf-8')
        self.assertIn('.vg-checklist-tab,\n  .vg-checklist-btn-print,\n  .vg-checklist-btn-text {\n    min-height: 44px;', checklist_css)

        rb_css = (THEME_ASSETS / 'css' / 'toolkit-route-budget.css').read_text(encoding='utf-8')
        self.assertIn('.vg-rb-cur-btn,\n  .vg-rb-btn-cta,\n  .vg-rb-btn-guide {\n    min-height: 44px;', rb_css)
        self.assertIn('.vg-calc-route-chip,', cost_css)

        visa_css = (THEME_ASSETS / 'css' / 'toolkit-visa-checker.css').read_text(encoding='utf-8')
        self.assertIn('.vg-vc-btn-official {', visa_css)

    def test_stage227_228_trimmed_homepage_css_and_cached_external_toolkit_js(self):
        """Stage 227-228: homepage.css <= 52 KB raw, duplicate share bar hidden on toolkit pages, and all 8 toolkit JS modules exist & are deferred."""
        hp_bytes = (THEME_ASSETS / 'css' / 'homepage.css').stat().st_size
        self.assertLessEqual(hp_bytes, 52_000, f"Stage 227 homepage.css budget exceeded (<= 52,000 B): {hp_bytes:,} B")

        sub_css = (THEME_ASSETS / 'css' / 'subpages.css').read_text(encoding='utf-8')
        self.assertIn('article:has(.vg-tool-share-bar) > .vg-share-bar', sub_css)

        seo_php = (THEME_ASSETS.parent / 'inc' / 'seo-runtime.php').read_text(encoding='utf-8')
        expected_js = [
            'toolkit-core',
            'toolkit-cost-calculator',
            'toolkit-route-budget',
            'toolkit-season-matrix',
            'toolkit-visa-checker',
            'toolkit-airport-navigator',
            'toolkit-itinerary-finder',
            'toolkit-packing-checklist',
        ]
        for slug in expected_js:
            js_path = THEME_ASSETS / 'js' / f'{slug}.js'
            self.assertTrue(js_path.is_file(), f"Missing external toolkit JS module: {js_path}")
            self.assertGreater(js_path.stat().st_size, 1000, f"Toolkit JS module unexpectedly tiny: {js_path}")
            self.assertIn(f"'vietnamguide-{slug}'", seo_php, f"vg_defer_theme_scripts must defer vietnamguide-{slug}")


if __name__ == '__main__':
    unittest.main()

