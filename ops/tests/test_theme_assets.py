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
        self.assertIn('color: var(--vg-gold-light, #f2d58a);', ge_css)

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

    def test_stage230_unified_design_system_and_anti_slop_invariants(self):
        """Stage 230: Unified palette tokens, color-scheme, 0 transition:all, 0 WCAG-failing slate hexes, 0 offline emojis, and 0 fake hero telemetry."""
        css_dir = THEME_ASSETS / 'css'
        source_css_files = sorted(p for p in css_dir.glob('*.css') if not p.name.endswith('.min.css'))
        self.assertGreaterEqual(len(source_css_files), 14)

        hp_css = (css_dir / 'homepage.css').read_text(encoding='utf-8')
        self.assertIn('color-scheme: light;', hp_css)
        self.assertNotIn('.vg-hero__telemetry', hp_css)
        self.assertNotIn('.vg-hero__brand', hp_css)
        self.assertNotIn('@keyframes vg-pulse', hp_css)

        wcag_failing_hex_re = re.compile(r'#(?:718096|64748b)\b', re.IGNORECASE)
        transition_all_re = re.compile(r'transition\s*:[^;]*\ball\b', re.IGNORECASE)
        for css_path in source_css_files:
            text = css_path.read_text(encoding='utf-8')
            self.assertIsNone(
                transition_all_re.search(text),
                f"{css_path.name} must not use 'transition: all'; specify explicit properties.",
            )
            self.assertIsNone(
                wcag_failing_hex_re.search(text),
                f"{css_path.name} contains WCAG-failing low-contrast slate hex (#718096 / #64748b).",
            )

        visa_css = (css_dir / 'toolkit-visa-checker.css').read_text(encoding='utf-8')
        self.assertNotIn('box-shadow: 0 0 6px #', visa_css)
        self.assertNotIn('#1d4ed8', visa_css.lower())

        theme_root = THEME_ASSETS.parent
        repo_root = theme_root.parent.parent.parent.parent
        front_page = (theme_root / 'front-page.php').read_text(encoding='utf-8')
        self.assertNotIn('vg-hero__telemetry', front_page)
        self.assertNotIn('vg-hero__brand', front_page)

        functions_php = (theme_root / 'functions.php').read_text(encoding='utf-8')
        self.assertNotIn('GAZETTEER NO. 45', functions_php)
        self.assertNotIn('View Complete Gazetteer', functions_php)
        self.assertIn("vg_home_url('destinations/da-nang-travel-guide')", functions_php)

        # Round 5 layout cascade, specificity, off-palette hex, and anti-slop regressions
        self.assertIn('.search-form label', hp_css)
        s404_css = (css_dir / 'search-404.css').read_text(encoding='utf-8')
        self.assertIn('.vg-section h2.vg-404-card__title', s404_css)
        self.assertIn('.vg-section h2.vg-search-tool-banner__title', s404_css)
        self.assertIn('.vg-section h2.vg-search-empty-block__title', s404_css)
        self.assertIn('.vg-section .vg-search-item h2', s404_css)

        pack_css = (css_dir / 'toolkit-packing-checklist.css').read_text(encoding='utf-8')
        calc_css = (css_dir / 'toolkit-cost-calculator.css').read_text(encoding='utf-8')
        an_css = (css_dir / 'toolkit-airport-navigator.css').read_text(encoding='utf-8')
        sm_css = (css_dir / 'toolkit-season-matrix.css').read_text(encoding='utf-8')
        self.assertIn('text-transform: none', pack_css)
        self.assertIn('text-transform: none', calc_css)
        self.assertIn('var(--vg-gold-light', an_css)
        for off_palette in ('#1a73e8', '#b06000', '#16a34a', '#b91c1c', '#0f766e', '#c6f6d5', '#6b7280'):
            self.assertNotIn(off_palette, (an_css + visa_css + sm_css + calc_css + pack_css).lower())

        map_php = (theme_root / 'inc' / 'guide-interactive-map.php').read_text(encoding='utf-8')
        photo_php = (theme_root / 'inc' / 'guide-photo-dispatch.php').read_text(encoding='utf-8')
        self.assertNotIn('CARTOGRAPHIC INTELLIGENCE //', map_php)
        self.assertNotIn('Technical Optical Telemetry', photo_php)

        preview_html = (repo_root / 'qa' / 'homepage-preview.html').read_text(encoding='utf-8')
        self.assertNotIn('vg-hero__telemetry', preview_html)
        self.assertNotIn('ENGINE 01 //', preview_html)
        self.assertNotIn('25,420', preview_html)
        self.assertNotIn('94.8%', preview_html)

        offline_html = (repo_root / 'wordpress' / 'offline.html').read_text(encoding='utf-8')
        emoji_re = re.compile(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]|&#9888;|&#x1[fF][0-9a-fA-F]{3};|&#x2600;|&#x2708;')
        self.assertIsNone(emoji_re.search(offline_html), "wordpress/offline.html must contain zero emojis or emoji entities.")
        self.assertIsNone(transition_all_re.search(offline_html), "wordpress/offline.html must not use 'transition: all'.")
        self.assertNotIn('Roboto', offline_html)
        self.assertNotIn('onclick=', offline_html)
        self.assertIn('tel:+84941336677', offline_html)

    def test_stage231_css_token_hygiene_editorial_copy_and_lf_parity(self):
        """Stage 231: All 14 CSS files use canonical tokens with zero undefined/legacy vars, zero AI-slop UI copy, LF rollout PHP, and gitignored .min assets."""
        import tempfile
        from ops.compile_route_registry import compile_route_registry

        css_dir = THEME_ASSETS / 'css'
        source_css_files = sorted(p for p in css_dir.glob('*.css') if not p.name.endswith('.min.css'))
        self.assertEqual(len(source_css_files), 14)

        hp_css = (css_dir / 'homepage.css').read_text(encoding='utf-8')
        root_m = re.search(r':root\s*\{([^}]+)\}', hp_css, re.S)
        self.assertIsNotNone(root_m, "homepage.css must declare :root design tokens")
        root_vars = {
            m.group(1): m.group(2).strip()
            for m in re.finditer(r'(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);', root_m.group(1))
        }

        def _resolve(val: str) -> str:
            seen: set[str] = set()
            while val.startswith('var(') and val not in seen:
                seen.add(val)
                m = re.match(r'var\(\s*(--[a-zA-Z0-9_-]+)\s*\)', val)
                if m and m.group(1) in root_vars:
                    val = root_vars[m.group(1)]
                else:
                    break
            return val

        all_decls = set(root_vars.keys())
        for css_path in source_css_files:
            cleaned = re.sub(r'/\*.*?\*/', '', css_path.read_text(encoding='utf-8'), flags=re.S)
            for m in re.finditer(r'(?:^|[{;\n])\s*(--[a-zA-Z0-9_-]+)\s*:\s*([^;{}]+);', cleaned):
                all_decls.add(m.group(1))

        legacy_tokens = {
            '--vg-gold-saffron',
            '--vg-forest',
            '--vg-primary',
            '--vg-navy',
            '--vg-border-hairline',
            '--vg-paper-tactile',
            '--vg-canvas-light',
            '--vg-serif',
            '--vg-sans',
            '--vg-font-sans',
        }

        for css_path in source_css_files:
            raw_bytes = css_path.read_bytes()
            self.assertNotIn(b'\r\n', raw_bytes, f"{css_path.name} must use pure LF line endings")
            txt = raw_bytes.decode('utf-8')
            scan_txt = txt[root_m.end():] if css_path.name == 'homepage.css' else txt
            for m in re.finditer(r'var\(\s*(--[a-zA-Z0-9_-]+)(?:\s*,\s*([^)]+))?\s*\)', scan_txt):
                var_name = m.group(1)
                fallback = m.group(2).strip() if m.group(2) else None
                if not var_name.startswith('--wp--'):
                    self.assertIn(var_name, all_decls, f"Undefined CSS token {var_name} in {css_path.name}")
                self.assertNotIn(var_name, legacy_tokens, f"Legacy alias {var_name} used outside :root in {css_path.name}")
                if var_name in root_vars and fallback and fallback.startswith('#'):
                    self.assertEqual(
                        fallback.lower(),
                        _resolve(root_vars[var_name]).lower(),
                        f"Fallback hex {fallback} for {var_name} in {css_path.name} disagrees with :root",
                    )

        theme_root = THEME_ASSETS.parent
        footer_php = (theme_root / 'footer.php').read_text(encoding='utf-8')
        front_page = (theme_root / 'front-page.php').read_text(encoding='utf-8')
        functions_php = (theme_root / 'functions.php').read_text(encoding='utf-8')
        season_php = (theme_root / 'inc' / 'guide-season-matrix.php').read_text(encoding='utf-8')
        season_js = (THEME_ASSETS / 'js' / 'toolkit-season-matrix.js').read_text(encoding='utf-8')
        map_php = (theme_root / 'inc' / 'guide-interactive-map.php').read_text(encoding='utf-8')
        routing_php = (theme_root / 'inc' / 'guide-routing.php').read_text(encoding='utf-8')
        preview_html = (REPO_ROOT / 'qa' / 'homepage-preview.html').read_text(encoding='utf-8')

        self.assertNotIn('Independent travel intelligence', footer_php)
        self.assertNotIn('Practical Intelligence', front_page)
        self.assertNotIn('Practical Intelligence', preview_html)
        self.assertNotIn('Route Intelligence', functions_php)
        self.assertNotIn('Interactive Travel Intelligence', season_php)
        self.assertNotIn('weather intelligence', season_js)
        self.assertNotIn(' // ', map_php)
        self.assertNotIn('QUARTERLY DISPATCH //', routing_php)
        self.assertNotIn('EDITORIAL DESK //', routing_php)

        # Rollout PHP must be pure LF and compile_route_registry(--check) must reject CRLF drift
        rollout_php = theme_root / 'inc' / 'guide-rollout.php'
        self.assertNotIn(b'\r\n', rollout_php.read_bytes(), "inc/guide-rollout.php must use pure LF line endings")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            ops_copy = tmp / 'route_registry.json'
            theme_copy = tmp / 'guide-route-registry.json'
            php_copy = tmp / 'guide-rollout.php'
            ops_copy.write_bytes((REPO_ROOT / 'ops' / 'route_registry.json').read_bytes())
            theme_copy.write_bytes((theme_root / 'inc' / 'guide-route-registry.json').read_bytes())
            php_copy.write_bytes(rollout_php.read_bytes().replace(b'\n', b'\r\n'))
            self.assertFalse(
                compile_route_registry(ops_copy, theme_copy, php_copy, check_only=True),
                "compile_route_registry --check must fail closed on CRLF line endings",
            )
            self.assertTrue(compile_route_registry(ops_copy, theme_copy, php_copy, check_only=False))
            self.assertNotIn(b'\r\n', php_copy.read_bytes())
            self.assertTrue(compile_route_registry(ops_copy, theme_copy, php_copy, check_only=True))

        gitignore = (REPO_ROOT / '.gitignore').read_text(encoding='utf-8')
        self.assertIn('wordpress/wp-content/themes/vietnamguide-premium/assets/**/*.min.css', gitignore)
        self.assertIn('wordpress/wp-content/themes/vietnamguide-premium/assets/**/*.min.js', gitignore)

    def test_stage232_palette_rgba_offline_aio_and_ops_registry_crlf_parity(self):
        """Stage 232: Zero off-palette legacy rgba tints, LF guide-aio.php, clean offline/search/AIO copy, canonical map SVG hex/font, and fail-closed ops JSON CRLF check."""
        import tempfile
        from ops.compile_route_registry import compile_route_registry

        css_dir = THEME_ASSETS / 'css'
        legacy_rgba_re = re.compile(
            r'rgba\(\s*(?:30,\s*107,\s*82|201,\s*148,\s*70|197,\s*160,\s*89|15,\s*23,\s*42|26,\s*32,\s*44)\b'
        )
        for css_path in sorted(p for p in css_dir.glob('*.css') if not p.name.endswith('.min.css')):
            txt = css_path.read_text(encoding='utf-8')
            self.assertIsNone(
                legacy_rgba_re.search(txt),
                f"{css_path.name} still contains legacy/off-palette rgba() tint",
            )

        theme_root = THEME_ASSETS.parent
        offline_html = (REPO_ROOT / 'wordpress' / 'offline.html').read_text(encoding='utf-8')
        self.assertNotIn('--vg-serif', offline_html)
        self.assertIn('--vg-display', offline_html)
        self.assertNotIn('travel intelligence', offline_html.lower())

        aio_path = theme_root / 'inc' / 'guide-aio.php'
        aio_bytes = aio_path.read_bytes()
        self.assertNotIn(b'\r\n', aio_bytes, "inc/guide-aio.php must use pure LF line endings")
        aio_txt = aio_bytes.decode('utf-8')
        self.assertNotIn('Travel Intelligence', aio_txt)
        self.assertNotIn('travel intelligence', aio_txt)
        self.assertNotIn('Decision Engines', aio_txt)
        self.assertNotIn('Payment Ecosystem', aio_txt)

        search_php = (theme_root / 'search.php').read_text(encoding='utf-8')
        self.assertNotIn('Interactive Budget Engine', search_php)
        self.assertNotIn('Interactive Seasonal Engine', search_php)
        self.assertNotIn('Interactive Preparation Engine', search_php)

        airport_php = (theme_root / 'inc' / 'guide-airport-navigator.php').read_text(encoding='utf-8')
        season_php = (theme_root / 'inc' / 'guide-season-matrix.php').read_text(encoding='utf-8')
        self.assertNotIn('Exit Door Protocol', airport_php)
        self.assertNotIn('Suspension Protocol', season_php)

        map_php = (theme_root / 'inc' / 'guide-interactive-map.php').read_text(encoding='utf-8')
        interactive_js = (THEME_ASSETS / 'js' / 'guide-interactive.js').read_text(encoding='utf-8')
        self.assertNotIn('#C99446', map_php)
        self.assertNotIn('#C99446', interactive_js)
        self.assertNotIn('#B98739', map_php)
        self.assertNotIn('#B98739', interactive_js)
        self.assertNotIn('Fraunces', map_php)
        self.assertIn('#9E7028', map_php)
        self.assertIn('#9E7028', interactive_js)

        # compile_route_registry --check must also fail closed when ops/route_registry.json has CRLF
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            ops_copy = tmp / 'route_registry.json'
            theme_copy = tmp / 'guide-route-registry.json'
            php_copy = tmp / 'guide-rollout.php'
            canonical_ops = (REPO_ROOT / 'ops' / 'route_registry.json').read_bytes()
            ops_copy.write_bytes(canonical_ops.replace(b'\n', b'\r\n'))
            theme_copy.write_bytes((theme_root / 'inc' / 'guide-route-registry.json').read_bytes())
            php_copy.write_bytes((theme_root / 'inc' / 'guide-rollout.php').read_bytes())
            self.assertFalse(
                compile_route_registry(ops_copy, theme_copy, php_copy, check_only=True),
                "compile_route_registry --check must reject CRLF in ops/route_registry.json",
            )

    def test_stage233_canonical_palette_zero_legacy_navy_zero_inline_onclick_and_a11y(self):
        """Stage 233: Zero legacy #0F2537 / rgba(15,37,55), zero doubled pseudo-classes, zero inline onclick handlers, canonical H2 hierarchy on front-page, and accessible dock nav."""
        css_dir = THEME_ASSETS / 'css'
        theme_root = THEME_ASSETS.parent
        legacy_navy_re = re.compile(r'#0[fF]2537\b|rgba\(\s*15\s*,\s*37\s*,\s*55\b')
        doubled_pseudo_re = re.compile(r'(:(?:hover|active|focus))\1\b')

        for css_path in sorted(p for p in css_dir.glob('*.css') if not p.name.endswith('.min.css')):
            raw_bytes = css_path.read_bytes()
            self.assertNotIn(b'\r\n', raw_bytes, f"{css_path.name} must use pure LF line endings")
            txt = raw_bytes.decode('utf-8')
            self.assertIsNone(
                legacy_navy_re.search(txt),
                f"{css_path.name} still contains legacy #0F2537 or rgba(15,37,55)",
            )
            self.assertIsNone(
                doubled_pseudo_re.search(txt),
                f"{css_path.name} contains doubled pseudo-class typo",
            )

        map_php = (theme_root / 'inc' / 'guide-interactive-map.php').read_text(encoding='utf-8')
        interactive_js = (THEME_ASSETS / 'js' / 'guide-interactive.js').read_text(encoding='utf-8')
        self.assertIsNone(legacy_navy_re.search(map_php), "guide-interactive-map.php still contains legacy #0F2537")
        self.assertIsNone(legacy_navy_re.search(interactive_js), "guide-interactive.js still contains legacy #0F2537")

        for php_path in sorted((theme_root / 'inc').rglob('*.php')):
            txt = php_path.read_text(encoding='utf-8')
            self.assertIsNone(
                re.search(r'\bonclick\s*=', txt, re.I),
                f"{php_path.relative_to(theme_root)} contains inline onclick= handler",
            )

        guide_page_php = (theme_root / 'template-parts' / 'guide-page.php').read_text(encoding='utf-8')
        self.assertRegex(guide_page_php, r'<nav\s+class="vg-dock-tools-grid"\s+aria-label=')

        homepage_css = (css_dir / 'homepage.css').read_text(encoding='utf-8')
        self.assertNotRegex(
            homepage_css,
            r'\.vg-hero__search-button:hover,\s*\.vg-hero__search-button:focus-visible\s*\{\s*background:\s*var\(--vg-jade\)',
            ".vg-hero__search-button:hover must visually change background from resting var(--vg-jade)",
        )

        # Stage 234: WCAG 2.2 AA hover contrast on share buttons (no #25d366 1.86:1 / #0088cc 3.83:1),
        # zero off-palette #7D2A1A, zero #000000 lightbox bg, and >= 24px mobile tap targets on wordmark/breadcrumbs/dispatch links
        toolkit_core_css = (css_dir / 'toolkit-core.css').read_text(encoding='utf-8')
        self.assertNotIn('#25d366', toolkit_core_css.lower())
        self.assertNotIn('#0088cc', toolkit_core_css.lower())
        an_css = (css_dir / 'toolkit-airport-navigator.css').read_text(encoding='utf-8')
        self.assertNotIn('#7d2a1a', an_css.lower())
        gi_css = (css_dir / 'guide-interactive.css').read_text(encoding='utf-8')
        self.assertNotIn('background: #000000;', gi_css)
        self.assertIn('min-height: 44px;', homepage_css)
        ge_css = (css_dir / 'guide-experience.css').read_text(encoding='utf-8')
        self.assertRegex(ge_css, r'\.vg-breadcrumb-item a\s*\{[^}]*min-height:\s*28px;')
        self.assertRegex(gi_css, r'\.vg-dispatch-link\s*\{[^}]*min-height:\s*44px;')

    def test_stage235_wcag22_targets_overlay_clearance_and_minimalist_polish(self):
        """Stage 235: WCAG 2.2 SC 2.5.8 target sizes, desktop/mobile dock & back-to-top clearance above cookie banner, verdict double-heading suppression, front-page H2 hierarchy, and anti-AI-slop 404 copy."""
        css_dir = THEME_ASSETS / 'css'
        js_dir = THEME_ASSETS / 'js'
        theme_root = THEME_ASSETS.parent

        homepage_css = (css_dir / 'homepage.css').read_text(encoding='utf-8')
        ge_css = (css_dir / 'guide-experience.css').read_text(encoding='utf-8')
        subpages_css = (css_dir / 'subpages.css').read_text(encoding='utf-8')
        rb_css = (css_dir / 'toolkit-route-budget.css').read_text(encoding='utf-8')
        calc_css = (css_dir / 'toolkit-cost-calculator.css').read_text(encoding='utf-8')
        vc_css = (css_dir / 'toolkit-visa-checker.css').read_text(encoding='utf-8')
        core_css = (css_dir / 'toolkit-core.css').read_text(encoding='utf-8')

        self.assertRegex(homepage_css, r'\.vg-footer-links a\s*\{[^}]*min-height:\s*32px;')
        self.assertRegex(ge_css, r'\.vg-guide-trust__item--policy a\s*\{[^}]*min-height:\s*28px;')
        self.assertIn('.vg-concierge-verdict:has(h3)::before', ge_css)
        self.assertIn('.vg-guide-hero:not(.wp-block-cover):not(.vg-guide-hero-cover):not(:has(.wp-block-cover)):not(:has(.vg-guide-hero-cover)) h1', ge_css)
        self.assertNotIn('.vg-guide-trust > div:active', ge_css)
        self.assertRegex(subpages_css, r'\.vg-copy-link,\s*\.vg-print-guide\s*\{[^}]*min-height:\s*44px;')
        self.assertRegex(rb_css, r'\.vg-rb-btn-guide\s*\{[^}]*min-height:\s*28px;')
        self.assertRegex(calc_css, r'\.vg-calc-slider\s*\{[^}]*height:\s*44px;')
        self.assertRegex(vc_css, r'\.vg-vc-slider\s*\{[^}]*height:\s*44px;')
        self.assertNotIn('border-radius: 20px;', core_css)

        php_404 = (theme_root / '404.php').read_text(encoding='utf-8')
        self.assertNotIn('Route Uncharted', php_404)
        self.assertNotIn('Browse All Destinations', php_404)

        footer_php = (theme_root / 'footer.php').read_text(encoding='utf-8')
        self.assertIn('vg:banner-closed', footer_php)

        ge_js = (js_dir / 'guide-experience.js').read_text(encoding='utf-8')
        self.assertIn('syncDockClearance', ge_js)
        self.assertIn('vg:banner-closed', ge_js)
        self.assertIn("behavior: reducedMotion ? 'auto' : 'smooth'", ge_js)

        self.assertIn('body:has(.vg-cookie-banner:not([hidden]):not([data-vg-closing])) .vg-back-to-top', homepage_css)

    def test_stage236_review_a11y_print_focus_slider_aria_and_icon_unification(self):
        """Stage 236: Zero raw hexes outside print/tokens, zero stray section-symbol icons, zero inline onclick across all PHP templates, Season Matrix 24px checkboxes & 36px reset button, slider aria-valuenow sync, dock close focus return, multi-banner dock clearance, dynamic cookie offset, non-cover .vg-guide-lede, and clean print styles."""
        css_dir = THEME_ASSETS / 'css'
        js_dir = THEME_ASSETS / 'js'
        theme_root = THEME_ASSETS.parent

        # 1. Zero raw hexes outside @media print & var() fallbacks across all source CSS
        for css_path in sorted(p for p in css_dir.glob('*.css') if not p.name.endswith('.min.css')):
            no_print = re.split(r'@media\s+print', css_path.read_text(encoding='utf-8'))[0]
            for line_no, line in enumerate(no_print.splitlines(), 1):
                s = line.strip()
                if s.startswith('--') or s.startswith('/*') or s.startswith('*'):
                    continue
                cleaned = re.sub(r'var\([^)]+\)', '', s)
                self.assertIsNone(
                    re.search(r'#[0-9a-fA-F]{3,8}\b', cleaned),
                    f"{css_path.name}:{line_no} contains raw hex outside token/var(): {s}",
                )

        # 2. Zero stray section-symbol placeholder glyphs across ALL theme PHP files
        for php_path in sorted(theme_root.rglob('*.php')):
            txt = php_path.read_text(encoding='utf-8')
            self.assertNotIn('§', txt, f"{php_path.relative_to(theme_root)} contains stray '§' glyph")
            self.assertNotIn('&sect;', txt, f"{php_path.relative_to(theme_root)} contains stray '&sect;' glyph")

        # 3. WCAG 2.2 SC 2.5.8 target sizes on Season Matrix & Packing Checklist
        sm_css = (css_dir / 'toolkit-season-matrix.css').read_text(encoding='utf-8')
        self.assertRegex(sm_css, r'\.vg-sm-checkbox\s*\{[^}]*width:\s*24px;\s*height:\s*24px;')
        self.assertRegex(sm_css, r'\.vg-sm-btn-reset\s*\{[^}]*min-height:\s*36px;')
        pc_css = (css_dir / 'toolkit-packing-checklist.css').read_text(encoding='utf-8')
        self.assertRegex(pc_css, r'\.vg-checklist-btn-text\s*\{[^}]*min-height:\s*36px;')

        # 4. Slider aria-valuenow sync & unified 24px thumbs
        calc_js = (js_dir / 'toolkit-cost-calculator.js').read_text(encoding='utf-8')
        vc_js = (js_dir / 'toolkit-visa-checker.js').read_text(encoding='utf-8')
        self.assertIn("setAttribute('aria-valuenow', String(state.days))", calc_js)
        self.assertIn("setAttribute('aria-valuenow', String(currentDuration))", vc_js)

        # 5. Dynamic cookie offset, multi-banner dock clearance, focus restoration, .vg-guide-lede & print collapse
        footer_php = (theme_root / 'footer.php').read_text(encoding='utf-8')
        self.assertIn('--vg-cookie-offset', footer_php)
        self.assertIn('vg:banner-shown', footer_php)
        self.assertIn('[data-vg-print]', footer_php)

        homepage_css = (css_dir / 'homepage.css').read_text(encoding='utf-8')
        self.assertIn('var(--vg-cookie-offset, 184px)', homepage_css)

        ge_js = (js_dir / 'guide-experience.js').read_text(encoding='utf-8')
        self.assertIn("querySelectorAll('.vg-cookie-banner, .vg-pwa-banner')", ge_js)
        self.assertIn('vg:banner-shown', ge_js)

        ge_css = (css_dir / 'guide-experience.css').read_text(encoding='utf-8')
        self.assertIn('.vg-guide-lede', ge_css)
        self.assertIn('.vg-guide-experience::before', ge_css.split('@media print')[1])
        self.assertIn('min-height: 0 !important;', ge_css.split('@media print')[1])

    def test_design_v2_minimalist_plain_english_searchform_and_no_scroll_hide_traps(self):
        """Design v2.0: Dedicated HTML5 searchform.php, html5 search-form theme support, zero opacity:0 scroll-hide traps on [data-vg-reveal], and zero AI-slop / concierge jargon across theme templates, CSS, and JS."""
        theme_root = THEME_ASSETS.parent
        searchform_php = theme_root / 'searchform.php'
        self.assertTrue(searchform_php.is_file(), "Dedicated HTML5 searchform.php must exist")
        searchform_txt = searchform_php.read_text(encoding='utf-8')
        self.assertIn('class="search-form"', searchform_txt)
        self.assertIn('class="search-field"', searchform_txt)
        self.assertIn('class="search-submit"', searchform_txt)

        functions_txt = (theme_root / 'functions.php').read_text(encoding='utf-8')
        self.assertIn("add_theme_support('html5'", functions_txt)

        hp_css = (THEME_ASSETS / 'css' / 'homepage.css').read_text(encoding='utf-8')
        self.assertNotRegex(
            hp_css,
            r'\[data-vg-reveal\]\s*\{[^}]*opacity\s*:\s*0\b',
            "homepage.css must not hide [data-vg-reveal] sections with opacity: 0",
        )

        ge_css = (THEME_ASSETS / 'css' / 'guide-experience.css').read_text(encoding='utf-8')
        self.assertNotIn('Concierge Verdict', ge_css)
        self.assertIn('content: "Key takeaway";', ge_css)
        self.assertIn('content: "Practical tip";', ge_css)
        self.assertIn('.vg-guide-article .vg-related-route-list li > :not(.vg-related-route-step)', ge_css)

        rb_css = (THEME_ASSETS / 'css' / 'toolkit-route-budget.css').read_text(encoding='utf-8')
        self.assertIn('.vg-guide-article .vg-rb-btn-cta', rb_css)
        gi_css = (THEME_ASSETS / 'css' / 'guide-interactive.css').read_text(encoding='utf-8')
        self.assertIn('.vg-entry-content .vg-dossier-btn', gi_css)

        banned_ui_jargon = [
            'Flashpacker',
            'high-leverage friction',
            'state persistence',
            'Practical Concierge',
            'Journey Archetype',
            'Strategic Route Verdict',
            'Camera & Elevation Details (EXIF)',
        ]
        scan_files = list(theme_root.rglob('*.php')) + list((THEME_ASSETS / 'js').glob('*.js')) + list((THEME_ASSETS / 'css').glob('*.css'))
        for path in sorted(scan_files):
            if path.name.endswith('.min.js') or path.name.endswith('.min.css'):
                continue
            txt = path.read_text(encoding='utf-8')
            for phrase in banned_ui_jargon:
                self.assertNotIn(
                    phrase,
                    txt,
                    f"{path.relative_to(theme_root)} still contains banned UI jargon '{phrase}'",
                )

    def test_design_v21_round2_wcag22_forms_zero_emojis_and_antislop(self):
        """Design v2.1 Round 2: WCAG 2.2 focus-not-obscured scroll padding, dark focus rings, styled live forms & callouts, zero flag emojis, no content-visibility paint traps in toolkits, and clean PHP renderers."""
        theme_root = THEME_ASSETS.parent
        css_dir = THEME_ASSETS / 'css'
        js_dir = THEME_ASSETS / 'js'
        inc_dir = theme_root / 'inc'

        hp_css = (css_dir / 'homepage.css').read_text(encoding='utf-8')
        self.assertIn('scroll-padding-top: calc(var(--vg-header-height) + 20px);', hp_css)
        self.assertIn('scroll-padding-bottom: 84px;', hp_css)
        self.assertIn('touch-action: manipulation;', hp_css)

        subpages_css = (css_dir / 'subpages.css').read_text(encoding='utf-8')
        self.assertIn('.vg-entry-content:has(.vg-interactive-map-desk)', subpages_css)
        self.assertIn('.vg-entry-content:has(.vg-photo-dispatch)', subpages_css)
        self.assertIn('.vg-conversion-desk', subpages_css)
        self.assertIn('.vg-callout', subpages_css)
        self.assertIn('font-variant-numeric: tabular-nums;', subpages_css)

        calc_css = (css_dir / 'toolkit-cost-calculator.css').read_text(encoding='utf-8')
        self.assertIn('.vg-calc-style-card:focus-within', calc_css)

        for tk_css in sorted(css_dir.glob('toolkit-*.css')):
            if tk_css.name.endswith('.min.css'):
                continue
            self.assertNotIn(
                'content-visibility: auto',
                tk_css.read_text(encoding='utf-8'),
                f"{tk_css.name} must not use content-visibility: auto (causes blank viewport gaps)",
            )

        gi_js = (js_dir / 'guide-interactive.js').read_text(encoding='utf-8')
        self.assertIn("getElementById('regions')", gi_js)

        visa_php = (inc_dir / 'guide-visa-checker.php').read_text(encoding='utf-8')
        self.assertIsNone(
            re.search(r'[\U0001F1E6-\U0001F1FF]', visa_php),
            "guide-visa-checker.php must not contain flag emojis",
        )

        for php_file in sorted(inc_dir.glob('*.php')):
            txt = php_file.read_text(encoding='utf-8')
            self.assertIsNone(
                re.search(r"esc_html_e\([^)]*&rarr;", txt),
                f"{php_file.name} double-escapes &rarr; inside esc_html_e()",
            )

        content_php = (inc_dir / 'guide-content.php').read_text(encoding='utf-8')
        self.assertIn('function vg_normalize_legacy_editorial_copy', content_php)

        runtime_php = (inc_dir / 'seo-runtime.php').read_text(encoding='utf-8')
        self.assertNotIn('Decision Dimension', runtime_php)
        self.assertNotIn('Authoritative Guidance', runtime_php)

        routing_php = (inc_dir / 'guide-routing.php').read_text(encoding='utf-8')
        self.assertNotIn('QUARTERLY DISPATCH', routing_php)
        self.assertNotIn('Subscribe to VietnamGuide Field Notes', routing_php)
        self.assertNotIn('Submit to Editorial Desk', routing_php)

    def test_design_v22_round3_table_wrap_verdict_dedup_2col_canvas_and_utility_purity(self):
        """Design v2.2 Round 3: Prevent mid-word table column collapse, kill double Key takeaway headers, promote adaptive 2-column desktop canvas, compact 2-column related guides, floating warm cookie card, FAQ before Nearby stops, and clean utility/legal pages."""
        theme_root = THEME_ASSETS.parent
        css_dir = THEME_ASSETS / 'css'
        inc_dir = theme_root / 'inc'

        subpages_css = (css_dir / 'subpages.css').read_text(encoding='utf-8')
        self.assertNotIn('overflow-wrap: anywhere;', subpages_css)
        self.assertIn('overflow-wrap: normal;', subpages_css)
        self.assertIn('min-width: 124px;', subpages_css)

        ge_css = (css_dir / 'guide-experience.css').read_text(encoding='utf-8')
        self.assertNotIn('overflow-wrap: anywhere;', ge_css)
        self.assertIn('.vg-concierge-verdict:has(.vg-kicker)::before', ge_css)
        self.assertIn('grid-template-columns: minmax(180px, 216px) minmax(0, 860px);', ge_css)
        self.assertIn('grid-template-columns: repeat(2, minmax(0, 1fr));', ge_css)

        hp_css = (css_dir / 'homepage.css').read_text(encoding='utf-8')
        self.assertIn('width: min(calc(100% - 40px), 440px);', hp_css)
        self.assertIn('box-shadow: var(--vg-shadow-md);', hp_css)

        gi_css = (css_dir / 'guide-interactive.css').read_text(encoding='utf-8')
        self.assertIn('scroll-snap-type: x proximity;', gi_css)

        core_css = (css_dir / 'toolkit-core.css').read_text(encoding='utf-8')
        self.assertRegex(
            core_css,
            r'\.vg-ref-summary,\s*\.vg-checklist-specs-summary,\s*details\[class\$="-ledger"\]\s*>\s*summary,\s*details\[class\$="-specs"\]\s*>\s*summary\s*\{[^}]*min-height:\s*44px;',
        )

        clusters_php = (inc_dir / 'seo-clusters.php').read_text(encoding='utf-8')
        self.assertIn("'newsletter'", clusters_php)
        self.assertIn('}, 35);', clusters_php)

        guide_page_php = (theme_root / 'template-parts' / 'guide-page.php').read_text(encoding='utf-8')
        self.assertIn("stripos($renderedBodyHtml, '<section class=\"vg-contextual-journey\"')", guide_page_php)

        content_page_php = (theme_root / 'template-parts' / 'content-page.php').read_text(encoding='utf-8')
        self.assertIn('$utilitySlugs', content_page_php)

        content_php = (inc_dir / 'guide-content.php').read_text(encoding='utf-8')
        self.assertIn('<p class="vg-kicker">Guide review</p>', content_php)
        self.assertIn('<p class="vg-kicker">Sources checked</p>', content_php)

        map_php = (inc_dir / 'guide-interactive-map.php').read_text(encoding='utf-8')
        self.assertNotIn('Explore Da Nang & Hoi An Decisions', map_php)

    def test_design_v23_round4_12px_floor_single_toolkit_hubs_cost_photo_grid_and_clean_search(self):
        """Design v2.3 Round 4: Strict >=12px screen typography floor across all 14 CSS files, 2-col photo grids & AAA hero scrim on subpages (/plan/vietnam-travel-cost/), single primary toolkit on /destinations/ & /itineraries/, sanitized .vg-update-log, progressive-disclosure .vg-related-more, crisp short photo tabs, opaque floating dock, travel-focused site search, and zero remaining UI jargon."""
        theme_root = THEME_ASSETS.parent
        css_dir = THEME_ASSETS / 'css'
        inc_dir = theme_root / 'inc'

        # 1. Strict >= 12px floor across all 14 source CSS files (outside @media print)
        for css_path in sorted(p for p in css_dir.glob('*.css') if not p.name.endswith('.min.css')):
            screen_css = re.split(r'@media\s+print\b', css_path.read_text(encoding='utf-8'), maxsplit=1)[0]
            for m in re.finditer(r'font-size:\s*([0-9.]+)(px|rem)', screen_css):
                val = float(m.group(1))
                px = val * 16.0 if m.group(2) == 'rem' else val
                self.assertGreaterEqual(
                    px,
                    11.9,
                    f"{css_path.name} contains sub-12px screen typography: {m.group(0)}",
                )

        # 2. Subpage photo grids & hero scrim (fixes /plan/vietnam-travel-cost/ single-column photo bloat)
        subpages_css = (css_dir / 'subpages.css').read_text(encoding='utf-8')
        self.assertIn('.vg-entry-content .vg-guide-photo-grid', subpages_css)
        self.assertIn('.vg-entry-content .vg-guide-hero-cover .wp-block-cover__background', subpages_css)

        # 3. Guide experience: opaque dock, update-log row alignment, and 44px related-more expander
        ge_css = (css_dir / 'guide-experience.css').read_text(encoding='utf-8')
        self.assertIn('.vg-guide-article .vg-related-more__summary', ge_css)
        self.assertIn('.vg-guide-article .vg-update-log-row > :not(:first-child)', ge_css)
        self.assertRegex(ge_css, r'\.vg-guide-experience \.vg-dock-inner\s*\{[^}]*background:\s*var\(--vg-white\);')

        # 4. Single primary interactive tool on /destinations/ and /itineraries/ + compact short_label tabs
        photo_php = (inc_dir / 'guide-photo-dispatch.php').read_text(encoding='utf-8')
        self.assertNotIn("'destinations'                  => 'all'", photo_php)
        self.assertIn("'short_label' => 'Ha Long Bay'", photo_php)

        map_php = (inc_dir / 'guide-interactive-map.php').read_text(encoding='utf-8')
        self.assertNotIn("'itineraries',", map_php)
        self.assertNotIn("is_page('itineraries')", map_php)
        self.assertNotIn('Metro / Expressway Corridor', map_php)

        # 5. Update log draft-note sanitizer, VietnamGuide Verdict normalization, and related-more expander
        content_php = (inc_dir / 'guide-content.php').read_text(encoding='utf-8')
        self.assertIn('The post remains draft for WordPress Admin review', content_php)
        self.assertIn('vg-related-more__summary', content_php)
        self.assertIn('vietnamguide verdict', content_php)

        # 6. Travel-focused search excluding legal/utility pages unless queried
        routing_php = (inc_dir / 'guide-routing.php').read_text(encoding='utf-8')
        self.assertIn("'terms-of-service'", routing_php)
        self.assertIn("post__not_in", routing_php)

        # 7. Plain-English UI copy hygiene
        clusters_php = (inc_dir / 'seo-clusters.php').read_text(encoding='utf-8')
        self.assertNotIn('Central Heritage Corridor', clusters_php)
        an_php = (inc_dir / 'guide-airport-navigator.php').read_text(encoding='utf-8')
        self.assertNotIn('Metered / Dispatch', an_php)
        sm_php = (inc_dir / 'guide-season-matrix.php').read_text(encoding='utf-8')
        self.assertNotIn('Tailored for your selected month', sm_php)
        if_php = (inc_dir / 'guide-itinerary-finder.php').read_text(encoding='utf-8')
        self.assertNotIn('The comprehensive 3-week expedition', if_php)

    def test_design_v24_round5_320px_map_pins_factsheet_print_tablet_and_home_dedup(self):
        """Design v2.4 Round 5: >=24px SVG map pin hit circles at 320px, compact mobile airport chips/callouts, un-centered factsheet callouts, deduplicated echoing H1 kickers, zero duplicate Homepage Section 2 vs Section 8 links, 768px tablet 3-col grids, and clean external-only print URLs."""
        theme_root = THEME_ASSETS.parent
        css_dir = THEME_ASSETS / 'css'
        inc_dir = theme_root / 'inc'

        # 1. Interactive SVG map pins must include r="22" transparent hit circles for >=24px WCAG targets at 320px
        map_php = (inc_dir / 'guide-interactive-map.php').read_text(encoding='utf-8')
        self.assertIn('class="vg-map-pin-hit"', map_php)
        self.assertIn('r="22" fill="transparent"', map_php)

        # 2. Airport navigator short chip labels & mobile scroll-snap / stacked callout
        an_php = (inc_dir / 'guide-airport-navigator.php').read_text(encoding='utf-8')
        self.assertIn("'VDH' => 'Phong Nha'", an_php)
        an_css = (css_dir / 'toolkit-airport-navigator.css').read_text(encoding='utf-8')
        self.assertIn('scroll-snap-type: x proximity;', an_css)
        self.assertIn('.vg-an-pickup-callout', an_css.split('@media (max-width: 520px)')[1])

        # 3. Factsheet callout width/margin normalization on subpages & guides
        subpages_css = (css_dir / 'subpages.css').read_text(encoding='utf-8')
        self.assertIn('.vg-entry-content .vg-factsheet-evidence-callout > *', subpages_css)
        ge_css = (css_dir / 'guide-experience.css').read_text(encoding='utf-8')
        self.assertIn('.vg-guide-article .vg-factsheet-evidence-callout > *', ge_css)

        # 4. Echoing kicker dedup & factsheet heading plain-English normalization
        content_php = (inc_dir / 'guide-content.php').read_text(encoding='utf-8')
        self.assertIn('2026 Vietnam Daily Prices at a Glance', content_php)
        self.assertIn('strcasecmp($kickerText, $pageTitle) === 0', content_php)

        # 5. Homepage Practical Guides must not duplicate Planning Tools links (e-visa / best-time / travel-cost)
        home_data = (inc_dir / 'homepage-data.php').read_text(encoding='utf-8')
        essentials_block = home_data.split("'essentials' => [", 1)[1]
        self.assertNotIn("vg_home_url('plan/vietnam-evisa')", essentials_block)
        self.assertNotIn("vg_home_url('plan/best-time-to-visit-vietnam')", essentials_block)
        self.assertNotIn("vg_home_url('plan/vietnam-travel-cost')", essentials_block)
        self.assertIn("vg_home_url('plan/vietnam-airport-arrival-checklist')", essentials_block)
        self.assertIn("vg_home_url('plan/money-cash-cards-atms')", essentials_block)

        # 6. Clean @media print: hides footer & Nearby stops, expands external URLs only
        hp_css = (css_dir / 'homepage.css').read_text(encoding='utf-8')
        print_css = hp_css.split('@media print', 1)[1]
        self.assertIn('.vg-site-footer,', print_css)
        self.assertIn('.vg-contextual-journey,', print_css)
        self.assertIn('a[href^="http"]:not([href*="vietnamguide.net"])::after', print_css)
        self.assertIn('@media (max-width: 720px)', hp_css)
        self.assertIn('@media (max-width: 640px)', hp_css)


if __name__ == '__main__':
    unittest.main()

