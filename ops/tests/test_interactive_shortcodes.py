# -*- coding: utf-8 -*-
"""
Unit and Contract Tests for VietnamGuide Interactive Travel Toolkit Components.
Verifies zero H2 heading pollution (TOC safety), unique DOM IDs, shortcode registrations,
and target slug coverage across all 4 interactive components.
"""
import glob
import os
from pathlib import Path
import re
import subprocess
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
THEME_INC = os.path.join(REPO_ROOT, 'wordpress', 'wp-content', 'themes', 'vietnamguide-premium', 'inc')
THEME_DIR = os.path.join(REPO_ROOT, 'wordpress', 'wp-content', 'themes', 'vietnamguide-premium')
HTACCESS_FILE = os.path.join(REPO_ROOT, 'wordpress', '.htaccess')

THEME_JS = os.path.join(THEME_DIR, 'assets', 'js')

FILES = {
    'visa_checker': os.path.join(THEME_INC, 'guide-visa-checker.php'),
    'season_matrix': os.path.join(THEME_INC, 'guide-season-matrix.php'),
    'cost_calculator': os.path.join(THEME_INC, 'guide-cost-calculator.php'),
    'itinerary_finder': os.path.join(THEME_INC, 'guide-itinerary-finder.php'),
    'airport_navigator': os.path.join(THEME_INC, 'guide-airport-navigator.php'),
    'packing_checklist': os.path.join(THEME_INC, 'guide-packing-checklist.php'),
}
JS_FILES = {
    'visa_checker': [os.path.join(THEME_JS, 'toolkit-core.js'), os.path.join(THEME_JS, 'toolkit-visa-checker.js')],
    'season_matrix': [os.path.join(THEME_JS, 'toolkit-core.js'), os.path.join(THEME_JS, 'toolkit-season-matrix.js')],
    'cost_calculator': [os.path.join(THEME_JS, 'toolkit-core.js'), os.path.join(THEME_JS, 'toolkit-cost-calculator.js'), os.path.join(THEME_JS, 'toolkit-route-budget.js')],
    'itinerary_finder': [os.path.join(THEME_JS, 'toolkit-core.js'), os.path.join(THEME_JS, 'toolkit-itinerary-finder.js')],
    'airport_navigator': [os.path.join(THEME_JS, 'toolkit-core.js'), os.path.join(THEME_JS, 'toolkit-airport-navigator.js')],
    'packing_checklist': [os.path.join(THEME_JS, 'toolkit-core.js'), os.path.join(THEME_JS, 'toolkit-packing-checklist.js')],
}
SEO_FILE = os.path.join(THEME_INC, 'guide-seo.php')
SEO_MODULE_FILES = [
    os.path.join(THEME_INC, 'guide-seo.php'),
    os.path.join(THEME_INC, 'seo-media.php'),
    os.path.join(THEME_INC, 'seo-clusters.php'),
    os.path.join(THEME_INC, 'seo-schema.php'),
    os.path.join(THEME_INC, 'seo-runtime.php'),
]


def _read_all_seo_modules() -> str:
    parts = []
    for p in SEO_MODULE_FILES:
        with open(p, 'r', encoding='utf-8') as f:
            parts.append(f.read())
    return "\n".join(parts)


