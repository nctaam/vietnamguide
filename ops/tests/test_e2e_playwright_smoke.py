# -*- coding: utf-8 -*-
"""
Playwright Headless Chromium E2E Smoke Tests for VietnamGuide (Phase P2).
Verifies real browser DOM, CSS layout, keyboard accessibility, zero console errors,
and interactive state transitions for:
1. [vg_interactive_map] (guide-interactive-map.php + guide-interactive.css + guide-interactive.js)
2. [vg_photo_dispatch] + Lightbox Modal (guide-photo-dispatch.php + guide-interactive.css + guide-interactive.js)
3. Guide Shell Experience (Sticky Reading Spine TOC, Decision Table Scroll Wrapper, Reading Progress)
"""

from pathlib import Path
import subprocess
import unittest

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False

REPO_ROOT = Path(__file__).resolve().parents[2]
THEME_ROOT = REPO_ROOT / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium'
ASSETS_DIR = THEME_ROOT / 'assets'


def _render_php_component(php_snippet: str) -> str:
    bootstrap = r"""
    define('ABSPATH', 1);
    function add_shortcode($tag, $cb) {}
    function add_action($tag, $cb, $p = 10) {}
    function add_filter($tag, $cb, $p = 10, $accepted_args = 1) {}
    function selected($selected, $current = true, $echo = true) { if ($selected === $current) { if ($echo) { echo ' selected="selected"'; } return ' selected="selected"'; } return ''; }
    function sanitize_key($k) { return preg_replace('/[^a-z0-9_-]/', '', strtolower((string)$k)); }
    function shortcode_atts($pairs, $atts, $shortcode = '') {
        $out = [];
        foreach ($pairs as $k => $def) {
            $out[$k] = array_key_exists($k, (array)$atts) ? $atts[$k] : $def;
        }
        return $out;
    }
    function get_template_directory_uri() { return 'https://vietnamguide.net/wp-content/themes/vietnamguide-premium'; }
    function esc_url($u) { return htmlspecialchars((string)$u, ENT_QUOTES, 'UTF-8'); }
    function esc_attr($a) { return htmlspecialchars((string)$a, ENT_QUOTES, 'UTF-8'); }
    function esc_attr_e($a, $d = '') { echo htmlspecialchars((string)$a, ENT_QUOTES, 'UTF-8'); }
    function esc_html($h) { return htmlspecialchars((string)$h, ENT_QUOTES, 'UTF-8'); }
    function esc_html__($h, $d = '') { return htmlspecialchars((string)$h, ENT_QUOTES, 'UTF-8'); }
    function esc_html_e($h, $d = '') { echo htmlspecialchars((string)$h, ENT_QUOTES, 'UTF-8'); }
    function __($h, $d = '') { return (string)$h; }
    function home_url($p = '') { return 'https://vietnamguide.net/' . ltrim((string)$p, '/'); }
    function vg_home_url($p = '') { return 'https://vietnamguide.net/' . ltrim((string)$p, '/'); }
    function esc_attr__($a, $d = '') { return htmlspecialchars((string)$a, ENT_QUOTES, 'UTF-8'); }
    function wp_kses($s, $allowed = []) { return (string)$s; }
    function wp_kses_post($s) { return (string)$s; }
    function wp_strip_all_tags($s) { return strip_tags((string)$s); }
    function wp_json_encode($data, $flags = 0, $depth = 512) { return json_encode($data, $flags, $depth); }
    """
    res = subprocess.run(
        ['php', '-r', bootstrap + "\n" + php_snippet],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding='utf-8',
    )
    if res.returncode != 0:
        raise RuntimeError(f"PHP component render failed:\n{res.stdout}\n{res.stderr}")
    return res.stdout


class TestPlaywrightE2ESmoke(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not HAS_PLAYWRIGHT:
            raise unittest.SkipTest("Playwright Python package is not installed")
        try:
            cls._pw = sync_playwright().start()
            cls._browser = cls._pw.chromium.launch(headless=True)
        except Exception as exc:
            if hasattr(cls, '_pw') and cls._pw:
                cls._pw.stop()
            raise unittest.SkipTest(f"Playwright Chromium browser binary unavailable: {exc}")

        cls.homepage_css = (ASSETS_DIR / 'css' / 'homepage.css').read_text(encoding='utf-8')
        cls.subpages_css = (ASSETS_DIR / 'css' / 'subpages.css').read_text(encoding='utf-8')
        cls.search_404_css = (ASSETS_DIR / 'css' / 'search-404.css').read_text(encoding='utf-8')
        cls.toolkit_core_css = (ASSETS_DIR / 'css' / 'toolkit-core.css').read_text(encoding='utf-8')
        cls.toolkit_css_map = {
            'visa': (ASSETS_DIR / 'css' / 'toolkit-visa-checker.css').read_text(encoding='utf-8'),
            'cost': (ASSETS_DIR / 'css' / 'toolkit-cost-calculator.css').read_text(encoding='utf-8'),
            'route': (ASSETS_DIR / 'css' / 'toolkit-route-budget.css').read_text(encoding='utf-8'),
            'season': (ASSETS_DIR / 'css' / 'toolkit-season-matrix.css').read_text(encoding='utf-8'),
            'airport': (ASSETS_DIR / 'css' / 'toolkit-airport-navigator.css').read_text(encoding='utf-8'),
            'packing': (ASSETS_DIR / 'css' / 'toolkit-packing-checklist.css').read_text(encoding='utf-8'),
            'itinerary': (ASSETS_DIR / 'css' / 'toolkit-itinerary-finder.css').read_text(encoding='utf-8'),
        }
        cls.interactive_css = (ASSETS_DIR / 'css' / 'guide-interactive.css').read_text(encoding='utf-8')
        cls.guide_css = (ASSETS_DIR / 'css' / 'guide-experience.css').read_text(encoding='utf-8')
        cls.interactive_js = (ASSETS_DIR / 'js' / 'guide-interactive.js').read_text(encoding='utf-8')
        cls.guide_js = (ASSETS_DIR / 'js' / 'guide-experience.js').read_text(encoding='utf-8')
        cls.toolkit_core_js = (ASSETS_DIR / 'js' / 'toolkit-core.js').read_text(encoding='utf-8')
        cls.toolkit_js_map = {
            'visa': (ASSETS_DIR / 'js' / 'toolkit-visa-checker.js').read_text(encoding='utf-8'),
            'cost': (ASSETS_DIR / 'js' / 'toolkit-cost-calculator.js').read_text(encoding='utf-8'),
            'route': (ASSETS_DIR / 'js' / 'toolkit-route-budget.js').read_text(encoding='utf-8'),
            'season': (ASSETS_DIR / 'js' / 'toolkit-season-matrix.js').read_text(encoding='utf-8'),
            'airport': (ASSETS_DIR / 'js' / 'toolkit-airport-navigator.js').read_text(encoding='utf-8'),
            'packing': (ASSETS_DIR / 'js' / 'toolkit-packing-checklist.js').read_text(encoding='utf-8'),
            'itinerary': (ASSETS_DIR / 'js' / 'toolkit-itinerary-finder.js').read_text(encoding='utf-8'),
        }

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, '_browser') and cls._browser:
            cls._browser.close()
        if hasattr(cls, '_pw') and cls._pw:
            cls._pw.stop()

    def test_e2e_interactive_map_corridor_switching_and_keyboard_a11y(self):
        """Playwright E2E: [vg_interactive_map] switches corridors via tabs and keyboard with 0 console errors."""
        map_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-interactive-map.php';\n"
            "echo vg_interactive_map_shortcode();\n"
        )
        self.assertNotIn('<script', map_html.lower())
        map_html_clean = map_html

        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {map_html_clean}
            <script>{self.interactive_js}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")

            # Verify default corridor is central-heritage
            self.assertEqual(
                page.locator('#vg-tab-central-heritage').get_attribute('aria-selected'),
                'true',
            )
            self.assertTrue(page.locator('#vg-dossier-central-heritage').is_visible())
            self.assertFalse(page.locator('#vg-dossier-northern-highlands').is_visible())

            # Click northern-highlands tab button
            page.locator('#vg-tab-northern-highlands').click()
            self.assertEqual(
                page.locator('#vg-tab-northern-highlands').get_attribute('aria-selected'),
                'true',
            )
            self.assertEqual(
                page.locator('#vg-tab-central-heritage').get_attribute('aria-selected'),
                'false',
            )
            self.assertTrue(page.locator('#vg-dossier-northern-highlands').is_visible())
            self.assertFalse(page.locator('#vg-dossier-central-heritage').is_visible())
            self.assertEqual(
                page.locator('[data-corridor-pin="northern-highlands"] .vg-map-pin').get_attribute('fill'),
                '#B98739',
            )

            # Keyboard navigation on SVG pin for southern-metropolis
            southern_pin = page.locator('[data-corridor-pin="southern-metropolis"]')
            self.assertEqual(southern_pin.get_attribute('role'), 'button')
            self.assertEqual(southern_pin.get_attribute('tabindex'), '0')
            southern_pin.focus()
            page.keyboard.press('Enter')
            self.assertTrue(page.locator('#vg-dossier-southern-metropolis').is_visible())
            self.assertEqual(
                page.locator('#vg-tab-southern-metropolis').get_attribute('aria-selected'),
                'true',
            )

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_photo_dispatch_tabs_and_lightbox_escape_modal(self):
        """Playwright E2E: [vg_photo_dispatch] switches location tabs and opens/closes Lightbox via Escape key."""
        dispatch_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-photo-dispatch.php';\n"
            "echo vg_render_photo_dispatch(['slug' => 'ha-long-dawn', 'layout' => 'standard']);\n"
            "vg_render_photo_dispatch_lightbox_template();\n"
        )
        self.assertNotIn('<script', dispatch_html.lower())
        dispatch_html_clean = dispatch_html

        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {dispatch_html_clean}
            <script>{self.interactive_js}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")

            # Verify default tab ha-long-dawn is active
            self.assertTrue(page.locator('#vg-dispatch-panel-ha-long-dawn').is_visible())
            self.assertFalse(page.locator('#vg-dispatch-panel-hoi-an-dusk').is_visible())

            # Switch to hoi-an-dusk tab
            page.locator('#vg-dispatch-tab-hoi-an-dusk').click()
            self.assertTrue(page.locator('#vg-dispatch-panel-hoi-an-dusk').is_visible())
            self.assertFalse(page.locator('#vg-dispatch-panel-ha-long-dawn').is_visible())
            self.assertEqual(
                page.locator('#vg-dispatch-tab-hoi-an-dusk').get_attribute('aria-selected'),
                'true',
            )

            # Open Lightbox modal from active Hoi An panel
            page.locator('#vg-dispatch-panel-hoi-an-dusk .vg-dispatch-expand-btn').click()
            modal = page.locator('#vg-dispatch-modal')
            self.assertIn('is-active', modal.get_attribute('class') or '')
            self.assertIsNone(modal.get_attribute('hidden'))
            self.assertIsNotNone(modal.bounding_box())
            body_overflow = page.evaluate("() => document.body.style.overflow")
            self.assertEqual(body_overflow, 'hidden')

            # Press Escape key to close Lightbox modal
            page.keyboard.press('Escape')
            self.assertNotIn('is-active', modal.get_attribute('class') or '')
            self.assertIsNotNone(modal.get_attribute('hidden'))
            body_overflow_after = page.evaluate("() => document.body.style.overflow")
            self.assertEqual(body_overflow_after, '')

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_guide_shell_sticky_toc_and_decision_table_wrapper(self):
        """Playwright E2E: Guide Shell wraps legacy decision tables and initializes Sticky TOC & reading progress."""
        guide_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.guide_css}</style>
        </head>
        <body>
            <div id="vg-reading-progress" class="vg-reading-progress" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"></div>
            <article class="vg-guide-experience" data-vg-guide data-vg-guide-type="destination">
                <div class="vg-guide-shell">
                    <aside class="vg-guide-spine">
                        <nav class="vg-guide-spine__toc" aria-label="Table of contents">
                            <ol class="vg-guide-toc" data-vg-toc>
                                <li><a href="#when-to-go">When to Go</a></li>
                                <li><a href="#transport-costs">Transport &amp; Costs</a></li>
                            </ol>
                        </nav>
                    </aside>
                    <div class="vg-guide-article" style="padding-top: 320px; min-height: 2800px;">
                        <h2 id="when-to-go">When to Go</h2>
                        <p style="min-height: 900px;">October through April delivers dry conditions across Northern Vietnam.</p>
                        <table class="vg-decision-table">
                            <thead><tr><th>Corridor</th><th>Transit</th></tr></thead>
                            <tbody><tr><td>Hanoi to Ninh Binh</td><td>2.0 hours rail</td></tr></tbody>
                        </table>
                        <h2 id="transport-costs">Transport &amp; Costs</h2>
                        <p style="min-height: 1200px;">Expressway limousines depart hourly for 250,000 VND per seat.</p>
                    </div>
                </div>
            </article>
            <script>{self.guide_js}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(guide_doc, wait_until="domcontentloaded")

            # Verify legacy decision table is automatically wrapped in .vg-decision-table__scroll with tabindex="0"
            scroll_wrapper = page.locator('.vg-decision-table__scroll')
            self.assertEqual(scroll_wrapper.count(), 1)
            self.assertEqual(scroll_wrapper.get_attribute('tabindex'), '0')

            # Scroll #when-to-go into the 20%..32% IntersectionObserver band (25% of viewport height)
            page.evaluate(
                "() => {\n"
                "  const el = document.getElementById('when-to-go');\n"
                "  const top = el.getBoundingClientRect().top + window.scrollY;\n"
                "  window.scrollTo(0, Math.max(0, top - window.innerHeight * 0.25));\n"
                "}"
            )

            # Verify IntersectionObserver marks the visible section (#when-to-go) active in Sticky TOC
            first_toc_link = page.locator('[data-vg-toc] a[href="#when-to-go"]')
            page.wait_for_function(
                "() => document.querySelector('[data-vg-toc] a[href=\"#when-to-go\"]').getAttribute('aria-current') === 'location'",
                timeout=3000,
            )
            self.assertEqual(first_toc_link.get_attribute('aria-current'), 'location')
            self.assertIn('is-active', first_toc_link.get_attribute('class') or '')

            # Verify --vg-guide-progress custom property and #vg-reading-progress bar are updated
            progress_val = page.evaluate(
                "() => document.querySelector('[data-vg-guide]').style.getPropertyValue('--vg-guide-progress')"
            )
            self.assertRegex(progress_val, r'^\d+\.\d{2}$')
            bar_width = page.evaluate("() => document.getElementById('vg-reading-progress').style.width")
            self.assertTrue(bar_width.endswith('%'), f"Expected percentage bar width, got {bar_width!r}")

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_visa_checker_interactive_calculations(self):
        """Playwright E2E: [vg_visa_checker] computes exemption vs e-visa fees on nationality & slider change."""
        vc_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-visa-checker.php';\n"
            "echo vg_render_visa_checker_html();\n"
        )
        self.assertNotIn('<script>', vc_html.lower())

        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['visa']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {vc_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['visa']}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")

            # Default nationality is UK (GB) for 14 days -> 45-day exemption eligible ($0 USD)
            verdict_card = page.locator('#vg-vc-verdict-card')
            cost_amount = page.locator('#vg-vc-cost-amount')
            self.assertIn('status-exempt', verdict_card.get_attribute('class') or '')
            self.assertEqual(cost_amount.inner_text().strip(), '$0 USD')

            # Select US via quick chip -> requires 90-day E-Visa ($25 USD)
            page.locator('.vg-vc-chip[data-country="US"]').click()
            self.assertIn('status-evisa', verdict_card.get_attribute('class') or '')
            self.assertEqual(cost_amount.inner_text().strip(), '$25 USD')

            # Select UK again and change stay duration to 60 days (> 45 days exemption cap)
            page.locator('.vg-vc-chip[data-country="GB"]').click()
            slider = page.locator('#vg-vc-duration-slider')
            slider.fill('60')
            slider.dispatch_event('input')
            slider.dispatch_event('change')

            # Should transition to status-warning / E-Visa required because stay exceeds 45 days
            self.assertIn('status-warning', verdict_card.get_attribute('class') or '')
            self.assertEqual(cost_amount.inner_text().strip(), '$25 USD')
            self.assertIn('EXCEEDS 45 DAYS', page.locator('#vg-vc-status-text').inner_text().upper())

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_cost_calculator_interactive_calculations(self):
        """Playwright E2E: [vg_cost_calculator] recalculates budget on duration and travel style change."""
        calc_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-cost-calculator.php';\n"
            "echo vg_render_cost_calculator_html();\n"
        )
        self.assertNotIn('<script', calc_html.lower())
        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['cost']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {calc_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['cost']}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")

            total_el = page.locator('#vg-calc-total-display')
            days_el = page.locator('#vg-calc-days-display')
            self.assertIn('$1,563', total_el.inner_text())
            self.assertIn('10', days_el.inner_text().upper())

            # Change to 7 days preset chip
            page.locator('.vg-calc-preset-chip[data-days="7"]').click()
            self.assertIn('7', days_el.inner_text().upper())
            self.assertNotEqual(total_el.inner_text().strip(), '$1,563')

            # Switch to Backpacker style by clicking the visible card label
            page.locator('.vg-calc-style-card:has(input[value="backpacker"])').click()
            daily_el = page.locator('#vg-calc-daily-display')
            self.assertIn('$48', daily_el.inner_text())

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_season_matrix_interactive_navigation(self):
        """Playwright E2E: [vg_season_matrix] switches months and updates regional climate briefs with 0 errors."""
        sm_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-season-matrix.php';\n"
            "echo vg_render_season_matrix_html();\n"
        )
        self.assertNotIn('<script>', sm_html.lower())
        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['season']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {sm_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['season']}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")

            verdict_title = page.locator('#vg-sm-verdict-title')
            valid_months = (
                'January', 'February', 'March', 'April', 'May', 'June',
                'July', 'August', 'September', 'October', 'November', 'December',
            )
            initial_title = verdict_title.inner_text()
            self.assertTrue(
                any(m in initial_title for m in valid_months),
                f"Expected a valid month name in verdict title, got: {initial_title!r}",
            )

            # Click November pill explicitly, then February pill
            page.locator('.vg-sm-month-pill[data-month="nov"]').click()
            self.assertIn('November', verdict_title.inner_text())

            # Click February pill
            page.locator('.vg-sm-month-pill[data-month="feb"]').click()
            self.assertIn('February', verdict_title.inner_text())

            # Click °F unit toggle
            page.locator('.vg-sm-unit-btn[data-unit="f"]').click()
            north_temp = page.locator('#vg-temp-north')
            self.assertIn('°F', north_temp.inner_text())

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_airport_navigator_interactive_tabs(self):
        """Playwright E2E: [vg_airport_navigator] switches airports (HAN/SGN/DAD) and information tabs."""
        an_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-airport-navigator.php';\n"
            "echo vg_render_airport_navigator_html();\n"
        )
        self.assertNotIn('<script>', an_html.lower())
        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['airport']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {an_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['airport']}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")
            page.wait_for_selector('#vg-an-b-code')

            code_el = page.locator('#vg-an-b-code')
            self.assertEqual(code_el.text_content().strip(), 'HAN')

            # Switch to Tan Son Nhat (SGN)
            page.locator('.vg-an-chip[data-airport="SGN"]').click()
            self.assertEqual(code_el.text_content().strip(), 'SGN')
            name_el = page.locator('#vg-an-b-name')
            self.assertIn('Tan Son Nhat', name_el.text_content())

            # Switch to Scam Shield tab
            page.locator('.vg-an-tab[data-tab="scam-shield"]').click()
            scam_panel = page.locator('#vg-panel-scam-shield')
            self.assertIn('active', scam_panel.get_attribute('class') or '')

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_airport_navigator_zone_bus_fare_switching_desktop_mobile_and_fallback(self):
        """Playwright E2E: [vg_airport_navigator] updates #vg-an-price-bus, #vg-an-usd-bus, #vg-an-freq-bus, Copy Arrival Sheet, and ?zone= URL state dynamically on zone change (desktop, mobile minified JS, fallback, and malformed/partial JSON safety)."""
        an_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-airport-navigator.php';\n"
            "echo vg_render_airport_navigator_html();\n"
        )
        import importlib.util as _importlib_util
        _build_spec = _importlib_util.spec_from_file_location(
            'vg_build_theme_assets',
            str(REPO_ROOT / 'ops' / 'build-theme-assets.py'),
        )
        _build_mod = _importlib_util.module_from_spec(_build_spec)
        _build_spec.loader.exec_module(_build_mod)
        an_min_js = _build_mod.minify_js(self.toolkit_js_map['airport'])
        core_min_js = _build_mod.minify_js(self.toolkit_core_js)

        def _make_doc(html_markup: str, use_min: bool = False) -> str:
            core_js = core_min_js if use_min else self.toolkit_core_js
            an_js = an_min_js if use_min else self.toolkit_js_map['airport']
            return f"""<!doctype html>
            <html lang="en">
            <head>
                <meta charset="utf-8">
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>{self.homepage_css}</style>
                <style>{self.toolkit_core_css}</style>
                <style>{self.toolkit_css_map['airport']}</style>
                <style>{self.interactive_css}</style>
            </head>
            <body>
                {html_markup}
                <script>{core_js}</script>
                <script>{an_js}</script>
            </body>
            </html>"""

        # 1. Desktop (1280x800): verify dynamic z.bus_fare, #vg-an-freq-bus, Copy Arrival Sheet, and URL ?zone= reload across HAN, SGN, PQC, DAD
        desktop = self._browser.new_page(viewport={'width': 1280, 'height': 800})
        console_errors = []
        page_errors = []
        desktop.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        desktop.on("pageerror", lambda err: page_errors.append(str(err)))
        try:
            doc_desktop = _make_doc(an_html, use_min=False)
            desktop.route(
                "https://vietnamguide.test/**",
                lambda route: route.fulfill(status=200, content_type="text/html; charset=utf-8", body=doc_desktop),
            )
            desktop.goto("https://vietnamguide.test/plan/vietnam-airport-arrival-checklist/", wait_until="domcontentloaded")
            price_bus = desktop.locator('#vg-an-price-bus')
            usd_bus = desktop.locator('#vg-an-usd-bus')
            freq_bus = desktop.locator('#vg-an-freq-bus')
            zone_select = desktop.locator('#vg-an-zone-select')

            # Default HAN Zone 0 (Old Quarter) + HAN bus frequency
            self.assertEqual(price_bus.text_content().strip(), 'Bus 86: 45,000 VND ($1.80 USD)')
            self.assertEqual(usd_bus.text_content().strip(), '$1.80 USD')
            self.assertIn('06:15 to 22:00', freq_bus.text_content())

            # Switch HAN to Zone 1 (West Lake) — non-USD parenthetical must not leak into #vg-an-usd-bus
            zone_select.select_option('1')
            self.assertEqual(price_bus.text_content().strip(), 'GrabCar recommended (Bus 86 stops further south)')
            self.assertEqual(usd_bus.text_content().strip(), '')

            # Switch to SGN: Zone 0 -> Zone 2 (Thao Dien Bus 109 + Metro Line 1) -> verify freq_bus, Copy Arrival Sheet, and URL reload
            desktop.locator('.vg-an-chip[data-airport="SGN"]').click()
            self.assertEqual(price_bus.text_content().strip(), 'Bus 109: 15,000 VND ($0.60 USD)')
            self.assertEqual(usd_bus.text_content().strip(), '$0.60 USD')
            self.assertIn('Bus 109 runs every 20–30 mins', freq_bus.text_content())
            zone_select.select_option('2')
            self.assertIn('Metro Line 1', price_bus.text_content())
            self.assertEqual(usd_bus.text_content().strip(), '')

            # Verify Copy Arrival Sheet captures selected zone & zone-specific bus fare
            desktop.evaluate(
                "() => { window.__copiedSheet = ''; Object.defineProperty(navigator, 'clipboard', { value: { writeText: (t) => { window.__copiedSheet = t; return Promise.resolve(); } }, configurable: true }); }"
            )
            desktop.locator('#vg-an-copy-cheat-sheet').click()
            copied_text = desktop.evaluate("() => window.__copiedSheet")
            self.assertIn('District 2 / Thao Dien', copied_text)
            self.assertIn('Metro Line 1', copied_text)

            # Verify ?airport=SGN&zone=2 persists cleanly across reload
            synced_search = desktop.evaluate("() => window.location.search")
            self.assertIn('airport=SGN', synced_search)
            self.assertIn('zone=2', synced_search)
            desktop.reload(wait_until="domcontentloaded")
            self.assertEqual(desktop.locator('#vg-an-b-code').text_content().strip(), 'SGN')
            self.assertEqual(zone_select.input_value(), '2')
            self.assertIn('Metro Line 1', price_bus.text_content())

            zone_select.select_option('3')
            self.assertEqual(price_bus.text_content().strip(), 'Bus 152 to Trung Son then short Grab')

            # Switch to PQC: Zone 0 (paid VinBus 20k-50k since Jan 1, 2026) -> Zone 1 (Sunset Town clears USD) -> Zone 2 (50k full route)
            desktop.locator('.vg-an-chip[data-airport="PQC"]').click()
            self.assertEqual(price_bus.text_content().strip(), 'VinBus Route 17: 20,000–50,000 VND ($0.80–$2.00 USD)')
            self.assertEqual(usd_bus.text_content().strip(), '$0.80–$2.00 USD')
            self.assertIn('internal V-series resort shuttles', freq_bus.text_content())
            zone_select.select_option('1')
            self.assertEqual(price_bus.text_content().strip(), 'Taxi or Resort Transfer')
            self.assertEqual(usd_bus.text_content().strip(), '')
            zone_select.select_option('2')
            self.assertEqual(price_bus.text_content().strip(), 'VinBus Routes 17 & 19: 50,000 VND ($2.00 USD)')
            self.assertEqual(usd_bus.text_content().strip(), '$2.00 USD')

            # Switch to DAD: Zone 0 -> Zone 2 (Hoi An shared shuttle) + DAD 60-min frequency
            desktop.locator('.vg-an-chip[data-airport="DAD"]').click()
            self.assertEqual(price_bus.text_content().strip(), 'Taxi/Grab faster & cheaper than any bus')
            self.assertIn('every 60 mins', freq_bus.text_content())
            zone_select.select_option('2')
            self.assertEqual(price_bus.text_content().strip(), 'Shared Shuttle: 130,000 VND/pax')

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            desktop.close()

        # 2. Mobile (390x844) with minified .min.js + fallback + partial/malformed JSON + negated/genuine free shuttle checks
        mobile = self._browser.new_page(viewport={'width': 390, 'height': 844})
        m_console_errors = []
        m_page_errors = []
        mobile.on("console", lambda msg: m_console_errors.append(msg.text) if msg.type == "error" else None)
        mobile.on("pageerror", lambda err: m_page_errors.append(str(err)))
        try:
            import html as _html, json as _json, re as _re
            m_attr = _re.search(r'data-airports="([^"]+)"', an_html)
            self.assertIsNotNone(m_attr)
            airports_obj = _json.loads(_html.unescape(m_attr.group(1)))
            # Strip bus_fare from HAN zone 1 to test airport-level public_bus.fare fallback
            airports_obj['HAN']['zones'][1]['bus_fare'] = ''
            # Negated "No free shuttle" with USD price must show $6.00 USD, NOT "Free Shuttle"
            airports_obj['HAN']['zones'][2]['bus_fare'] = 'No free shuttle — Taxi 150,000 VND ($6.00 USD)'
            # Genuine complimentary shuttle must show "Free Shuttle"
            airports_obj['HAN']['zones'][3]['bus_fare'] = 'Complimentary Resort Shuttle (Free)'
            # Partial payload with missing public_bus & missing grab_fare on CXR must NOT throw TypeError
            del airports_obj['CXR']['public_bus']
            airports_obj['CXR']['zones'][0]['grab_fare'] = None
            airports_obj['CXR']['zones'][0]['bus_fare'] = ''
            patched_attr = _html.escape(_json.dumps(airports_obj), quote=True)
            patched_html = an_html[:m_attr.start(1)] + patched_attr + an_html[m_attr.end(1):]

            mobile.set_content(_make_doc(patched_html, use_min=True), wait_until="domcontentloaded")
            m_price_bus = mobile.locator('#vg-an-price-bus')
            m_usd_bus = mobile.locator('#vg-an-usd-bus')
            m_zone_select = mobile.locator('#vg-an-zone-select')

            # Zone 0 shows zone-specific fare; Zone 1 (empty bus_fare) falls back to data.public_bus.fare
            self.assertEqual(m_price_bus.text_content().strip(), 'Bus 86: 45,000 VND ($1.80 USD)')
            m_zone_select.select_option('1')
            self.assertEqual(m_price_bus.text_content().strip(), '45,000 VND (~$1.80 USD) per passenger')
            self.assertEqual(m_usd_bus.text_content().strip(), '~$1.80 USD')

            # Zone 2 negated "No free shuttle" extracts $6.00 USD; Zone 3 genuine free shuttle shows Free Shuttle
            m_zone_select.select_option('2')
            self.assertEqual(m_usd_bus.text_content().strip(), '$6.00 USD')
            m_zone_select.select_option('3')
            self.assertEqual(m_usd_bus.text_content().strip(), 'Free Shuttle')

            # Switch to partial-JSON CXR (missing public_bus & null grab_fare) — must degrade gracefully with 0 errors
            mobile.locator('.vg-an-chip[data-airport="CXR"]').click()
            self.assertEqual(mobile.locator('#vg-an-b-code').text_content().strip(), 'CXR')
            self.assertEqual(m_price_bus.text_content().strip(), '')
            self.assertEqual(m_usd_bus.text_content().strip(), '')

            # Switch to SGN Zone 2 on mobile and verify zero horizontal overflow & >=44px select tap target
            mobile.locator('.vg-an-chip[data-airport="SGN"]').click()
            m_zone_select.select_option('2')
            self.assertIn('Metro Line 1', m_price_bus.text_content())
            box = m_zone_select.bounding_box()
            self.assertIsNotNone(box)
            self.assertGreaterEqual(box['height'], 44.0)
            overflow = mobile.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            self.assertLessEqual(overflow, 1, f"Mobile horizontal overflow detected: {overflow}px")

            self.assertEqual(m_console_errors, [])
            self.assertEqual(m_page_errors, [])
        finally:
            mobile.close()

    def test_e2e_packing_checklist_interactive_toggles(self):
        """Playwright E2E: [vg_packing_checklist] tracks checked items and updates progress percentage."""
        pc_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-packing-checklist.php';\n"
            "echo vg_render_packing_checklist();\n"
        )
        self.assertNotIn('<script', pc_html.lower())
        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['packing']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {pc_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['packing']}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")

            counter_el = page.locator('[data-vg-checklist-counter]')
            initial_text = counter_el.inner_text()
            self.assertIn('0 of', initial_text)

            # Check the first item by clicking its custom visual checkbox
            page.locator('.vg-checklist-box-custom').first.click()

            updated_text = counter_el.inner_text()
            self.assertIn('1 of', updated_text)

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_itinerary_finder_interactive_filtering(self):
        """Playwright E2E: [vg_itinerary_finder] filters curated itineraries by duration and style."""
        it_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-itinerary-finder.php';\n"
            "echo vg_render_itinerary_finder_html();\n"
        )
        self.assertNotIn('<script', it_html.lower())
        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['itinerary']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {it_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['itinerary']}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")

            count_el = page.locator('.vg-finder-count')
            self.assertTrue(count_el.is_visible())

            # Filter by 7 Days
            page.locator('.vg-finder-pill[data-group="duration"][data-value="7d"]').click()
            visible_cards = page.locator('.vg-finder-card:not([style*="display: none"])')
            self.assertGreater(visible_cards.count(), 0)

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_stage209_toolkit_state_clipboard_and_print_remediation(self):
        """Playwright E2E (F04, F05, F15): Verifies clipboard fallback, URL state reload round-trips, and single window.print() invocation."""
        calc_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-cost-calculator.php';\n"
            "echo vg_render_cost_calculator_html();\n"
        )
        vc_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-visa-checker.php';\n"
            "echo vg_render_visa_checker_html();\n"
        )
        pc_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-packing-checklist.php';\n"
            "echo vg_render_packing_checklist();\n"
        )

        # 1. F05 & F04: Cost Calculator clipboard fallback + route/days URL round-trip + Reset
        calc_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['cost']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {calc_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['cost']}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        vc_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['visa']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {vc_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['visa']}</script>
        </body>
        </html>"""

        pc_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['packing']}</style>
            <style>{self.interactive_css}</style>
        </head>
        <body>
            {pc_html}
            <script>{self.toolkit_core_js}</script>
            <script>{self.toolkit_js_map['packing']}</script>
            <script>{self.guide_js}</script>
        </body>
        </html>"""

        def _handle_route(route):
            req_url = route.request.url
            if '/plan/vietnam-evisa/' in req_url:
                route.fulfill(status=200, content_type="text/html; charset=utf-8", body=vc_doc)
            elif '/plan/vietnam-first-trip-planning-checklist/' in req_url:
                route.fulfill(status=200, content_type="text/html; charset=utf-8", body=pc_doc)
            else:
                route.fulfill(status=200, content_type="text/html; charset=utf-8", body=calc_doc)

        page.route("https://vietnamguide.test/**", _handle_route)

        try:
            page.goto("https://vietnamguide.test/costs/vietnam-travel-cost/", wait_until="domcontentloaded")

            # F05: Simulate missing navigator.clipboard and verify fallbackCopy executes with 0 ReferenceErrors
            page.evaluate(
                "() => { Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true }); }"
            )
            page.locator('#vg-calc-copy-btn').click()
            page.locator('#vg-calc-share-link').click()
            self.assertEqual(page_errors, [])
            self.assertIn('Copied to clipboard!', page.locator('#vg-global-toast').inner_text())

            # F04: Click Ha Giang route preset (4 days, $140), then override duration to 7 days ($245)
            page.locator('.vg-calc-route-chip[data-route="ha-giang"]').click()
            self.assertEqual(page.locator('#vg-calc-total-display').text_content().strip(), '$140')
            page.locator('.vg-calc-preset-chip[data-days="7"]').click()
            self.assertEqual(page.locator('#vg-calc-days-display').text_content().strip(), '7 Days')
            self.assertEqual(page.locator('#vg-calc-total-display').text_content().strip(), '$245')

            # Reload page at the synced URL (?days=7&...&route=ha-giang)
            synced_search = page.evaluate("() => window.location.search")
            self.assertIn('route=ha-giang', synced_search)
            self.assertIn('days=7', synced_search)
            page.reload(wait_until="domcontentloaded")
            self.assertEqual(page.locator('#vg-calc-days-display').text_content().strip(), '7 Days')
            self.assertEqual(page.locator('#vg-calc-total-display').text_content().strip(), '$245')

            # Click Reset and verify route is cleared from URL and reload keeps 10 Days / $1,563
            page.locator('#vg-calc-reset-btn').click()
            reset_search = page.evaluate("() => window.location.search")
            self.assertNotIn('route=', reset_search)
            self.assertEqual(page.locator('#vg-calc-days-display').text_content().strip(), '10 Days')
            self.assertEqual(page.locator('#vg-calc-total-display').text_content().strip(), '$1,563')
            page.reload(wait_until="domcontentloaded")
            self.assertEqual(page.locator('#vg-calc-days-display').text_content().strip(), '10 Days')
            self.assertEqual(page.locator('#vg-calc-total-display').text_content().strip(), '$1,563')

            # 2. F04: Visa Checker entry=multiple URL round-trip
            page.goto("https://vietnamguide.test/plan/vietnam-evisa/", wait_until="domcontentloaded")
            page.locator('.vg-vc-toggle-btn[data-entry="multiple"]').click()
            vc_search = page.evaluate("() => window.location.search")
            self.assertIn('entry=multiple', vc_search)
            page.reload(wait_until="domcontentloaded")
            self.assertEqual(
                page.locator('.vg-vc-toggle-btn[data-entry="multiple"]').get_attribute('aria-checked'),
                'true',
            )
            self.assertEqual(page.locator('#vg-vc-cost-amount').text_content().strip(), '$50 USD')

            # 3. F15: Packing Checklist single window.print() invocation when guide-experience.js is present
            page.goto("https://vietnamguide.test/plan/vietnam-first-trip-planning-checklist/", wait_until="domcontentloaded")
            page.evaluate("() => { window.__printCount = 0; window.print = function() { window.__printCount += 1; }; }")
            page.locator('[data-vg-print]').click()
            print_count = page.evaluate("() => window.__printCount")
            self.assertEqual(print_count, 1)

            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_stage216_217_wai_aria_tabs_lightbox_focus_trap_wcag_aa_and_faq_dedup(self):
        """Playwright E2E (Stage 216-217): Live Chromium verification of WAI-ARIA APG Tabs (roving tabindex + Home/End), Lightbox Tab focus trap, WCAG 2.2 AA computed contrast (>=4.5:1), and zero duplicate FAQ rendering."""
        map_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-interactive-map.php';\n"
            "echo vg_interactive_map_shortcode();\n"
        )
        dispatch_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-photo-dispatch.php';\n"
            "echo vg_photo_dispatch_shortcode(['slug' => 'ha-long-dawn']);\n"
            "vg_render_photo_dispatch_lightbox_template();\n"
        )
        dedup_faq_html = _render_php_component(
            "require 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-seo.php';\n"
            "$authored = '<h2>Frequently Asked Questions</h2><h3>How much is Noi Bai Bus 86?</h3><p>Bus 86 costs 45,000 VND per passenger and runs every 25 minutes from T2 to Hanoi Old Quarter.</p>';\n"
            "echo $authored . vg_render_curated_faq_accordion('destinations/hanoi-travel-guide', $authored);\n"
        )
        self.assertNotIn('vg-curated-faq', dedup_faq_html)

        full_doc = f"""<!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <style>{self.homepage_css}</style>
            <style>{self.subpages_css}</style>
            <style>{self.search_404_css}</style>
            <style>{self.toolkit_core_css}</style>
            <style>{self.toolkit_css_map['cost']}</style>
            <style>{self.toolkit_css_map['season']}</style>
            <style>{self.toolkit_css_map['itinerary']}</style>
            <style>{self.interactive_css}</style>
            <style>{self.guide_css}</style>
        </head>
        <body class="vg-site" style="background:#FFFFFF;">
            {map_html}
            {dispatch_html}
            <section class="vg-cost-calculator"><span class="vg-calc-badge">Budget Engine</span></section>
            <section class="vg-season-matrix"><span class="vg-sm-badge">Climate Matrix</span></section>
            <section class="vg-itinerary-finder"><span class="vg-finder-kicker">Route Finder</span></section>
            <div class="vg-search-meta"><span class="vg-search-count vg-search-count--empty">No guides matched</span></div>
            <div><span class="vg-search-badge vg-search-badge--practical">Planning Guide</span></div>
            <article class="vg-guide-article">{dedup_faq_html}</article>
            <script>{self.interactive_js}</script>
        </body>
        </html>"""

        page = self._browser.new_page()
        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            page.set_content(full_doc, wait_until="domcontentloaded")

            # 1. WAI-ARIA APG Tabs roving tabindex + End/Home on [vg_interactive_map]
            map_tabs = page.locator('[data-vg-interactive-map] [role="tab"]')
            self.assertEqual(page.locator('#vg-tab-central-heritage').get_attribute('tabindex'), '0')
            page.locator('#vg-tab-central-heritage').focus()
            page.keyboard.press('End')
            last_map_tab = map_tabs.last
            self.assertEqual(last_map_tab.get_attribute('aria-selected'), 'true')
            self.assertEqual(last_map_tab.get_attribute('tabindex'), '0')
            self.assertEqual(page.locator('#vg-tab-central-heritage').get_attribute('tabindex'), '-1')
            page.keyboard.press('Home')
            first_map_tab = map_tabs.first
            self.assertEqual(first_map_tab.get_attribute('aria-selected'), 'true')
            self.assertEqual(first_map_tab.get_attribute('tabindex'), '0')

            # 2. WAI-ARIA APG Tabs roving tabindex + End/Home on [vg_photo_dispatch]
            disp_tabs = page.locator('[data-vg-photo-dispatch-suite] [role="tab"]')
            self.assertEqual(disp_tabs.first.get_attribute('tabindex'), '0')
            disp_tabs.first.focus()
            page.keyboard.press('End')
            self.assertEqual(disp_tabs.last.get_attribute('aria-selected'), 'true')
            self.assertEqual(disp_tabs.last.get_attribute('tabindex'), '0')
            page.keyboard.press('Home')
            self.assertEqual(disp_tabs.first.get_attribute('aria-selected'), 'true')

            # 3. Lightbox Tab focus trap & Escape focus restoration
            expand_btn = page.locator('#vg-dispatch-panel-ha-long-dawn .vg-dispatch-expand-btn')
            expand_btn.click()
            modal = page.locator('#vg-dispatch-modal')
            self.assertIn('is-active', modal.get_attribute('class') or '')
            self.assertIsNone(modal.get_attribute('hidden'))
            page.keyboard.press('Tab')
            active_in_modal = page.evaluate(
                "() => document.getElementById('vg-dispatch-modal').contains(document.activeElement)"
            )
            self.assertTrue(active_in_modal, "Tab focus must stay trapped inside open #vg-dispatch-modal")
            page.keyboard.press('Shift+Tab')
            active_in_modal_shift = page.evaluate(
                "() => document.getElementById('vg-dispatch-modal').contains(document.activeElement)"
            )
            self.assertTrue(active_in_modal_shift, "Shift+Tab focus must stay trapped inside open #vg-dispatch-modal")
            page.keyboard.press('Escape')
            self.assertNotIn('is-active', modal.get_attribute('class') or '')
            self.assertIsNotNone(modal.get_attribute('hidden'))

            # 4. Live Chromium WCAG 2.2 AA contrast verification (>= 4.5:1)
            contrast_results = page.evaluate("""() => {
                function parseRgb(str) {
                    const m = str.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
                    if (!m) return [255, 255, 255, 1];
                    return [Number(m[1]), Number(m[2]), Number(m[3]), m[4] !== undefined ? Number(m[4]) : 1];
                }
                function blend(fg, bg) {
                    const a = fg[3];
                    return [
                        fg[0] * a + bg[0] * (1 - a),
                        fg[1] * a + bg[1] * (1 - a),
                        fg[2] * a + bg[2] * (1 - a),
                    ];
                }
                function lum(rgb) {
                    const c = rgb.map(v => {
                        const s = v / 255;
                        return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
                    });
                    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
                }
                function ratio(fgRgb, bgRgb) {
                    const l1 = lum(fgRgb), l2 = lum(bgRgb);
                    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
                }
                function effectiveBg(el) {
                    let cur = el;
                    let stack = [];
                    while (cur && cur.nodeType === 1) {
                        const bg = parseRgb(getComputedStyle(cur).backgroundColor);
                        if (bg[3] > 0) stack.push(bg);
                        if (bg[3] === 1) break;
                        cur = cur.parentElement;
                    }
                    let base = [255, 255, 255];
                    for (let i = stack.length - 1; i >= 0; i--) {
                        base = blend(stack[i], base);
                    }
                    return base;
                }
                const selectors = [
                    '.vg-calc-badge',
                    '.vg-sm-badge',
                    '.vg-finder-kicker',
                    '.vg-search-count--empty',
                    '.vg-search-badge--practical'
                ];
                return selectors.map(sel => {
                    const el = document.querySelector(sel);
                    const fg = parseRgb(getComputedStyle(el).color);
                    const bg = effectiveBg(el);
                    return { sel, ratio: Number(ratio(fg.slice(0, 3), bg).toFixed(2)) };
                });
            }""")
            for item in contrast_results:
                self.assertGreaterEqual(
                    item['ratio'],
                    4.5,
                    f"WCAG 2.2 AA contrast failure on {item['sel']}: {item['ratio']}:1 < 4.5:1",
                )

            # 5. Zero duplicate FAQ headings in rendered DOM
            self.assertEqual(page.locator('.vg-curated-faq').count(), 0)
            self.assertEqual(console_errors, [])
            self.assertEqual(page_errors, [])
        finally:
            page.close()

    def test_e2e_wcag_aa_contrast_on_hover_and_pattern_kicker(self):
        """Playwright E2E: Hover states (.vg-dispatch-expand-btn:hover, .vg-dispatch-link:hover) and dark pattern kickers meet WCAG 2.2 AA (>= 4.5:1)."""
        patterns_css = (ASSETS_DIR / 'css' / 'guide-patterns.css').read_text(encoding='utf-8')
        full_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <style>{self.homepage_css}\n{self.interactive_css}\n{patterns_css}</style>