class TestInteractiveShortcodes(unittest.TestCase):

    def setUp(self):
        self.php_contents = {}
        self.contents = {}
        for key, path in FILES.items():
            self.assertTrue(os.path.isfile(path), f"Missing file: {path}")
            with open(path, 'r', encoding='utf-8') as f:
                php_text = f.read()
            self.php_contents[key] = php_text
            combined = [php_text]
            for js_path in JS_FILES.get(key, []):
                self.assertTrue(os.path.isfile(js_path), f"Missing external toolkit JS file: {js_path}")
                with open(js_path, 'r', encoding='utf-8') as jf:
                    combined.append(jf.read())
            self.contents[key] = "\n".join(combined)

    def test_shortcodes_registered(self):
        """All 6 components must register their corresponding shortcode."""
        expected_shortcodes = {
            'visa_checker': 'vg_visa_checker',
            'season_matrix': 'vg_season_matrix',
            'cost_calculator': 'vg_cost_calculator',
            'itinerary_finder': 'vg_itinerary_finder',
            'airport_navigator': 'vg_airport_navigator',
            'packing_checklist': 'vg_packing_checklist',
        }
        for key, sc in expected_shortcodes.items():
            pattern = rf"add_shortcode\(\s*['\"]{sc}['\"]\s*,"
            self.assertRegex(
                self.contents[key],
                pattern,
                f"File for {key} must register shortcode [{sc}]"
            )

    def test_zero_h2_in_components(self):
        """Interactive components must NEVER emit <h2> tags to avoid TOC pollution."""
        for key, content in self.contents.items():
            h2_matches = re.findall(r'<h2\b[^>]*>', content, re.IGNORECASE)
            self.assertEqual(
                len(h2_matches),
                0,
                f"{key} contains {len(h2_matches)} <h2> tag(s): {h2_matches}. Must use <div role='heading' aria-level='2'> instead."
            )

    def test_zero_duplicate_ids_in_each_component(self):
        """Each component must have unique element IDs internally."""
        for key, content in self.contents.items():
            # Find all id="..." in HTML markup (ignore PHP code comments)
            ids = re.findall(r'\bid=["\']([a-zA-Z0-9_\-]+)["\']', content)
            seen = set()
            duplicates = []
            for el_id in ids:
                if el_id in seen:
                    duplicates.append(el_id)
                seen.add(el_id)
            self.assertEqual(
                len(duplicates),
                0,
                f"{key} has duplicate DOM IDs: {duplicates}"
            )

    def test_target_slugs_in_auto_injection(self):
        """Auto-injection functions must cover strategic high-intent routes with one primary tool per page."""
        # Visa checker targets
        self.assertIn('vietnam-evisa', self.contents['visa_checker'])
        self.assertIn('phu-quoc-visa-exemption-guide', self.contents['visa_checker'])

        # Season matrix targets
        self.assertIn('best-time-to-visit-vietnam', self.contents['season_matrix'])
        self.assertIn('best-time-for-northern-vietnam', self.contents['season_matrix'])
        self.assertIn('vietnam-rainy-season-flexible-route', self.contents['season_matrix'])

        # Cost calculator targets
        self.assertIn('vietnam-travel-cost', self.contents['cost_calculator'])
        self.assertIn('where-to-stay-in-vietnam-base-decisions', self.contents['cost_calculator'])

        # Itinerary finder targets
        self.assertIn('itineraries', self.contents['itinerary_finder'])
        self.assertIn('best-vietnam-routes-first-time-visitors', self.contents['itinerary_finder'])

        # Airport navigator targets
        self.assertIn('vietnam-airport-arrival-checklist', self.contents['airport_navigator'])
        self.assertIn('transport-within-vietnam', self.contents['airport_navigator'])
        self.assertIn('safety-and-scams-in-vietnam', self.contents['airport_navigator'])

        # Packing checklist targets
        self.assertIn('vietnam-first-trip-planning-checklist', self.contents['packing_checklist'])
        self.assertIn('what-to-pack-for-vietnam-region-season', self.contents['packing_checklist'])

    def test_zero_multi_toolkit_auto_injection_collisions(self):
        """Design v2.1: Each route slug may auto-inject at most one primary interactive toolkit."""
        slug_sets = {}
        for key in [
            'visa_checker',
            'cost_calculator',
            'airport_navigator',
            'season_matrix',
            'packing_checklist',
            'itinerary_finder',
        ]:
            m = re.search(
                r'function\s+vg_get_[a-z_]+_slugs\(\):\s*array\s*\{\s*return\s*\[(.*?)\];',
                self.contents[key],
                re.S,
            )
            self.assertIsNotNone(m, f"Could not find vg_get_*_slugs() in {key}")
            slug_sets[key] = set(re.findall(r"'([a-z0-9-]+)'", m.group(1)))
            self.assertGreater(len(slug_sets[key]), 0, f"Empty slug list in {key}")

        keys = list(slug_sets.keys())
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                overlap = sorted(slug_sets[keys[i]] & slug_sets[keys[j]])
                self.assertEqual(
                    overlap,
                    [],
                    f"Multi-toolkit auto-injection collision between {keys[i]} and {keys[j]}: {overlap}",
                )

    def test_php_syntax_linter(self):
        """All modified PHP files must pass php -l syntax check."""
        for key, path in FILES.items():
            res = subprocess.run(['php', '-l', path], capture_output=True, text=True)
            self.assertEqual(
                res.returncode,
                0,
                f"PHP syntax error in {path}:\n{res.stdout}\n{res.stderr}"
            )


    def test_aria_live_regions(self):
        """All interactive components must contain aria-live='polite' for WCAG 2.2 AA dynamic announcements."""
        for key, content in self.contents.items():
            self.assertIn(
                'aria-live="polite"',
                content,
                f"Component {key} must have at least one element with aria-live='polite' for screen reader accessibility."
            )

    def test_session_storage_continuity(self):
        """Interactive components must utilize sessionStorage for seamless user state continuity."""
        session_keys = ['cost_calculator', 'airport_navigator', 'itinerary_finder', 'visa_checker', 'season_matrix', 'packing_checklist']
        for key in session_keys:
            self.assertIn(
                'sessionStorage',
                self.contents[key],
                f"Component {key} must use sessionStorage for cross-tool state persistence."
            )

    def test_cross_tool_synergy_links(self):
        """Components must feature cross-tool synergy links connecting the travel planning workflow."""
        # Airport navigator links to visa, cost calculator, weather, itineraries, and packing checklist
        self.assertIn('/plan/vietnam-evisa/', self.contents['airport_navigator'])
        self.assertIn('/plan/vietnam-travel-cost/', self.contents['airport_navigator'])
        self.assertIn('/plan/best-time-to-visit-vietnam/', self.contents['airport_navigator'])
        self.assertIn('/itineraries/', self.contents['airport_navigator'])
        self.assertIn('/plan/vietnam-first-trip-planning-checklist/', self.contents['airport_navigator'])

        # Cost calculator links to visa, itineraries, airport, weather, and packing checklist
        self.assertIn('/plan/vietnam-evisa/', self.contents['cost_calculator'])
        self.assertIn('/itineraries/', self.contents['cost_calculator'])
        self.assertIn('/plan/vietnam-airport-arrival-checklist/', self.contents['cost_calculator'])
        self.assertIn('/plan/best-time-to-visit-vietnam/', self.contents['cost_calculator'])
        self.assertIn('/plan/vietnam-first-trip-planning-checklist/', self.contents['cost_calculator'])

        # Itinerary finder links to climate/seasonality, costs, visa, airport, and packing checklist
        self.assertIn('/plan/best-time-to-visit-vietnam/', self.contents['itinerary_finder'])
        self.assertIn('/plan/vietnam-travel-cost/', self.contents['itinerary_finder'])
        self.assertIn('/plan/vietnam-evisa/', self.contents['itinerary_finder'])
        self.assertIn('/plan/vietnam-airport-arrival-checklist/', self.contents['itinerary_finder'])
        self.assertIn('/plan/vietnam-first-trip-planning-checklist/', self.contents['itinerary_finder'])

        # Visa checker links to itineraries, airport, costs, weather, and packing checklist
        self.assertIn('/itineraries/', self.contents['visa_checker'])
        self.assertIn('/plan/vietnam-airport-arrival-checklist/', self.contents['visa_checker'])
        self.assertIn('/plan/vietnam-travel-cost/', self.contents['visa_checker'])
        self.assertIn('/plan/best-time-to-visit-vietnam/', self.contents['visa_checker'])
        self.assertIn('/plan/vietnam-first-trip-planning-checklist/', self.contents['visa_checker'])

        # Season matrix links to visa, costs, airport, itineraries, and packing checklist
        self.assertIn('/plan/vietnam-evisa/', self.contents['season_matrix'])
        self.assertIn('/plan/vietnam-travel-cost/', self.contents['season_matrix'])
        self.assertIn('/plan/vietnam-airport-arrival-checklist/', self.contents['season_matrix'])
        self.assertIn('/itineraries/', self.contents['season_matrix'])
        self.assertIn('/plan/vietnam-first-trip-planning-checklist/', self.contents['season_matrix'])

        # Packing checklist links to visa, costs, best time, airport, and itineraries
        self.assertIn('/plan/vietnam-evisa/', self.contents['packing_checklist'])
        self.assertIn('/plan/vietnam-travel-cost/', self.contents['packing_checklist'])
        self.assertIn('/plan/best-time-to-visit-vietnam/', self.contents['packing_checklist'])
        self.assertIn('/plan/vietnam-airport-arrival-checklist/', self.contents['packing_checklist'])
        self.assertIn('/itineraries/', self.contents['packing_checklist'])
        self.assertIn('/itineraries/10-days-in-vietnam/', self.contents['packing_checklist'])

    def test_url_query_sync_presence(self):
        """All 5 interactive components must support URL query/hash parameter state synchronization."""
        for key, content in self.contents.items():
            self.assertTrue(
                ('URLSearchParams' in content or 'window.location.search' in content or 'window.location.hash' in content) and 'history.replaceState' in content,
                f"Component {key} must support bidirectional URL parameter state sync via history.replaceState."
            )

    def test_storage_fallback_resilience(self):
        """Interactive components must feature resilient storage with fallback handling."""
        for key, content in self.contents.items():
            self.assertTrue(
                'localStorage' in content and 'try' in content,
                f"Component {key} must feature exception-safe storage access with localStorage fallback."
            )

    def test_noscript_fallback_presence(self):
        """All 5 interactive components must contain a semantic <noscript> fallback block."""
        for key, content in self.contents.items():
            self.assertIn(
                '<noscript>',
                content,
                f"Component {key} must contain a <noscript> block for zero-JS resilience."
            )

    def test_input_bounds_clamping_and_whitelisting(self):
        """Cost calculator and interactive widgets must clamp numerical inputs with Math.min/Math.max."""
        self.assertIn(
            'Math.max',
            self.contents['cost_calculator'],
            "Cost calculator must clamp duration and passenger inputs."
        )
        self.assertIn(
            'Math.min',
            self.contents['cost_calculator'],
            "Cost calculator must clamp duration and passenger inputs."
        )

    def test_schema_geocoordinates_coverage(self):
        """Destination schema must feature GeoCoordinates (latitude, longitude) for rich snippets."""
        self.assertTrue(os.path.isfile(SEO_FILE), f"Missing SEO file: {SEO_FILE}")
        seo_content = _read_all_seo_modules()
        self.assertIn('GeoCoordinates', seo_content, "Schema must generate GeoCoordinates type.")
        self.assertIn("'latitude'", seo_content, "Cluster registry must specify latitude.")
        self.assertIn("'longitude'", seo_content, "Cluster registry must specify longitude.")

    def test_wcag_aaa_aria_live_announcers(self):
        """All 5 interactive shortcodes must include an aria-live='polite' region for screen reader feedback."""
        for name, path in FILES.items():
            with open(path, 'r', encoding='utf-8') as f:
                code = f.read()
            self.assertIn('aria-live="polite"', code, f"{name} must provide an aria-live='polite' status container.")
            self.assertIn('role="status"', code, f"{name} must assign role='status' to live announcer.")

    def test_keyboard_accessibility_contracts(self):
        """Interactive chips and pills must support keyboard focus and Enter/Space event handlers."""
        for name, path in FILES.items():
            with open(path, 'r', encoding='utf-8') as f:
                code = f.read()
            self.assertTrue('keydown' in code or 'tabindex="0"' in code or '<button' in code,
                            f"{name} must support accessible keyboard interaction.")

    def test_schema_postal_address_and_map(self):
        """TouristDestination schema must feature PostalAddress (addressRegion, addressCountry) and hasMap."""
        seo_content = _read_all_seo_modules()
        self.assertIn('PostalAddress', seo_content, "Schema must generate PostalAddress type.")
        self.assertIn("'addressRegion'", seo_content, "Cluster registry must specify addressRegion.")
        self.assertIn("'hasMap'", seo_content, "Destination node must feature hasMap property.")

    def test_schema_wikidata_knowledge_graph_links(self):
        """TouristDestination schema must feature canonical Wikidata and Wikipedia sameAs links."""
        seo_content = _read_all_seo_modules()
        self.assertIn("'wikidata'", seo_content)
        self.assertIn("'wikipedia'", seo_content)
        self.assertIn('https://www.wikidata.org/wiki/Q1858', seo_content)  # Hanoi
        self.assertIn('https://www.wikidata.org/wiki/Q190128', seo_content)  # Ha Long
        self.assertIn('https://www.wikidata.org/wiki/Q36900', seo_content)  # Ninh Binh
        self.assertIn('https://www.wikidata.org/wiki/Q25282', seo_content)  # Da Nang
        self.assertIn('https://www.wikidata.org/wiki/Q1854', seo_content)  # HCMC
        self.assertIn('https://en.wikipedia.org/wiki/Hanoi', seo_content)
        self.assertIn('https://en.wikipedia.org/wiki/Vietnam', seo_content)

    def test_multi_currency_support(self):
        """Cost calculator must support 5 major currencies: USD, VND, EUR, GBP, AUD."""
        calc_content = self.contents['cost_calculator']
        currencies = ['USD', 'VND', 'EUR', 'GBP', 'AUD']
        for cur in currencies:
            self.assertIn(
                f'data-currency="{cur}"',
                calc_content,
                f"Cost calculator must contain a currency button for {cur}."
            )
            self.assertIn(
                f"'{cur}'",
                calc_content,
                f"Cost calculator JS must register currency {cur}."
            )
        self.assertIn('USD_TO_EUR', calc_content)
        self.assertIn('USD_TO_GBP', calc_content)
        self.assertIn('USD_TO_AUD', calc_content)
        self.assertIn('formatCurrency', calc_content)

    def test_viral_social_share_bars(self):
        """All 6 interactive toolkits must feature a viral share bar with WhatsApp, Telegram, and Copy Link."""
        for key, content in self.contents.items():
            self.assertIn(
                'vg-tool-share-bar',
                content,
                f"Toolkit {key} must contain a .vg-tool-share-bar container."
            )
            self.assertIn(
                'vg-btn-share--wa',
                content,
                f"Toolkit {key} must feature a 1-click WhatsApp share button."
            )
            self.assertIn(
                'vg-btn-share--tg',
                content,
                f"Toolkit {key} must feature a 1-click Telegram share button."
            )
            self.assertIn(
                'showToast',
                content,
                f"Toolkit {key} must implement interactive toast feedback on link copy."
            )

    def test_telemetry_vgtrack_integration(self):
        """All 6 interactive toolkits must dispatch telemetry events via window.vgTrack."""
        expected_events = {
            'cost_calculator': 'vg_calc_budget',
            'visa_checker': 'vg_visa_check',
            'season_matrix': 'vg_weather_select',
            'airport_navigator': 'vg_airport_view',
            'itinerary_finder': 'vg_itinerary_filter',
            'packing_checklist': 'vg_checklist_toggle',
        }
        for key, event_name in expected_events.items():
            self.assertIn(
                event_name,
                self.contents[key],
                f"Toolkit {key} must dispatch telemetry event '{event_name}'."
            )

    def test_rss_feed_page_inclusion(self):
        """seo-runtime.php must filter main RSS query to include 'page' post type."""
        seo_code = _read_all_seo_modules()
        self.assertIn("['page', 'post']", seo_code, "Main RSS query must include pages and posts.")

    def test_mobile_qr_share_integration(self):
        """All 6 interactive toolkits must feature a QR to Phone share button and window.vgOpenQrModal."""
        for key, content in self.contents.items():
            self.assertIn(
                'vg-btn-share--qr',
                content,
                f"Toolkit {key} must feature a .vg-btn-share--qr button for mobile transition."
            )
            self.assertIn(
                'vgOpenQrModal',
                content,
                f"Toolkit {key} must wire click event to window.vgOpenQrModal."
            )

    def test_reading_experience_and_floating_dock(self):
        """Guide experience template and assets must implement reading progress and floating dock."""
        guide_part = os.path.join(THEME_DIR, 'template-parts', 'guide-page.php')
        guide_css_file = os.path.join(THEME_DIR, 'assets', 'css', 'guide-experience.css')
        toolkit_core_css_file = os.path.join(THEME_DIR, 'assets', 'css', 'toolkit-core.css')
        analytics_file = os.path.join(THEME_DIR, 'inc', 'guide-analytics.php')

        with open(guide_part, 'r', encoding='utf-8') as f:
            gp_code = f.read()
        self.assertIn('vg-reading-progress', gp_code, "guide-page.php must contain reading progress bar.")
        self.assertIn('vg-floating-dock', gp_code, "guide-page.php must contain floating tactical dock.")

        with open(guide_css_file, 'r', encoding='utf-8') as f:
            guide_css = f.read()
        self.assertIn('.vg-reading-progress', guide_css, "guide-experience.css must style reading progress.")
        self.assertIn('.vg-floating-dock', guide_css, "guide-experience.css must style floating dock.")

        with open(toolkit_core_css_file, 'r', encoding='utf-8') as f:
            tk_css = f.read()
        self.assertIn('.vg-qr-modal', tk_css, "toolkit-core.css must style QR modal.")

        with open(analytics_file, 'r', encoding='utf-8') as f:
            analytics_code = f.read()
        self.assertIn('window.vgOpenQrModal', analytics_code, "guide-analytics.php must define window.vgOpenQrModal.")

    def test_security_htaccess_hardening(self):
        """wordpress/.htaccess must block scanner probes, xmlrpc, and brute-force wp-login."""
        htaccess_file = HTACCESS_FILE
        self.assertTrue(os.path.isfile(htaccess_file), f"Missing .htaccess at {htaccess_file}")
        with open(htaccess_file, 'r', encoding='utf-8') as f:
            ht_code = f.read()
        self.assertIn('.env', ht_code, ".htaccess must block .env scanner probes.")
        self.assertIn('xmlrpc', ht_code, ".htaccess must block xmlrpc.php.")
        self.assertIn('access=editorial', ht_code, ".htaccess must protect wp-login.php with editorial access key.")

    def test_search_engine_discovery_and_auto_ping(self):
        """Modular SEO runtime must implement Webmaster verification tags, endpoints, and non-blocking Auto-Ping engine."""
        seo_code = _read_all_seo_modules()

        # 1. Webmaster meta verification tags
        self.assertIn('google-site-verification', seo_code, "Must output google-site-verification meta tag.")
        self.assertIn('msvalidate.01', seo_code, "Must output msvalidate.01 meta tag for Bing Webmaster.")

        # 2. Webmaster verification virtual endpoints
        self.assertIn('vg_handle_webmaster_verification_endpoints', seo_code, "Must define verification endpoint handler.")
        self.assertIn('bingsiteauth.xml', seo_code.lower(), "Must handle /BingSiteAuth.xml endpoint.")
        self.assertIn('vg_dispatch_indexnow', seo_code, "Must define IndexNow dispatch function.")
        self.assertIn('api.indexnow.org', seo_code, "Must target api.indexnow.org.")
        self.assertIn('bing.com/indexnow', seo_code, "Must target bing.com/indexnow.")

        # 3. WebSub / PubSubHubbub pings
        self.assertIn('vg_dispatch_websub_pings', seo_code, "Must define WebSub pinger.")
        self.assertIn('pubsubhubbub.appspot.com', seo_code, "Must ping pubsubhubbub hub.")
        self.assertIn('superfeedr.com/hubbub', seo_code, "Must ping superfeedr hub.")

        # 4. Post publish transition hook with non-blocking & debounce
        self.assertIn('vg_handle_post_publish_discovery', seo_code, "Must define transition hook handler.")
        self.assertIn('transition_post_status', seo_code, "Must hook into transition_post_status.")
        self.assertIn('vg_ping_lock_', seo_code, "Must implement debounce lock transient.")
        self.assertIn("'blocking'    => false", seo_code, "Must enforce non-blocking HTTP dispatch for editorial speed.")
        self.assertIn('litespeed_purge_url', seo_code, "Must invalidate sitemap and feed cache upon publication.")

    def test_route_budget_widget_and_presets(self):
        """guide-cost-calculator.php must implement Route Presets and the [vg_route_budget] shortcode."""
        calc_code = self.contents['cost_calculator']

        # 1. Shortcode and render function
        self.assertIn("add_shortcode('vg_route_budget'", calc_code, "Must register [vg_route_budget] shortcode.")
        self.assertIn("function vg_render_route_budget_widget", calc_code, "Must define vg_render_route_budget_widget().")

        # 2. Route presets coverage
        self.assertIn("'ha-giang'", calc_code, "Must support ha-giang route preset.")
        self.assertIn("'da-nang-hoi-an'", calc_code, "Must support da-nang-hoi-an route preset.")
        self.assertIn("'hanoi-ninh-binh-halong'", calc_code, "Must support hanoi-ninh-binh-halong route preset.")
        self.assertIn("'classic-10d'", calc_code, "Must support classic-10d route preset.")

        # 3. Tactile route chips and route profile card
        self.assertIn('vg-calc-route-chips', calc_code, "Must render route preset chips wrapper.")
        self.assertIn('data-route="ha-giang"', calc_code, "Must render Ha Giang preset chip.")
        self.assertIn('data-route="da-nang-hoi-an"', calc_code, "Must render Da Nang & Hoi An preset chip.")
        self.assertIn('vg-calc-route-profile', calc_code, "Must render route profile verified costs card.")

        # 4. Route budget widget markup contract
        self.assertIn('vg-route-budget-widget', calc_code, "Widget must use .vg-route-budget-widget container.")
        self.assertIn('vg-rb-mode-toggle', calc_code, "Widget must provide mode toggle.")
        self.assertIn('vg-rb-currency-toggle', calc_code, "Widget must provide currency toggle.")
        self.assertIn('vg-rb-btn-cta', calc_code, "Widget must provide CTA deep-linking to full calculator.")

    def test_zero_h2_invariant_across_all_inc_files(self):
        """Zero-H2 Invariant must hold across all PHP files in inc/*.php to prevent TOC corruption."""
        inc_files = glob.glob(os.path.join(THEME_INC, '*.php'))
        self.assertGreaterEqual(len(inc_files), 17, f"Expected at least 17 PHP files in {THEME_INC}, found {len(inc_files)}")
        for php_path in sorted(inc_files):
            basename = os.path.basename(php_path)
            with open(php_path, 'r', encoding='utf-8') as f:
                code = f.read()
            h2_matches = re.findall(r'<h2\b', code, re.IGNORECASE)
            self.assertEqual(
                len(h2_matches),
                0,
                f"Zero-H2 violation in {basename}: found {len(h2_matches)} <h2> tags: {h2_matches}"
            )

    def test_all_theme_shortcodes_registered_via_functions_php(self):
        """All shortcodes defined across inc/*.php must be loaded via functions.php and prefixed with vg_."""
        functions_file = os.path.join(THEME_DIR, 'functions.php')
        self.assertTrue(os.path.isfile(functions_file), f"Missing {functions_file}")
        with open(functions_file, 'r', encoding='utf-8') as f:
            func_code = f.read()
        with open(SEO_FILE, 'r', encoding='utf-8') as f:
            seo_boot_code = f.read()

        inc_files = glob.glob(os.path.join(THEME_INC, '*.php'))
        found_shortcodes = []
        for path in inc_files:
            base = os.path.basename(path)
            rel_inc = '/inc/' + base
            with open(path, 'r', encoding='utf-8') as f:
                code = f.read()
            shortcodes = re.findall(r"add_shortcode\(\s*['\"]([^'\"]+)['\"]", code)
            if shortcodes:
                loaded_via_functions = (rel_inc in func_code) or (
                    '/inc/guide-seo.php' in func_code and f"/{base}'" in seo_boot_code
                )
                self.assertTrue(
                    loaded_via_functions,
                    f"File {rel_inc} registers shortcode(s) {shortcodes} but is not required via functions.php"
                )
                found_shortcodes.extend(shortcodes)

        self.assertGreaterEqual(len(found_shortcodes), 10, "Expected at least 10 registered shortcodes")
        for sc in found_shortcodes:
            self.assertTrue(
                sc.startswith('vg_'),
                f"Shortcode [{sc}] must adhere to vg_ prefix convention"
            )

        expected_core = [
            'vg_interactive_map',
            'vg_photo_dispatch',
            'vg_visa_checker',
            'vg_season_matrix',
            'vg_cost_calculator',
            'vg_route_budget',
            'vg_itinerary_finder',
            'vg_airport_navigator',
            'vg_packing_checklist',
        ]
        for sc in expected_core:
            self.assertIn(sc, found_shortcodes, f"Expected core shortcode [{sc}] not found")

    def test_css_class_prefix_scoping(self):
        """Interactive shortcode components must scope their CSS classes with the 'vg-' prefix."""
        root_class_patterns = {
            'visa_checker': r'<section\s+class="([^"]*vg-visa-checker[^"]*)"',
            'season_matrix': r'<section\s+class="([^"]*vg-season-matrix[^"]*)"',
            'cost_calculator': r'<section\s+class="([^"]*vg-cost-calculator[^"]*)"',
            'itinerary_finder': r'<section\s+class="([^"]*vg-itinerary-finder[^"]*)"',
            'airport_navigator': r'<section\s+class="([^"]*vg-airport-navigator[^"]*)"',
            'packing_checklist': r'<section\s+class="([^"]*vg-checklist-widget[^"]*)"',
        }
        for key, pattern in root_class_patterns.items():
            self.assertRegex(
                self.contents[key],
                pattern,
                f"Component {key} must scope container with vg- prefixed class"
            )

        map_path = os.path.join(THEME_INC, 'guide-interactive-map.php')
        photo_path = os.path.join(THEME_INC, 'guide-photo-dispatch.php')
        with open(map_path, 'r', encoding='utf-8') as f:
            map_code = f.read()
        with open(photo_path, 'r', encoding='utf-8') as f:
            photo_code = f.read()

        self.assertIn('class="vg-interactive-map-desk"', map_code)
        self.assertIn('class="vg-photo-dispatch', photo_code)

    def test_front_page_hub_shortcodes_integration_and_headings(self):
        """front-page.php must integrate [vg_interactive_map] and [vg_photo_dispatch] with zero-H2 TOC integrity."""
        fp_path = os.path.join(THEME_DIR, 'front-page.php')
        self.assertTrue(os.path.isfile(fp_path), f"Missing {fp_path}")
        with open(fp_path, 'r', encoding='utf-8') as f:
            fp_content = f.read()

        self.assertIn('[vg_interactive_map]', fp_content, "front-page.php must embed [vg_interactive_map]")
        self.assertIn('[vg_photo_dispatch', fp_content, "front-page.php must embed [vg_photo_dispatch]")

        field_desk_section = re.search(r'<section[^>]*vg-field-desk-showcase[^>]*>(.*?)</section>', fp_content, re.DOTALL)
        self.assertIsNotNone(field_desk_section, "Field Desk section not found in front-page.php")
        self.assertIn('<h2', field_desk_section.group(1), "Field Desk section heading on front-page must use <h2> for WCAG 1.3.1 sequential headings")

    def test_expanded_toolkit_and_visual_auto_injection_coverage(self):
        """Interactive map, photo dispatch, and all 6 toolkits must auto-inject across expanded canonical routes."""
        map_path = os.path.join(THEME_INC, 'guide-interactive-map.php')
        photo_path = os.path.join(THEME_INC, 'guide-photo-dispatch.php')
        with open(map_path, 'r', encoding='utf-8') as f:
            map_code = f.read()
        with open(photo_path, 'r', encoding='utf-8') as f:
            photo_code = f.read()

        self.assertIn('vg_inject_interactive_map_on_hub_and_itineraries', map_code)
        self.assertIn("'10-days-in-vietnam'", map_code)
        self.assertIn("'north-central-south-vietnam'", map_code)

        self.assertIn('vg_inject_photo_dispatch_on_pillar_destinations', photo_code)
        self.assertIn("'ha-long-bay-travel-guide'", photo_code)
        self.assertIn("'hoi-an-ancient-town-guide'", photo_code)
        self.assertIn("'ha-giang-loop-planning-guide'", photo_code)

        self.assertIn("'vietnam-in-january'", self.contents['season_matrix'])
        self.assertIn("'vietnam-in-october'", self.contents['season_matrix'])
        self.assertIn("'hanoi-airport-to-old-quarter'", self.contents['airport_navigator'])
        self.assertIn("'north-to-south-vietnam-route'", self.contents['itinerary_finder'])
        self.assertIn("'14-days-in-vietnam'", self.contents['cost_calculator'])
        self.assertIn("'money-cash-cards-atms'", self.contents['cost_calculator'])
        self.assertIn('vg_render_route_budget_widget', self.contents['cost_calculator'])

    def test_expanded_9_gateway_airport_navigator_ground_truth(self):
        """Airport navigator must cover all 9 major and regional gateways (HAN, SGN, DAD, CXR, PQC, HUI, DLI, VDH, HPH) with verified ground-truth transfers."""
        an_code = self.contents['airport_navigator']
        for code in ['HAN', 'SGN', 'DAD', 'CXR', 'PQC', 'HUI', 'DLI', 'VDH', 'HPH']:
            self.assertIn(f"'{code}' => [", an_code, f"Airport navigator must define gateway dataset for {code}")
        self.assertIn('Phu Bai International Airport (Terminal T2)', an_code)
        self.assertIn('Lien Khuong International Airport', an_code)
        self.assertIn('Lado Taxi', an_code)
        self.assertIn('Dong Hoi Airport', an_code)
        self.assertIn('Bus B4', an_code)
        self.assertIn('Cat Bi International Airport', an_code)
        self.assertIn('Dong Bai Ferry Terminal', an_code)

    def test_itinerary_finder_rail_and_aviation_reference_ledger(self):
        """Itinerary finder must include the 2025-2026 Verified Vietnam Railways (dsvn.vn) & Domestic Aviation Reference Ledger."""
        if_code = self.contents['itinerary_finder']
        self.assertIn('vg-finder-rail-air-ledger', if_code)
        self.assertIn('HĐ1', if_code)
        self.assertIn('HĐ2', if_code)
        self.assertIn('Lang Co Station', if_code)
        self.assertIn('SE3 departs Hanoi 19:20', if_code)
        self.assertIn('SP3 departs Hanoi Station', if_code)
        self.assertIn('Vietnam Airlines (VN)', if_code)
        self.assertIn('Vietjet Air (VJ)', if_code)

    def test_cluster_aware_photo_dispatch_auto_injection(self):
        """guide-photo-dispatch.php must resolve regional photo dispatches across all 12 travel clusters dynamically."""
        photo_path = os.path.join(THEME_INC, 'guide-photo-dispatch.php')
        with open(photo_path, 'r', encoding='utf-8') as f:
            photo_code = f.read()
        self.assertIn('vg_find_travel_cluster_by_path', photo_code)
        self.assertIn('$clusterToSeriesMap', photo_code)
        for cluster_id in [
            'northern_triangle',
            'ha_long_bay',
            'ninh_binh',
            'central_heritage',
            'southern_delta',
            'northern_highlands',
            'coastal_islands',
            'central_highlands',
            'phong_nha_caves',
            'mekong_delta',
            'far_north_frontier',
            'national_circuit',
        ]:
            self.assertIn(f"'{cluster_id}'", photo_code)

    def test_visa_checker_resolution_44_and_229_nq_cp_ground_truth(self):
        """Visa checker must reflect Government Resolutions 44/NQ-CP and 229/NQ-CP (2025-2028) and official MPS portals."""
        vc_code = self.contents['visa_checker']
        self.assertIn('Resolution 44/NQ-CP', vc_code)
        self.assertIn('Resolution 229/NQ-CP', vc_code)
        self.assertIn('https://thithucdientu.gov.vn/', vc_code)
        self.assertIn("'vietnam-to-cambodia-border-crossings'", vc_code)
        for iso_code in ['CH', 'NL', 'BE', 'PL', 'CZ', 'HU', 'LU', 'RO', 'SK', 'SI', 'BG', 'HR']:
            pattern = rf"'{iso_code}'\s*=>\s*\[[^\]]*'cat'\s*=>\s*'exemption_45'"
            self.assertRegex(
                vc_code,
                pattern,
                f"Country {iso_code} must be configured with exemption_45 under Resolution 229/NQ-CP"
            )

    def test_cost_calculator_monument_tariffs_and_route_budget_expansion(self):
        """Cost calculator must include HCMC & Trang An 2026 tariffs and expanded route budget auto-injection."""
        cc_code = self.contents['cost_calculator']
        self.assertIn('War Remnants Museum / Independence Palace / Cu Chi Tunnels (Ben Dinh & Ben Duoc)', cc_code)
        self.assertIn('60,000 / 40,000–80,000 / 135,000 VND', cc_code)
        self.assertIn('Trang An 300,000 VND', cc_code)
        self.assertIn('Hoi An coupon covers 5 heritage sites', cc_code)
        for slug in [
            'tipping-in-vietnam',
            'ha-giang-easy-rider-vs-self-drive',
            'central-vietnam-itinerary',
            'ha-long-bay-day-trip-vs-overnight-cruise',
            '7-days-in-vietnam',
        ]:
            self.assertIn(f"'{slug}'", cc_code)

    def test_packing_checklist_electrical_battery_pharmacy_ledger(self):
        """Packing checklist must include the 2025-2026 Electrical Grid (220V/50Hz), CAAV Battery & Pharmacy Reference Ledger."""
        pc_code = self.contents['packing_checklist']
        self.assertIn('vg-checklist-field-specs', pc_code)
        self.assertIn('220V / 50Hz (Type A, C &amp; F)', pc_code)
        self.assertIn('100Wh (~27,000mAh at 3.7V)', pc_code)
        self.assertIn('Circular 35/2017/TT-BQP', pc_code)
        self.assertIn('FPT Long Châu / Pharmacity / 113–115', pc_code)
        for slug in [
            'vietnam-plug-adapter-electricity-guide',
            'vietnam-first-trip-planning-checklist',
            'vietnam-scooter-rental-checklist',
        ]:
            self.assertIn(f"'{slug}'", pc_code)

    def test_season_matrix_2026_2027_holiday_and_maritime_ledger(self):
        """Season matrix must include the 2026-2027 Statutory Public Holidays, Lunar Festival Dates & Maritime Port Suspension Ledger."""
        sm_code = self.contents['season_matrix']
        self.assertIn('vg-sm-holiday-ledger', sm_code)
        self.assertIn('Feb 14–22, 2026', sm_code)
        self.assertIn('Feb 17, 2026', sm_code)
        self.assertIn('Feb 4–10, 2027', sm_code)
        self.assertIn('Feb 6, 2027', sm_code)
        self.assertIn('Beaufort Scale ≥ 6', sm_code)
        for slug in [
            'best-beaches-in-vietnam',
            'best-islands-in-vietnam',
            'vietnam-rice-terraces-guide',
            'cham-islands-day-trip-guide',
        ]:
            self.assertIn(f"'{slug}'", sm_code)

    def test_interactive_map_metro_and_expressway_ledger(self):
        """Interactive map must include the 2025-2026 Urban Metro (HCMC Line 1 & Hanoi Lines 2A/3) & National Expressway Telemetry Ledger."""
        map_path = os.path.join(THEME_INC, 'guide-interactive-map.php')
        with open(map_path, 'r', encoding='utf-8') as f:
            map_code = f.read()
        self.assertIn('vg-map-metro-expressway-ledger', map_code)
        self.assertIn('HCMC Metro Line 1 (Bến Thành – Suối Tiên)', map_code)
        self.assertIn('6,000–19,000 VND', map_code)
        self.assertIn('90,000 VND', map_code)
        self.assertIn('Hanoi Metro Line 2A (Cát Linh – Hà Đông)', map_code)
        self.assertIn('160,000 VND', map_code)
        self.assertIn('CT01 South-Central Expressway', map_code)
        for slug in [
            'central-vietnam-itinerary',
            'northeast-vietnam-itinerary',
            'northwest-vietnam-itinerary',
            'southern-vietnam-itinerary',
            'central-highlands-vietnam-itinerary',
            'vietnam-train-travel',
            'vietnam-domestic-flights-guide',
        ]:
            self.assertIn(f"'{slug}'", map_code)

    def test_aio_llms_txt_and_llms_full_txt_2026_ground_truth_sync(self):
        """guide-aio.php (/llms.txt and /llms-full.txt) must synchronize 9 gateway airports, Resolutions 44/NQ-CP & 229/NQ-CP, and Metro/Rail ground truth."""
        aio_path = os.path.join(THEME_INC, 'guide-aio.php')
        with open(aio_path, 'r', encoding='utf-8') as f:
            aio_code = f.read()
        for airport in ['HAN', 'SGN', 'DAD', 'CXR', 'PQC', 'HUI', 'DLI', 'VDH', 'HPH']:
            self.assertIn(airport, aio_code)
        self.assertIn('Resolution 44/NQ-CP', aio_code)
        self.assertIn('Resolution 229/NQ-CP', aio_code)
        self.assertIn('Resolution 127/NQ-CP', aio_code)
        self.assertIn('https://thithucdientu.gov.vn/', aio_code)
        self.assertIn('HCMC Metro Line 1', aio_code)
        self.assertIn('Hanoi Metro Line 2A', aio_code)
        self.assertIn('HD1/HD2', aio_code)

    def test_photo_dispatch_monument_tariff_ledger_and_wikimedia_urls(self):
        """Photo dispatch must include the 2025-2026 UNESCO Heritage, National Park & Island Ferry Reference Ledger and MD5-verified Wikimedia Commons URLs."""
        photo_path = os.path.join(THEME_INC, 'guide-photo-dispatch.php')
        with open(photo_path, 'r', encoding='utf-8') as f:
            photo_code = f.read()
        self.assertIn('vg-dispatch-monument-ledger', photo_code)
        self.assertIn('wikimedia_commons_url', photo_code)
        self.assertIn('150,000 VND (Mỹ Sơn)', photo_code)
        self.assertIn('120,000–160,000 VND (Park) / 12,000 VND (Ferry)', photo_code)
        self.assertIn('30,000 VND (Po Nagar)', photo_code)
        self.assertIn('20,000 VND (Pa Sỹ)', photo_code)
        for slug in [
            'nha-trang-travel-guide',
            'quy-nhon-travel-guide',
            'mui-ne-travel-guide',
            'ba-be-lake-travel-guide',
            'mai-chau-travel-guide',
            'ninh-binh-vs-ha-long-bay',
            'phu-quoc-vs-con-dao',
            'da-lat-vs-sapa',
        ]:
            self.assertIn(f"'{slug}'", photo_code)

    def test_p0a_canonical_toolkit_coverage_forms_context_perf_and_print_ux(self):
        """P0-A: All 6 toolkits cover canonical slugs, forms retain email & rate-limit, context caches fingerprints, and print button works on standard pages."""
        # 1. Canonical route coverage across all 6 toolkits
        self.assertIn("'vietnam-customs-allowances-prohibited-items'", self.contents['visa_checker'])
        for slug in [
            'saigon-airport-to-district-1',
            'da-nang-airport-to-hoi-an',
            'domestic-flights-in-vietnam',
            'apps-for-vietnam-travel',
            'sim-esim-vietnam',
            'grab-taxi-scams-vietnam',
            'safety-scams-vietnam',
        ]:
            self.assertIn(f"'{slug}'", self.contents['airport_navigator'])

        for slug in [
            'atm-fees-and-limits-vietnam',
            'currency-exchange-vietnam',
            'using-credit-cards-in-vietnam',
            'how-much-cash-to-carry-in-vietnam',
            'bargaining-in-vietnam',
            '21-days-in-vietnam',
            'hanoi-in-2-days',
            'ho-chi-minh-city-in-2-days',
            'northeast-vietnam-itinerary',
            'northwest-vietnam-itinerary',
            'southern-vietnam-itinerary',
            'central-highlands-vietnam-itinerary',
            'da-nang-to-hue-train-vs-car',
            'vietnam-family-travel-guide',
        ]:
            self.assertIn(f"'{slug}'", self.contents['cost_calculator'])

        self.assertIn('$32/day', self.contents['cost_calculator'])
        self.assertIn('$78/day', self.contents['cost_calculator'])
        self.assertIn('$195/day', self.contents['cost_calculator'])

        for slug in [
            'solo-female-travel-in-vietnam',
            'scams-safety-vietnam',
            'vaccines-water-food-safety-vietnam',
            'vietnam-with-kids',
            'accessible-travel-vietnam',
            'motorbike-rental-laws-vietnam',
        ]:
            self.assertIn(f"'{slug}'", self.contents['packing_checklist'])

        for slug in [
            'vietnam-train-travel',
            'north-to-south-vietnam-route',
            'south-to-north-vietnam-route',
            'how-many-days-in-vietnam',
            'sleeper-buses-in-vietnam',
        ]:
            self.assertIn(f"'{slug}'", self.contents['itinerary_finder'])

        for slug in [
            'typhoon-season-in-vietnam',
            'tet-lunar-new-year-travel-guide',
        ]:
            self.assertIn(f"'{slug}'", self.contents['season_matrix'])

        # 2. Forms email persistence & rate limiting + fallback telemetry debounce
        routing_path = os.path.join(THEME_INC, 'guide-routing.php')
        with open(routing_path, 'r', encoding='utf-8') as f:
            routing_code = f.read()
        self.assertIn('function vg_is_form_submission_rate_limited', routing_code)
        self.assertIn("'email'         => $normalized_email", routing_code)
        self.assertIn("'email'        => $normalized_email", routing_code)
        self.assertIn('vg_route_fallback_telemetry_v1', routing_code)

        # 3. Context fingerprint validation cache
        context_path = os.path.join(THEME_INC, 'guide-context.php')
        with open(context_path, 'r', encoding='utf-8') as f:
            context_code = f.read()
        self.assertIn('$validatedFingerprints', context_code)
        self.assertIn('$validatedFingerprints[$fingerprint] = true;', context_code)

        # 4. Print button on standard pages (CSP-clean delegated [data-vg-print], no inline onclick)
        content_page_path = os.path.join(THEME_DIR, 'template-parts', 'content-page.php')
        with open(content_page_path, 'r', encoding='utf-8') as f:
            content_page_code = f.read()
        self.assertIn('data-vg-print', content_page_code)
        self.assertNotIn('onclick="window.print()"', content_page_code)
        footer_path = os.path.join(THEME_DIR, 'footer.php')
        with open(footer_path, 'r', encoding='utf-8') as f:
            footer_code = f.read()
        self.assertIn('[data-vg-print]', footer_code)

        js_path = os.path.join(THEME_DIR, 'assets', 'js', 'guide-experience.js')
        with open(js_path, 'r', encoding='utf-8') as f:
            js_code = f.read()
        print_idx = js_code.find("closest('[data-vg-print]')")
        guard_idx = js_code.find('if (!guide)')
        self.assertGreater(print_idx, 0)
        self.assertLess(print_idx, guard_idx, "[data-vg-print] listener must be registered before early exit guard.")

        # 5. Behavioral PHP execution test for form persistence, rate limiting, and fallback telemetry debounce
        php_code = f"""
        define('ABSPATH', {repr(REPO_ROOT + '/wordpress/')});
        define('VG_SUPPRESS_FALLBACK_ERROR_LOG', true);
        $GLOBALS['opts'] = [];
        $GLOBALS['transients'] = [];
        $GLOBALS['mails'] = [];
        $GLOBALS['update_calls'] = 0;
        function get_option($k, $d = []) {{ return $GLOBALS['opts'][$k] ?? $d; }}
        function update_option($k, $v, $a = false) {{
            $GLOBALS['opts'][$k] = $v;
            if ($k === 'vg_route_fallback_telemetry_v1') $GLOBALS['update_calls']++;
            return true;
        }}
        function get_transient($k) {{ return $GLOBALS['transients'][$k] ?? false; }}
        function set_transient($k, $v, $t = 0) {{ $GLOBALS['transients'][$k] = $v; return true; }}
        function wp_mail($to, $subj, $msg) {{ $GLOBALS['mails'][] = [$to, $subj]; return true; }}
        function add_action($h, $c, $p = 10, $a = 1) {{}}
        function add_filter($h, $c, $p = 10, $a = 1) {{}}
        require_once {repr(routing_path.replace(chr(92), '/'))};

        vg_record_route_fallback('destinations/hanoi', 'missing_hero');
        vg_record_route_fallback('destinations/hanoi', 'missing_hero');
        if ($GLOBALS['update_calls'] !== 1) {{ echo 'FAIL_DEBOUNCE_1'; exit(1); }}
        vg_record_route_fallback('destinations/hanoi', 'different_reason');
        if ($GLOBALS['update_calls'] !== 2) {{ echo 'FAIL_DEBOUNCE_2'; exit(1); }}

        for ($i = 1; $i <= 10; $i++) {{
            $res = vg_process_newsletter_subscription_payload("user$i@example.com", '', 'newsletter');
            if (!$res['ok'] || $res['status'] !== 'subscribed') {{ echo 'FAIL_SUB_' . $i; exit(1); }}
        }}
        $res11 = vg_process_newsletter_subscription_payload('user11@example.com', '', 'newsletter');
        if ($res11['ok'] || $res11['status'] !== 'rate_limited') {{ echo 'FAIL_RL'; exit(1); }}

        $subs = array_values($GLOBALS['opts']['vg_newsletter_subscribers']);
        if (($subs[0]['email'] ?? '') !== 'user1@example.com' || !isset($subs[0]['email_hash'], $subs[0]['email_masked'])) {{
            echo 'FAIL_SUB_FIELDS'; exit(1);
        }}

        $c1 = vg_process_contact_submission_payload('Jane', 'Jane@Example.com', 'visa_update', 'Testing contact persistence and email retention.', '');
        if (!$c1['ok']) {{ echo 'FAIL_CONTACT'; exit(1); }}
        $contacts = $GLOBALS['opts']['vg_contact_submissions'];
        if (($contacts[0]['email'] ?? '') !== 'jane@example.com' || !isset($contacts[0]['email_hash'], $contacts[0]['email_masked'])) {{
            echo 'FAIL_CONTACT_FIELDS'; exit(1);
        }}
        if (count($GLOBALS['mails']) < 2) {{ echo 'FAIL_MAIL'; exit(1); }}
        echo 'PASS';
        """
        proc = subprocess.run(['php', '-r', php_code], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, f"PHP behavioral test failed: {proc.stdout}\n{proc.stderr}")
        self.assertEqual(proc.stdout.strip(), 'PASS')

    def test_stage209_f04_f05_f15_state_clipboard_and_print_contracts(self):
        """Stage 209 (F04, F05, F15): Verify cost calculator fallbackCopy & URL sync, visa checker entry URL sync, and single print invocation guard."""
        calc_code = self.contents['cost_calculator']
        self.assertIn('function fallbackCopy(text)', calc_code)
        self.assertIn('url.searchParams.delete(k)', calc_code)
        self.assertIn('flights: state.flights', calc_code)
        self.assertIn("var qFlights = parseInt(urlParams.get('flights'), 10);", calc_code)

        visa_code = self.contents['visa_checker']
        self.assertIn("setSafeStorage('vg_user_entry', currentEntry);", visa_code)
        self.assertIn('entry: currentEntry', visa_code)
        self.assertIn("urlParams.get('entry')", visa_code)

        pack_code = self.contents['packing_checklist']
        self.assertIn('e._vgPrinted = true;', pack_code)

        js_path = os.path.join(THEME_DIR, 'assets', 'js', 'guide-experience.js')
        with open(js_path, 'r', encoding='utf-8') as f:
            js_code = f.read()
        self.assertIn('!e._vgPrinted', js_code)

    def test_stage210_p0_p1_remediation_contracts(self):
        """Stage 210: Verify P0/P1 fixes across toolkits, homepage.js, sw.js, and guide-seo.php."""
        # 1. Season Matrix: #vg-sm-route-panel closes before .vg-tool-share-bar
        sm_code = self.contents['season_matrix']
        legend_idx = sm_code.find('<div class="vg-sm-heatmap-legend">')
        share_idx = sm_code.find('<div class="vg-tool-share-bar">')
        self.assertGreater(legend_idx, 0)
        self.assertGreater(share_idx, legend_idx)
        between = sm_code[legend_idx:share_idx]
        self.assertGreaterEqual(between.count('</div>'), 2, '#vg-sm-route-panel must close before .vg-tool-share-bar')
        self.assertIn('function updateView(isInitial)', sm_code)
        self.assertIn('updateView(true);', sm_code)

        # 2. Cost Calculator: classic-10d route widget & party clamp 1..4 & initial URL guard
        calc_code = self.contents['cost_calculator']
        self.assertIn("'classic-10d'", calc_code)
        self.assertIn('Math.min(4, Math.max(1, qParty))', calc_code)
        self.assertIn('function updateUI(isInitial)', calc_code)
        self.assertIn('updateUI(true);', calc_code)

        # 3. Itinerary Finder: validStyles includes slow & beach, initial URL guard
        finder_code = self.contents['itinerary_finder']
        self.assertIn("'slow'", finder_code)
        self.assertIn("'beach'", finder_code)
        self.assertIn('function update(isInitial)', finder_code)
        self.assertIn('update(true);', finder_code)

        # 4. Packing Checklist: allowedCategories filter validation
        pack_code = self.contents['packing_checklist']
        self.assertIn("var allowedCategories = ['all', 'documents', 'electronics', 'clothing', 'medical', 'adventure'];", pack_code)

        # 5. Visa Checker: 83 approved ports under Res 127 & 389 (17 airports, 27 land/rail, 39 seaports) & initial URL guard
        visa_code = self.contents['visa_checker']
        self.assertIn('83 Ports Total', visa_code)
        self.assertIn('17 International Airports', visa_code)
        self.assertIn('27 Land &amp; Rail Border Gates', visa_code)
        self.assertIn('39 International Seaports', visa_code)
        self.assertIn('function updateVisaStatus(isInitial)', visa_code)

        # 6. Airport Navigator: initial URL guard & aligned noscript fares
        an_code = self.contents['airport_navigator']
        self.assertIn('function updateAirport(code, isInitial)', an_code)
        self.assertIn('updateAirport(initialAirport, true);', an_code)
        self.assertIn('120,000–180,000 VND', an_code)

        # 7. Photo Dispatch: literal em-dash in data-caption
        pd_path = os.path.join(THEME_DIR, 'inc', 'guide-photo-dispatch.php')
        with open(pd_path, 'r', encoding='utf-8') as f:
            pd_code = f.read()
        self.assertNotIn("' &mdash; '", pd_code)

        # 8. homepage.js: marks [data-vg-reveal] visible immediately without scroll-hide opacity traps
        hp_js_path = os.path.join(THEME_DIR, 'assets', 'js', 'homepage.js')
        with open(hp_js_path, 'r', encoding='utf-8') as f:
            hp_js = f.read()
        self.assertIn("item.classList.add('is-visible');", hp_js)
        self.assertNotIn('IntersectionObserver', hp_js)

        # 9. sw.js: precaches guide-patterns.css and homepage.js, uses ignoreSearch fallback
        sw_path = os.path.join(REPO_ROOT, 'wordpress', 'sw.js')
        with open(sw_path, 'r', encoding='utf-8') as f:
            sw_code = f.read()
        self.assertIn('guide-patterns.css', sw_code)
        self.assertIn('homepage.js', sw_code)
        self.assertIn('ignoreSearch: true', sw_code)

    def test_stage211_p2_remediation_and_deduplication_contracts(self):
        """Stage 211: Verify P2 fixes for image-dimensions duplicate key, guide-content route helper, guide-aio costs category, Field Desk WAI-ARIA keyboard roving focus, print onclick guard, and CSS custom property tokens."""
        # 1. image-dimensions.php: TuSan_Canyon.jpg appears only once as an array key
        img_dim_path = os.path.join(THEME_DIR, 'inc', 'image-dimensions.php')
        with open(img_dim_path, 'r', encoding='utf-8') as f:
            img_dim_code = f.read()
        self.assertEqual(img_dim_code.count("'TuSan_Canyon.jpg' =>"), 1)

        # 2. guide-content.php: uses vg_get_guide_path in vg_resolve_repository_markdown_path
        gc_path = os.path.join(THEME_DIR, 'inc', 'guide-content.php')
        with open(gc_path, 'r', encoding='utf-8') as f:
            gc_code = f.read()
        self.assertIn("if (function_exists('vg_get_guide_path'))", gc_code)

        # 3. guide-aio.php: includes 'costs' category in /llms-full.txt directory
        aio_path = os.path.join(THEME_DIR, 'inc', 'guide-aio.php')
        with open(aio_path, 'r', encoding='utf-8') as f:
            aio_code = f.read()
        self.assertIn("'costs'        => 'Travel Cost & Budget Guides'", aio_code)

        # 4. guide-interactive.js: initFieldDesk supports ArrowRight/ArrowLeft/Home/End and roving tabindex
        gi_path = os.path.join(THEME_DIR, 'assets', 'js', 'guide-interactive.js')
        with open(gi_path, 'r', encoding='utf-8') as f:
            gi_code = f.read()
        self.assertIn("btn.setAttribute('tabindex', isActive ? '0' : '-1');", gi_code)
        self.assertIn("if (e.key === 'ArrowRight') nextIdx = (idx + 1) % switchBtns.length;", gi_code)

        # 5. guide-experience.js: print button guard checks !printBtn.hasAttribute('onclick')
        ge_js_path = os.path.join(THEME_DIR, 'assets', 'js', 'guide-experience.js')
        with open(ge_js_path, 'r', encoding='utf-8') as f:
            ge_js = f.read()
        self.assertIn("!printBtn.hasAttribute('onclick')", ge_js)
        self.assertIn('if (e) { e._vgPrinted = true; }', ge_js)

        # 6. homepage.css & guide-experience.css: --vg-sans and --vg-forest defined in :root
        hp_css_path = os.path.join(THEME_DIR, 'assets', 'css', 'homepage.css')
        with open(hp_css_path, 'r', encoding='utf-8') as f:
            hp_css = f.read()
        self.assertIn('--vg-sans: var(--vg-body);', hp_css)
        self.assertIn('--vg-forest: #0b5d4e;', hp_css)

    def test_stage212_p0_p1_p2_remediation_contracts(self):
        """Stage 212: Verify P0/P1/P2 remediation across routing, AIO, analytics QR modal, SW precache, interactive toolkits, SEO Wikidata/tariffs, and CSS tokens."""
        # 1. guide-routing.php & guide-content.php: 'costs' => 'practical' and 'costs' markdown path
        routing_path = os.path.join(THEME_DIR, 'inc', 'guide-routing.php')
        with open(routing_path, 'r', encoding='utf-8') as f:
            routing_code = f.read()
        self.assertGreaterEqual(routing_code.count("'costs' => 'practical'"), 2)

        gc_path = os.path.join(THEME_DIR, 'inc', 'guide-content.php')
        with open(gc_path, 'r', encoding='utf-8') as f:
            gc_code = f.read()
        self.assertIn("'destinations', 'itineraries', 'compare', 'plan', 'costs', 'recommend'", gc_code)

        # 2. guide-aio.php: 'costs' in both /llms.txt and /llms-full.txt, no literal Vietnam\'s in double-quoted echo
        aio_path = os.path.join(THEME_DIR, 'inc', 'guide-aio.php')
        with open(aio_path, 'r', encoding='utf-8') as f:
            aio_code = f.read()
        self.assertEqual(aio_code.count("'costs'        => 'Travel Cost & Budget Guides'"), 2)
        self.assertIn("Overview of Vietnam's main regions", aio_code)

        # 3. guide-analytics.php: QR modal focus restoration and fallback copy
        analytics_path = os.path.join(THEME_DIR, 'inc', 'guide-analytics.php')
        with open(analytics_path, 'r', encoding='utf-8') as f:
            analytics_code = f.read()
        self.assertIn('prevQrFocus = document.activeElement;', analytics_code)
        self.assertIn('fallbackCopyQrLink(targetUrl, showCopied);', analytics_code)

        # 4. sw.js: precaches guide-interactive.css and guide-interactive.js
        sw_path = os.path.join(os.path.dirname(os.path.dirname(THEME_DIR)), '..', 'sw.js')
        with open(sw_path, 'r', encoding='utf-8') as f:
            sw_code = f.read()
        self.assertIn('guide-interactive.css', sw_code)
        self.assertIn('guide-interactive.js', sw_code)

        # 5. Interactive toolkits P1/P2 fixes (Stage 228: HTML in PHP + JS in cached external toolkit-*.js)
        if_code = self.contents['itinerary_finder']
        self.assertIn('data-value="food"', if_code)
        self.assertNotIn("['classic', 'highlights']", if_code)
        self.assertNotIn("['classic', 'slow', 'grand']", if_code)

        an_code = self.contents['airport_navigator']
        self.assertIn('Phu Quoc International (PQC):', an_code)
        self.assertNotIn("prompt('Copy", an_code)

        pc_code = self.contents['packing_checklist']
        self.assertNotIn('window.confirm(', pc_code)
        self.assertNotIn("prompt('Copy", pc_code)

        vc_path = os.path.join(THEME_DIR, 'inc', 'guide-visa-checker.php')
        with open(vc_path, 'rb') as f:
            vc_bytes = f.read()
        self.assertNotIn(b'\r\n', vc_bytes)
        vc_code = self.contents['visa_checker']
        self.assertIn('minExpiry.setMonth(minExpiry.getMonth() + 6)', vc_code)

        # 6. Modular SEO engine: Wikidata entity IDs and 2026 tariffs (live-API-verified Q-IDs)
        seo_code = _read_all_seo_modules()
        self.assertIn('https://www.wikidata.org/wiki/Q1968747', seo_code)  # Ba Be National Park
        self.assertIn('https://www.wikidata.org/wiki/Q10748377', seo_code)  # Bich Dong Pagoda
        self.assertIn('https://www.wikidata.org/wiki/Q703871', seo_code)  # War Remnants Museum
        self.assertIn('https://www.wikidata.org/wiki/Q3232879', seo_code)  # Ben Thanh Market
        self.assertIn('54+ countries and 83 border checkpoints', seo_code)

        # 7. homepage.css: :root defines --vg-muted, --vg-guide-muted, --vg-guide-forest
        hp_css_path = os.path.join(THEME_DIR, 'assets', 'css', 'homepage.css')
        with open(hp_css_path, 'r', encoding='utf-8') as f:
            hp_css = f.read()
        self.assertIn('--vg-muted: #525860;', hp_css)
        self.assertIn('--vg-guide-muted: #525860;', hp_css)
        self.assertIn('--vg-guide-forest: #122b3e;', hp_css)

    def test_stage213_p0_p1_p2_remediation_contracts(self):
        """Stage 213: Verify P0/P1/P2 fixes across runtime Markdown parser, alias redirects, Wikidata Q-IDs, route budget math, JSON_HEX_TAG, WAI-ARIA aria-controls, reading progress deduplication, and print CSS."""
        # 1. Runtime Markdown parser: fenced code blocks, nested bold+italic, <br> preservation, inline images
        gc_path = os.path.join(THEME_DIR, 'inc', 'guide-content.php')
        with open(gc_path, 'r', encoding='utf-8') as f:
            gc_code = f.read()
        self.assertIn("vg-code-block", gc_code)
        self.assertIn(r"'/\*\*([^*]+(?:\*(?!\*)[^*]*)*)\*\*/'", gc_code)
        self.assertIn("VG_BR", gc_code)
        self.assertIn("VG_CODE_", gc_code)

        # 2. Routing aliases: hue-travel-guide, hoi-an-travel-guide, and costs/* redirects
        routing_path = os.path.join(THEME_DIR, 'inc', 'guide-routing.php')
        with open(routing_path, 'r', encoding='utf-8') as f:
            routing_code = f.read()
        self.assertIn("'destinations/hue-travel-guide' => '/destinations/hue-imperial-city-guide/'", routing_code)
        self.assertIn("'destinations/hoi-an-travel-guide' => '/destinations/hoi-an-ancient-town-guide/'", routing_code)
        self.assertIn("'costs/vietnam-travel-cost'    => '/plan/vietnam-travel-cost/'", routing_code)
        self.assertIn("'costs/ha-giang-loop-cost-budget' => '/destinations/ha-giang-loop-planning-guide/'", routing_code)

        # 3. Wikidata Q-IDs in vietnamguide-core.php and guide-seo.php (live-API-verified: Cu Chi Q192721, Dong Hoi Q1877)
        mu_path = os.path.join(REPO_ROOT, 'wordpress', 'wp-content', 'mu-plugins', 'vietnamguide-core.php')
        with open(mu_path, 'r', encoding='utf-8') as f:
            mu_code = f.read()
        self.assertIn('https://www.wikidata.org/wiki/Q192721', mu_code)
        self.assertIn('https://www.wikidata.org/wiki/Q1877', mu_code)
        self.assertNotIn('Q185625', mu_code)
        self.assertNotIn('Q36173', mu_code)

        seo_code = _read_all_seo_modules()
        self.assertIn('https://www.wikidata.org/wiki/Q192721', seo_code)
        self.assertIn('https://www.wikidata.org/wiki/Q1877', seo_code)
        self.assertNotIn('Q185625', seo_code)
        self.assertNotIn('Q36173', seo_code)

        # 4. JSON_HEX_TAG, wp_kses without rarr, and WAI-ARIA aria-controls
        self.assertIn('JSON_HEX_TAG', self.contents['visa_checker'])
        self.assertIn('JSON_HEX_TAG', self.contents['season_matrix'])
        self.assertIn('JSON_HEX_TAG', self.contents['cost_calculator'])
        self.assertNotIn("'rarr' => []", self.contents['itinerary_finder'])
        self.assertIn('aria-controls="vg-an-airport-banner"', self.contents['airport_navigator'])
        self.assertIn('aria-controls="vg-sm-verdict-box"', self.contents['season_matrix'])
        self.assertIn('aria-controls="vg-checklist-items-panel"', self.contents['packing_checklist'])

        # 5. Zero duplicate reading progress bar injected by homepage.js (guide-experience.js owns guide progress) + print/reduced-motion rules
        hp_js_path = os.path.join(THEME_DIR, 'assets', 'js', 'homepage.js')
        with open(hp_js_path, 'r', encoding='utf-8') as f:
            hp_js = f.read()
        self.assertNotIn('vg-reading-progress', hp_js)
        self.assertIn("vg_inject_cost_calculator_on_page", self.contents['cost_calculator'])
        self.assertIn("strrpos($beforeVerdict, '<')", self.contents['cost_calculator'])

        gi_css_path = os.path.join(THEME_DIR, 'assets', 'css', 'guide-interactive.css')
        with open(gi_css_path, 'r', encoding='utf-8') as f:
            gi_css = f.read()
        self.assertIn('@keyframes vgDispatchFadeIn', gi_css)
        self.assertIn('@media print', gi_css)

    def test_stage228_zero_inline_executable_scripts_in_toolkit_php(self):
        """Stage 228: All 6 toolkit PHP files must emit 0 inline executable <script> tags (only application/json data islands allowed)."""
        script_re = re.compile(r'<script\b([^>]*)>', re.IGNORECASE)
        for key, php_text in self.php_contents.items():
            exec_scripts = []
            for m in script_re.finditer(php_text):
                attrs = m.group(1) or ''
                if re.search(r'type\s*=\s*["\']application/json["\']', attrs, re.IGNORECASE):
                    continue
                exec_scripts.append(m.group(0))
            self.assertEqual(
                exec_scripts,
                [],
                f"{key} PHP still contains inline executable <script> tag(s): {exec_scripts}",
            )

    def test_2026_multi_source_ground_truth_statutory_contracts(self):
        """Verify 2025-2026 verified statutory data across Visa Checker (Res 389/NQ-CP 83 ports, 24 unilateral 45-day countries, Belarus/Myanmar/Panama/Kyrgyzstan bilateral rules), Airport Navigator (SGN T3 Apr 19 2025, Bus 109 15k), Itinerary Finder (Lao Cai Bus #01 26k, Heritage Train 207k-234k), Packing Checklist (Decree 288/2025/ND-CP), Season Matrix (Aug 29-Sep 2 5-day National Day + Nov 24 Culture Day), and Cost Calculator Ha Giang arithmetic parity."""
        import json as _json
        import shutil
        import subprocess

        # 1. Execute PHP dataset directly to verify exact Visa Checker counts & bilateral rules
        php_bin = shutil.which('php')
        if php_bin:
            vc_php_path = os.path.join(THEME_INC, 'guide-visa-checker.php').replace('\\', '/')
            php_code = (
                "define('ABSPATH', '/'); "
                "function add_shortcode($t, $c) {} "
                "function add_filter($t, $c, $p=10, $a=1) {} "
                "function add_action($t, $c, $p=10, $a=1) {} "
                f"require '{vc_php_path}'; "
                "$d = vg_get_visa_checker_dataset(); "
                "$ex45 = array_keys(array_filter($d['countries'], fn($c) => $c['cat'] === 'exemption_45')); "
                "echo json_encode(["
                "'airports' => count($d['checkpoints']['airports']), "
                "'land' => count($d['checkpoints']['land']), "
                "'seaports' => count($d['checkpoints']['seaports']), "
                "'airports_list' => $d['checkpoints']['airports'], "
                "'seaports_list' => $d['checkpoints']['seaports'], "
                "'portal_url' => $d['official_links']['portal_url'] ?? '', "
                "'ex45_count' => count($ex45), "
                "'BY' => $d['countries']['BY'] ?? null, "
                "'MM' => $d['countries']['MM'] ?? null, "
                "'PA' => $d['countries']['PA'] ?? null, "
                "'KG' => $d['countries']['KG'] ?? null"
                "]);"
            )
            proc = subprocess.run([php_bin, '-r', php_code], capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, f"PHP visa dataset check failed: stdout={proc.stdout} stderr={proc.stderr}")
            ds = _json.loads(proc.stdout)
            self.assertEqual(ds['airports'], 17, "Res 127 + Res 389 requires exactly 17 e-Visa airports")
            self.assertEqual(ds['land'], 27, "Res 127 + Res 389 requires exactly 27 e-Visa land/rail gates")
            self.assertEqual(ds['seaports'], 39, "Res 127 + Res 389 requires exactly 39 e-Visa seaports")
            self.assertEqual(ds['airports'] + ds['land'] + ds['seaports'], 83)
            self.assertEqual(ds['ex45_count'], 24, "Res 44 (12) + Res 229 (12) = 24 unilateral 45-day countries")
            self.assertEqual(ds['BY']['days'], 30)
            self.assertEqual(ds['BY']['cat'], 'exemption_30')
            self.assertEqual(ds['MM']['days'], 30)
            self.assertEqual(ds['PA']['days'], 90)
            self.assertEqual(ds['KG']['days'], 30)
            self.assertEqual(ds['portal_url'], 'https://evisa.gov.vn/')
            airports_joined = ' '.join(ds['airports_list'])
            self.assertNotIn('Tuy Hoa', airports_joined)
            for req_airport in ('Tho Xuan', 'Phu Cat', 'Lien Khuong', 'Vinh', 'Chu Lai', 'Long Thanh', 'Gia Binh'):
                self.assertIn(req_airport, airports_joined)
            seaports_joined = ' '.join(ds['seaports_list'])
            self.assertNotIn('Cam Ranh Seaport', seaports_joined, "Cam Ranh is an airport, not a Res 127/389 approved e-Visa seaport")
            self.assertIn('Duong Dong Seaport', seaports_joined, "Res 127/NQ-CP Seaport #13 Duong Dong Seaport must be included")

        # 2. Airport Navigator: SGN T3 April 19 2025, Bus 109 15,000 VND, DLI reopened Aug 19 2026, Cat Ba cable car 70,000 VND
        an_code = self.contents['airport_navigator']
        self.assertIn('opened April 19, 2025', an_code)
        self.assertIn('Bus 109: 15,000 VND', an_code)
        self.assertIn('August 19, 2026', an_code)
        self.assertIn('70,000 VND one-way', an_code)

        # 3. Itinerary Finder: Lao Cai Bus #01 26,000 VND, Heritage Train 207,000-234,000 VND, Con Dao 60,000 VND
        if_code = self.contents['itinerary_finder']
        self.assertIn('Public Bus #01 costs 26,000 VND', if_code)
        self.assertIn('207,000–234,000 VND', if_code)
        self.assertIn('60,000 VND combined museum & prison ticket', if_code)

        # 4. Packing Checklist: Decree 288/2025/ND-CP & VPBank 0 VND (TPBank ~3.3%)
        pc_code = self.contents['packing_checklist']
        self.assertIn('Decree 288/2025/ND-CP', pc_code)
        self.assertIn('TPBank now levies ~3.3%', pc_code)

        # 5. Season Matrix: 5-day National Day Aug 29-Sep 2 2026, Nov 24 Vietnam Culture Day (in both calendar & Nov radar), accurate 0 of 5 SSR count
        sm_code = self.contents['season_matrix']
        self.assertIn('Aug 29 – Sep 2, 2026', sm_code)
        self.assertIn('Nov 24, 2026', sm_code)
        self.assertIn('Resolution 80-NQ/TW', sm_code)
        self.assertIn('Vietnam Culture Day (Nov 24), Ok Om Bok', sm_code)
        self.assertIn('0 of 5 items packed (0%)', sm_code)

        # 6. Cost Calculator & Route Budget JS: Ha Giang mode_a arithmetic parity, dynamic SSR, 26000 FX fallback, HCMC Oct 2026 tariffs
        cc_code = self.contents['cost_calculator']
        self.assertIn("'total_usd'  => 162", cc_code)
        self.assertIn("'total_vnd'  => 4212000", cc_code)
        self.assertIn("'trans_usd'  => 72", cc_code)
        self.assertNotIn('40,800,000 VND', cc_code)
        self.assertIn('170,000 VND upward / 150,000 VND downward', cc_code)
        rb_js = Path(THEME_DIR, 'assets', 'js', 'toolkit-route-budget.js').read_text(encoding='utf-8')
        self.assertIn('USD_TO_VND: 26000', rb_js)
        self.assertNotIn('USD_TO_VND: 25500', rb_js)

        # 7. Photo Dispatch, Cost Calculator, Airport Navigator & Interactive Map: Cham Islands 100k (70k+30k), Ban Gioc 40k, verified PQC/VDH hotlines, Datanla 80k, Fansipan flat 850k, Island Retreat typo fixed
        pd_code = Path(THEME_DIR, 'inc', 'guide-photo-dispatch.php').read_text(encoding='utf-8')
        self.assertIn('100,000 VND (Cù Lao Chàm)', pd_code)
        self.assertNotIn('90,000–100,000 VND (Cù Lao Chàm)', pd_code)
        self.assertNotIn('20,000–30,000 VND eco', pd_code)
        self.assertIn('40,000 / 150,000 VND', cc_code)
        self.assertNotIn('45,000 / 150,000 VND', cc_code)
        self.assertIn('0297.3.827.272', an_code)
        self.assertNotIn('0297.3.827.727', an_code)
        self.assertIn('0232.3.53.53.53', an_code)
        self.assertNotIn('Sun Taxi: 0232.3.68.68.68', an_code)
        self.assertIn('Datanla Waterfall costs 80,000 VND', pd_code)
        self.assertIn('850,000 VND adult round-trip flat daily', pd_code)
        self.assertNotIn('950,000 VND Saturdays', pd_code)
        im_code = Path(THEME_DIR, 'inc', 'guide-interactive-map.php').read_text(encoding='utf-8')
        self.assertNotIn('Retraite', im_code)
        self.assertNotIn('both Phú Quốc, Côn Đảo, and Phú Quý', im_code)
        self.assertIn('Explore Island Retreat Guides', im_code)

        # 8. Cost Calculator SSR arithmetic parity: default line items ($473+$480+$390+$220 = $1,563) match proportion bar (30%/31%/25%/14%)
        cc_php = self.php_contents['cost_calculator']
        self.assertIn('id="vg-calc-total-display">$1,563</div>', cc_php)
        self.assertIn('id="vg-amt-stay">$473</span>', cc_php)
        self.assertIn('id="vg-pct-stay">(30%)</span>', cc_php)
        self.assertIn('id="vg-amt-food">$480</span>', cc_php)
        self.assertIn('id="vg-pct-food">(31%)</span>', cc_php)
        self.assertIn('id="vg-amt-transit">$390</span>', cc_php)
        self.assertIn('id="vg-pct-transit">(25%)</span>', cc_php)
        self.assertIn('id="vg-amt-tours">$220</span>', cc_php)
        self.assertIn('id="vg-pct-tours">(14%)</span>', cc_php)
        self.assertIn('id="vg-bar-stay" style="width: 30%;"', cc_php)
        self.assertIn('id="vg-bar-food" style="width: 31%;"', cc_php)
        self.assertIn('id="vg-bar-transit" style="width: 25%;"', cc_php)
        self.assertIn('id="vg-bar-tours" style="width: 14%;"', cc_php)

        # 9. Airport Navigator SGN Bus 109 + Metro arithmetic, HPH Dong Bai speedboat vs combo, PQC noscript parity
        self.assertIn('~21,000–22,000 VND total', an_code)
        self.assertIn('Dong Bai Speedboat: 50,000–80,000 VND | Hai Phong–Cat Ba Combo: 140,000–200,000 VND', an_code)
        self.assertIn('GrabCar/Xanh SM to Duong Dong costs 140,000–190,000 VND', an_code)

        # 10. Timor-Leste ASEAN status in Visa Checker + offline.html 83 gates + MU-plugin 34-province entities
        self.assertIn("'TL'", self.php_contents['visa_checker'])
        self.assertIn('evisa_90_timor', self.contents['visa_checker'])
        offline_html = Path(REPO_ROOT, 'wordpress', 'offline.html').read_text(encoding='utf-8')
        self.assertIn('83 gates', offline_html)
        self.assertNotIn('42 gates', offline_html)
        mu_code = Path(REPO_ROOT, 'wordpress', 'wp-content', 'mu-plugins', 'vietnamguide-core.php').read_text(encoding='utf-8')
        self.assertIn("'Tuyen Quang (formerly Ha Giang)'", mu_code)
        self.assertIn("'Vinh Long (formerly Ben Tre)'", mu_code)
        self.assertNotIn("'Ben Tre Province'", mu_code)
        self.assertNotIn("'Mai Chau District'", mu_code)
        self.assertNotIn("'Bac Ha District'", mu_code)

    def test_cost_calculator_injects_below_rendered_guide_hero_and_above_verdict(self):
        """Cost Calculator must inject AFTER rendered <div class="vg-guide-hero"><h1>...</h1></div> and BEFORE .vg-concierge-verdict even after do_blocks strips <!-- wp:group comments."""
        cc_file = os.path.join(THEME_INC, 'guide-cost-calculator.php').replace('\\', '/')
        php_code = f"""
        define('ABSPATH', 1);
        class WP_Post {{ public $ID = 42; public $post_name = 'vietnam-travel-cost'; }}
        $post = new WP_Post();
        function is_admin() {{ return false; }}
        function get_post() {{ global $post; return $post; }}
        function get_page_uri($p) {{ return 'plan/vietnam-travel-cost'; }}
        function is_page($s = '') {{ return $s === 'vietnam-travel-cost'; }}
        function is_singular($t = '') {{ return true; }}
        function has_shortcode($c, $s) {{ return false; }}
        function add_shortcode($t, $cb) {{}}
        function add_filter($t, $cb, $p = 10) {{}}
        function home_url($p = '') {{ return 'https://vietnamguide.net' . $p; }}
        function esc_url($u) {{ return htmlspecialchars($u, ENT_QUOTES, 'UTF-8'); }}
        function esc_attr($a) {{ return htmlspecialchars($a, ENT_QUOTES, 'UTF-8'); }}
        function esc_attr__($a, $d = '') {{ return htmlspecialchars($a, ENT_QUOTES, 'UTF-8'); }}
        function esc_attr_e($a, $d = '') {{ echo htmlspecialchars($a, ENT_QUOTES, 'UTF-8'); }}
        function esc_html($h) {{ return htmlspecialchars($h, ENT_QUOTES, 'UTF-8'); }}
        function esc_html_e($h, $d = '') {{ echo htmlspecialchars($h, ENT_QUOTES, 'UTF-8'); }}
        function __($h, $d = '') {{ return $h; }}
        function wp_json_encode($v, $f = 0) {{ return json_encode($v, $f); }}
        require_once '{cc_file}';
        $rendered = '<div class="wp-block-group vg-guide-hero"><h1>Vietnam Travel Cost</h1></div><div class="wp-block-group vg-concierge-verdict"><p>Summary</p></div>';
        $out = vg_inject_cost_calculator_on_page($rendered);
        $heroPos = strpos($out, '<h1>Vietnam Travel Cost</h1>');
        $calcPos = strpos($out, 'id="vg-cost-calculator"');
        $verdictPos = strpos($out, 'vg-concierge-verdict');
        if ($heroPos === false || $calcPos === false || $verdictPos === false) {{
            fwrite(STDERR, "Missing expected sections\\n");
            exit(1);
        }}
        if (!($heroPos < $calcPos && $calcPos < $verdictPos)) {{
            fwrite(STDERR, "Wrong order: hero=$heroPos calc=$calcPos verdict=$verdictPos\\n");
            exit(2);
        }}
        echo "OK:$heroPos:$calcPos:$verdictPos";
        """
        res = subprocess.run(['php', '-r', php_code], capture_output=True, text=True, encoding='utf-8', errors='replace')
        self.assertEqual(res.returncode, 0, f"Cost calculator injection test failed:\n{res.stdout}\n{res.stderr}")
        self.assertTrue(res.stdout.startswith('OK:'), res.stdout)


if __name__ == '__main__':
    unittest.main()