</head>
<body>
  <div class="vg-dispatch-stage" style="padding:20px;background:#101417;">
    <button type="button" class="vg-dispatch-expand-btn">Inspect High-Res</button>
  </div>
  <div class="vg-dispatch-meta-strip">
    <a class="vg-dispatch-link" href="#">Read Full Field Guide</a>
  </div>
  <section class="vg-pattern-recommendation-row">
    <div class="vg-pattern-recommendation-row__copy">
      <p class="vg-pattern-kicker">Editorial Recommendation</p>
      <h2>Choose Two Regions</h2>
    </div>
  </section>
</body>
</html>"""
        page = self._browser.new_page(viewport={'width': 1280, 'height': 900})
        contrast_fn = """(sel) => {
            const el = document.querySelector(sel);
            function parseRgb(str) {
                const m = str.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
                return m ? [+m[1], +m[2], +m[3], m[4] !== undefined ? +m[4] : 1] : [0, 0, 0, 1];
            }
            function blend(fg, bg) {
                const a = fg[3];
                return [
                    Math.round(fg[0] * a + bg[0] * (1 - a)),
                    Math.round(fg[1] * a + bg[1] * (1 - a)),
                    Math.round(fg[2] * a + bg[2] * (1 - a)),
                ];
            }
            function lum(rgb) {
                const f = v => { const s = v / 255; return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4); };
                return 0.2126 * f(rgb[0]) + 0.7152 * f(rgb[1]) + 0.0722 * f(rgb[2]);
            }
            let cur = el, stack = [];
            while (cur && cur.nodeType === 1) {
                const bg = parseRgb(getComputedStyle(cur).backgroundColor);
                if (bg[3] > 0) stack.push(bg);
                if (bg[3] === 1) break;
                cur = cur.parentElement;
            }
            let bg = [247, 244, 237];
            for (let i = stack.length - 1; i >= 0; i--) bg = blend(stack[i], bg);
            const fg = blend(parseRgb(getComputedStyle(el).color), bg);
            const l1 = Math.max(lum(fg), lum(bg)), l2 = Math.min(lum(fg), lum(bg));
            return Number(((l1 + 0.05) / (l2 + 0.05)).toFixed(2));
        }"""
        try:
            page.set_content(full_doc, wait_until="domcontentloaded")
            page.locator('.vg-dispatch-expand-btn').hover()
            page.wait_for_timeout(250)
            expand_ratio = page.evaluate(contrast_fn, '.vg-dispatch-expand-btn')
            self.assertGreaterEqual(expand_ratio, 4.5, f".vg-dispatch-expand-btn:hover contrast {expand_ratio}:1 < 4.5:1")

            page.locator('.vg-dispatch-link').hover()
            page.wait_for_timeout(250)
            link_ratio = page.evaluate(contrast_fn, '.vg-dispatch-link')
            self.assertGreaterEqual(link_ratio, 4.5, f".vg-dispatch-link:hover contrast {link_ratio}:1 < 4.5:1")

            kicker_ratio = page.evaluate(contrast_fn, '.vg-pattern-recommendation-row .vg-pattern-kicker')
            self.assertGreaterEqual(kicker_ratio, 4.5, f".vg-pattern-recommendation-row .vg-pattern-kicker contrast {kicker_ratio}:1 < 4.5:1")
        finally:
            page.close()


if __name__ == '__main__':
    unittest.main()

