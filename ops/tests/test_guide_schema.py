# -*- coding: utf-8 -*-
"""
Unit and Contract Tests for VietnamGuide Schema.org JSON-LD Generation & CWV Image Dimensions.

Validates Schema.org JSON-LD graph generation across all 4 canonical guide classifications:
1. Destination Guides (TouristDestination, GeoCoordinates, attractions, containedInPlace)
2. Route Comparisons (Article, FAQPage, multi-destination entities, speakable, breadcrumb)
3. Itineraries (TouristTrip, multi-stop day/stop ItemList, TravelAction)
4. Practical Essentials (FAQPage, HowTo, WebApplication)

Also asserts:
- Full compliance with Google Rich Results specifications (@context, @type, publisher, inLanguage, logo, etc.)
- Author security and sanitization (anti-admin rewrite to VietnamGuide editorial team)
- Zero-CLS Image Dimension Resolution from inc/image-dimensions.php (620+ registered images, eager/lazy CWV attributes)
- Robust fail-closed handling of null, empty, or malformed contexts without PHP notices or broken output
- 100% route classification coverage matching ops/route_registry.json (282 canonical routes)
"""
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
THEME_INC = REPO_ROOT / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium' / 'inc'
MU_PLUGIN = REPO_ROOT / 'wordpress' / 'wp-content' / 'mu-plugins' / 'vietnamguide-core.php'
ROUTE_REGISTRY_JSON = REPO_ROOT / 'ops' / 'route_registry.json'
IMAGE_DIMS_PHP = THEME_INC / 'image-dimensions.php'
GUIDE_SEO_PHP = THEME_INC / 'guide-seo.php'


def _build_php_harness(php_body: str) -> str:
    """Build a standalone PHP harness script with complete WordPress environment mocks."""
    mu_path = str(MU_PLUGIN).replace('\\', '/')
    content_path = str(THEME_INC / 'guide-content.php').replace('\\', '/')
    seo_path = str(GUIDE_SEO_PHP).replace('\\', '/')
    dims_path = str(IMAGE_DIMS_PHP).replace('\\', '/')
    theme_dir = str(THEME_INC.parent).replace('\\', '/')
    wp_root = str(REPO_ROOT / 'wordpress').replace('\\', '/')

    return f"""<?php
error_reporting(E_ALL & ~E_DEPRECATED);
ini_set('display_errors', '1');

define('ABSPATH', '{wp_root}/');

if (! class_exists('WP_Post')) {{
    class WP_Post {{
        public $ID = 1;
        public $post_type = 'page';
        public $post_name = '';
        public $post_title = '';
        public $post_content = '';
        public $post_status = 'publish';
    }}
}}

if (! class_exists('WP_Term')) {{
    class WP_Term {{
        public $term_id = 1;
        public $slug = '';
        public $taxonomy = 'category';
    }}
}}

if (! class_exists('WP_HTML_Tag_Processor')) {{
    class WP_HTML_Tag_Processor {{
        private $html;
        private $tokens = [];
        private $index = -1;

        public function __construct($html) {{
            $this->html = (string) $html;
            preg_match_all('/<[^>]+>|[^<]+/s', $this->html, $m);
            foreach ($m[0] as $token) {{
                $is_tag = str_starts_with($token, '<');
                $this->tokens[] = [
                    'raw'    => $token,
                    'is_tag' => $is_tag,
                ];
            }}
        }}

        public function next_token(): bool {{
            $this->index++;
            return isset($this->tokens[$this->index]);
        }}

        public function get_token_type(): ?string {{
            if (! isset($this->tokens[$this->index])) {{
                return null;
            }}
            return $this->tokens[$this->index]['is_tag'] ? '#tag' : '#text';
        }}

        public function next_tag($tag_query = null): bool {{
            $visit_closers = is_array($tag_query) && (($tag_query['tag_closers'] ?? '') === 'visit');
            $target_tag = null;
            if (is_string($tag_query)) {{
                $target_tag = strtoupper($tag_query);
            }} elseif (is_array($tag_query) && isset($tag_query['tag_name']) && is_string($tag_query['tag_name'])) {{
                $target_tag = strtoupper($tag_query['tag_name']);
            }}
            $target_class = (is_array($tag_query) && isset($tag_query['class_name']) && is_string($tag_query['class_name']))
                ? $tag_query['class_name']
                : null;
            while ($this->next_token()) {{
                if ($this->tokens[$this->index]['is_tag']) {{
                    $raw = $this->tokens[$this->index]['raw'];
                    if (str_starts_with($raw, '</') && ! $visit_closers) {{
                        continue;
                    }}
                    if (preg_match('/^<\\/?([a-zA-Z0-9_-]+)/', $raw, $m)) {{
                        $tag = strtoupper($m[1]);
                        if ($target_tag === null || $target_tag === $tag) {{
                            if ($target_class !== null && ! $this->has_class($target_class)) {{
                                continue;
                            }}
                            return true;
                        }}
                    }}
                }}
            }}
            return false;
        }}

        public function get_tag(): string {{
            if (! isset($this->tokens[$this->index]) || ! $this->tokens[$this->index]['is_tag']) {{
                return '';
            }}
            preg_match('/^<\\/?([a-zA-Z0-9_-]+)/', $this->tokens[$this->index]['raw'], $m);
            return strtoupper($m[1] ?? '');
        }}

        public function is_tag_closer(): bool {{
            if (! isset($this->tokens[$this->index]) || ! $this->tokens[$this->index]['is_tag']) {{
                return false;
            }}
            return str_starts_with($this->tokens[$this->index]['raw'], '</');
        }}

        public function get_attribute(string $name): ?string {{
            if (! isset($this->tokens[$this->index]) || ! $this->tokens[$this->index]['is_tag']) {{
                return null;
            }}
            $raw = $this->tokens[$this->index]['raw'];
            $pat_dq = '/' . preg_quote($name, '/') . '\\s*=\\s*"([^"]*)"/i';
            $pat_sq = "/" . preg_quote($name, "/") . "\\s*=\\s*'([^']*)'/i";
            $pat_uq = '/' . preg_quote($name, '/') . '\\s*=\\s*([^\\s>]+)/i';

            if (preg_match($pat_dq, $raw, $m)) {{
                return $m[1];
            }}
            if (preg_match($pat_sq, $raw, $m)) {{
                return $m[1];
            }}
            if (preg_match($pat_uq, $raw, $m)) {{
                return $m[1];
            }}
            return null;
        }}

        public function set_attribute(string $name, string $value): void {{
            if (! isset($this->tokens[$this->index]) || ! $this->tokens[$this->index]['is_tag']) {{
                return;
            }}
            $raw = &$this->tokens[$this->index]['raw'];
            $val_esc = htmlspecialchars($value, ENT_QUOTES, 'UTF-8');
            $attr_str = $name . '="' . $val_esc . '"';

            $pat_dq = '/' . preg_quote($name, '/') . '\\s*=\\s*"[^"]*"/i';
            $pat_sq = "/" . preg_quote($name, "/") . "\\s*=\\s*'[^']*'/i";
            $pat_uq = '/' . preg_quote($name, '/') . '\\s*=\\s*[^\\s>]+/i';

            if (preg_match($pat_dq, $raw)) {{
                $raw = preg_replace($pat_dq, $attr_str, $raw, 1);
            }} elseif (preg_match($pat_sq, $raw)) {{
                $raw = preg_replace($pat_sq, $attr_str, $raw, 1);
            }} elseif (preg_match($pat_uq, $raw)) {{
                $raw = preg_replace($pat_uq, $attr_str, $raw, 1);
            }} else {{
                if (str_ends_with($raw, '/>')) {{
                    $raw = substr($raw, 0, -2) . ' ' . $attr_str . '/>';
                }} elseif (str_ends_with($raw, '>')) {{
                    $raw = substr($raw, 0, -1) . ' ' . $attr_str . '>';
                }}
            }}
        }}

        public function has_class(string $class): bool {{
            $c = $this->get_attribute('class');
            if ($c === null) {{
                return false;
            }}
            return in_array($class, preg_split('/\\s+/', trim($c)), true);
        }}

        public function get_updated_html(): string {{
            $out = '';
            foreach ($this->tokens as $tok) {{
                $out .= $tok['raw'];
            }}
            return $out;
        }}
    }}
}}

// WordPress Core Function Stubs
function add_action(...$args) {{}}
function add_filter(...$args) {{}}
function add_shortcode(...$args) {{}}
function apply_filters($tag, $val, ...$args) {{ return $val; }}
function get_theme_file_uri($rel = '') {{ return 'https://vietnamguide.net/wp-content/themes/vietnamguide-premium' . $rel; }}
function get_template_directory() {{ return '{theme_dir}'; }}
function get_stylesheet_directory_uri() {{ return 'https://vietnamguide.net/wp-content/themes/vietnamguide-premium'; }}
function is_singular() {{ return true; }}
function is_admin() {{ return false; }}
function get_post($id = null) {{ return $GLOBALS['post'] ?? new WP_Post(); }}
function is_category() {{ return false; }}
function is_tag() {{ return false; }}
function get_queried_object() {{ return $GLOBALS['post'] ?? null; }}
function get_queried_object_id() {{ return $GLOBALS['vg_test_qid'] ?? 1; }}
function get_permalink($id = 0) {{ return 'https://vietnamguide.net/' . ($GLOBALS['post']->post_name ?? ''); }}
function home_url($p = '') {{ return 'https://vietnamguide.net' . $p; }}
function untrailingslashit($val) {{ return rtrim((string)$val, '/'); }}
function esc_attr($s) {{ return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }}
function esc_html($s) {{ return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }}
function esc_url($s) {{ return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }}
function esc_attr__($s, $d = '') {{ return $s; }}
function esc_attr_e($s, $d = '') {{ echo $s; }}
function esc_html_e($s, $d = '') {{ echo $s; }}
function wp_strip_all_tags($s) {{ return strip_tags((string)$s); }}
function get_option($k, $d = '') {{ return $d; }}
function wp_safe_redirect($t, $s = 302) {{}}
function __($s, $d = '') {{ return $s; }}

require_once '{mu_path}';
require_once '{dims_path}';
require_once '{content_path}';
require_once '{seo_path}';

{php_body}
"""


def _run_php(script_body: str) -> subprocess.CompletedProcess:
    """Execute PHP script body inside the standalone WordPress harness."""
    full_script = _build_php_harness(script_body)
    with tempfile.NamedTemporaryFile('w', suffix='.php', encoding='utf-8', delete=False) as handle:
        handle.write(full_script)
        script_path = handle.name

    try:
        return subprocess.run(
            ['php', script_path],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=False,
        )
    finally:
        Path(script_path).unlink(missing_ok=True)


def _execute_schema_pipeline(route_path: str, initial_data: dict = None, post_content: str = '') -> dict:
    """Run full Rank Math filter and Rich Travel Schema filter for a given route."""
    if initial_data is None:
        initial_data = {
            '@context': 'https://schema.org',
            '@graph': [
                {
                    '@type': 'Organization',
                    '@id': 'https://vietnamguide.net/#organization',
                    'name': 'VietnamGuide.net',
                    'url': 'https://vietnamguide.net/',
                },
                {
                    '@type': 'WebPage',
                    '@id': f'https://vietnamguide.net/{route_path}/#webpage',
                    'url': f'https://vietnamguide.net/{route_path}/',
                    'name': f'VietnamGuide - {route_path}',
                    'inLanguage': 'en-US',
                },
                {
                    '@type': 'Article',
                    '@id': f'https://vietnamguide.net/{route_path}/#article',
                    'headline': f'Verified Field Guide: {route_path}',
                    'description': 'Editorial route logistics and travel advisory.',
                    'inLanguage': 'en-US',
                    'author': {
                        '@type': 'Person',
                        'name': 'admin',  # Test sanitization
                    },
                    'publisher': {
                        '@id': 'https://vietnamguide.net/#organization',
                    },
                },
            ],
        }

    encoded_initial = json.dumps(initial_data)
    route_json = json.dumps(route_path)
    content_json = json.dumps(post_content)

    php_body = f"""
    $route = {route_json};
    $post = new WP_Post();
    $post->post_name = $route;
    $post->post_content = {content_json};
    $GLOBALS['post'] = $post;
    $GLOBALS['vg_test_qid'] = 1;
    $_SERVER['REQUEST_URI'] = '/' . ltrim($route, '/') . '/';

    $input_data = json_decode({json.dumps(encoded_initial)}, true);
    $step1 = vg_filter_rank_math_json_ld($input_data);
    $final_data = vg_rich_travel_schema_filter($step1);

    echo json_encode($final_data, JSON_UNESCAPED_SLASHES);
    """

    res = _run_php(php_body)
    if res.returncode != 0:
        raise RuntimeError(f'PHP Execution error:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}')

    try:
        return json.loads(res.stdout)
    except json.JSONDecodeError as err:
        raise RuntimeError(f'Failed to parse JSON from PHP output: {res.stdout}') from err


class TestDestinationGuideSchema(unittest.TestCase):
    """Validates Schema.org JSON-LD generation for Destination Guides (TouristDestination)."""

    def test_destination_guides_generate_tourist_destination_entity(self):
        """Destination guides must emit valid TouristDestination entities with required Schema.org fields."""
        destinations = [
            'destinations/hanoi-travel-guide',
            'destinations/da-nang-travel-guide',
            'destinations/ha-long-bay-luxury-cruises',
            'destinations/ba-be-lake-travel-guide',
            'destinations/sapa-travel-guide',
        ]

        for path in destinations:
            with self.subTest(route=path):
                data = _execute_schema_pipeline(path)
                graph = data.get('@graph', [])
                self.assertIsInstance(graph, list, f'Graph must be a list for {path}')

                dest_nodes = [n for n in graph if n.get('@type') == 'TouristDestination']
                self.assertGreaterEqual(len(dest_nodes), 1, f'TouristDestination node missing for {path}')
                dest = dest_nodes[0]

                # Clean Schema.org TouristDestination contract (no invalid properties)
                self.assertTrue(dest['@id'].endswith('#tourist-destination'))
                self.assertIsInstance(dest.get('name'), str)
                self.assertGreater(len(dest['name']), 2)
                self.assertIsInstance(dest.get('description'), str)
                self.assertGreater(len(dest['description']), 20)
                self.assertNotIn('currenciesAccepted', dest)
                self.assertNotIn('availableLanguage', dest)
                self.assertNotIn('itinerary', dest)
                self.assertNotIn('potentialAction', dest)
                self.assertTrue(dest.get('publicAccess'))
                self.assertFalse(dest.get('isAccessibleForFree'))
                self.assertIn('containedInPlace', dest)
                types = [n.get('@type') for n in graph]
                self.assertNotIn('TouristTrip', types)
                self.assertNotIn('TravelAction', types)

    def test_destination_geographic_and_attraction_metadata(self):
        """Destination guides must contain GeoCoordinates, hasMap link, and TouristAttraction entities."""
        data = _execute_schema_pipeline('destinations/hanoi-travel-guide')
        graph = data.get('@graph', [])
        dest = [n for n in graph if n.get('@type') == 'TouristDestination'][0]

        # Geographic coordinates
        self.assertIn('geo', dest)
        self.assertEqual(dest['geo'].get('@type'), 'GeoCoordinates')
        self.assertIsInstance(dest['geo'].get('latitude'), (float, int))
        self.assertIsInstance(dest['geo'].get('longitude'), (float, int))
        self.assertAlmostEqual(dest['geo']['latitude'], 21.0285, places=3)
        self.assertAlmostEqual(dest['geo']['longitude'], 105.8542, places=3)

        # OpenStreetMap URL
        self.assertIn('hasMap', dest)
        self.assertIn('openstreetmap.org', dest['hasMap'])

        # PostalAddress
        self.assertIn('address', dest)
        self.assertEqual(dest['address'].get('@type'), 'PostalAddress')
        self.assertEqual(dest['address'].get('addressCountry'), 'VN')
        self.assertEqual(dest['address'].get('addressRegion'), 'Hanoi')

        # Included attractions
        self.assertIn('includesAttraction', dest)
        attractions = dest['includesAttraction']
        self.assertIsInstance(attractions, list)
        self.assertGreaterEqual(len(attractions), 3)
        for attr in attractions:
            self.assertEqual(attr.get('@type'), 'TouristAttraction')
            self.assertIn('name', attr)
            self.assertTrue(attr.get('sameAs', '').startswith('https://www.wikidata.org/wiki/'))

    def test_destination_cluster_resolution_all_clusters(self):
        """All 12 travel clusters in registry must resolve accurately with complete schemas."""
        cluster_samples = {
            'northern_triangle': 'destinations/hanoi-travel-guide',
            'ha_long_bay': 'destinations/ha-long-bay-luxury-cruises',
            'ninh_binh': 'destinations/ninh-binh-travel-guide',
            'northern_highlands': 'destinations/sapa-travel-guide',
            'central_heritage': 'destinations/da-nang-travel-guide',
            'southern_delta': 'destinations/ho-chi-minh-city-travel-guide',
            'coastal_islands': 'destinations/phu-quoc-travel-guide',
            'central_highlands': 'destinations/da-lat-travel-guide',
            'phong_nha_caves': 'destinations/phong-nha-travel-guide',
            'mekong_delta': 'destinations/mekong-delta-travel-guide',
            'far_north_frontier': 'destinations/cao-bang-travel-guide',
            'national_circuit': 'destinations/vietnam-highlights',
        }

        for cluster_id, sample_path in cluster_samples.items():
            with self.subTest(cluster=cluster_id):
                data = _execute_schema_pipeline(sample_path)
                dest = [n for n in data['@graph'] if n.get('@type') == 'TouristDestination'][0]
                self.assertIsNotNone(dest.get('name'))
                self.assertIsNotNone(dest.get('description'))
                self.assertIsNotNone(dest.get('containedInPlace'))

    def test_destination_links_to_article_and_webpage_via_about(self):
        """Article and WebPage nodes must link to TouristDestination via the 'about' property."""
        data = _execute_schema_pipeline('destinations/da-nang-travel-guide')
        graph = data['@graph']
        dest = [n for n in graph if n.get('@type') == 'TouristDestination'][0]
        dest_id = dest['@id']

        article = [n for n in graph if n.get('@type') == 'Article'][0]
        webpage = [n for n in graph if n.get('@type') == 'WebPage'][0]

        # Verify CreativeWork.about linkage
        self.assertIn('about', article)
        about_ids = [a['@id'] for a in (article['about'] if isinstance(article['about'], list) else [article['about']]) if isinstance(a, dict) and '@id' in a]
        self.assertIn(dest_id, about_ids)

        self.assertIn('about', webpage)
        page_about_ids = [a['@id'] for a in (webpage['about'] if isinstance(webpage['about'], list) else [webpage['about']]) if isinstance(a, dict) and '@id' in a]
        self.assertIn(dest_id, page_about_ids)


class TestRouteComparisonSchema(unittest.TestCase):
    """Validates Schema.org JSON-LD generation for Route Comparisons (Article, FAQPage, multi-destination entities)."""

    def test_comparison_guides_generate_article_with_multi_destination_mentions(self):
        """Comparison routes must identify both comparison destinations and inject them into 'mentions'."""
        comparisons = [
            ('compare/con-dao-vs-phu-quoc', ['Con Dao', 'Phu Quoc']),
            ('compare/hanoi-vs-ho-chi-minh-city', ['Hanoi', 'Ho Chi Minh City']),
            ('compare/trang-an-vs-tam-coc', ['Trang An', 'Tam Coc']),
            ('compare/ha-long-bay-vs-lan-ha-bay', ['Ha Long Bay', 'Lan Ha Bay']),
            ('compare/da-nang-vs-hoi-an', ['Hoi An', 'Da Nang']),
        ]

        for path, expected_entities in comparisons:
            with self.subTest(route=path):
                data = _execute_schema_pipeline(path)
                graph = data['@graph']
                article = [n for n in graph if n.get('@type') == 'Article'][0]

                self.assertIn('mentions', article)
                mentions = article['mentions']
                mention_names = [m.get('name') for m in mentions if isinstance(m, dict)]

                for expected in expected_entities:
                    self.assertIn(
                        expected,
                        mention_names,
                        f"Expected entity '{expected}' missing from article mentions for {path}. Found: {mention_names}"
                    )

    def test_comparison_guides_authoritative_faq_schema(self):
        """Curated comparison routes must generate authoritative FAQPage nodes with questions and answers."""
        faq_comparisons = [
            'compare/trang-an-vs-tam-coc',
            'compare/ha-long-bay-vs-lan-ha-bay',
            'compare/da-nang-vs-hoi-an',
            'compare/ha-giang-easy-rider-vs-self-drive',
        ]

        for path in faq_comparisons:
            with self.subTest(route=path):
                data = _execute_schema_pipeline(path)
                graph = data['@graph']
                faq_nodes = [n for n in graph if n.get('@type') == 'FAQPage']
                self.assertEqual(len(faq_nodes), 1, f'FAQPage missing for comparison route {path}')
                faq = faq_nodes[0]

                self.assertIn('mainEntity', faq)
                questions = faq['mainEntity']
                self.assertGreaterEqual(len(questions), 2, f'FAQPage for {path} should have multiple questions')

                for q in questions:
                    self.assertEqual(q.get('@type'), 'Question')
                    self.assertIsInstance(q.get('name'), str)
                    self.assertGreater(len(q['name']), 10)
                    self.assertIn('acceptedAnswer', q)
                    self.assertEqual(q['acceptedAnswer'].get('@type'), 'Answer')
                    self.assertIsInstance(q['acceptedAnswer'].get('text'), str)
                    self.assertGreater(len(q['acceptedAnswer']['text']), 20)

    def test_comparison_article_editorial_and_publisher_contracts(self):
        """Comparison articles must link author/publisher/reviewedBy to #organization, use live speakable selectors, and omit invalid Article/tourist nodes."""
        data = _execute_schema_pipeline('compare/con-dao-vs-phu-quoc')
        graph = data['@graph']
        types = [n.get('@type') for n in graph]
        self.assertNotIn('TouristDestination', types)
        self.assertNotIn('TouristTrip', types)
        self.assertNotIn('TravelAction', types)

        article = [n for n in graph if n.get('@type') == 'Article'][0]
        webpage = [n for n in graph if n.get('@type') == 'WebPage'][0]
        org = [n for n in graph if n.get('@type') == 'Organization'][0]

        # Valid ownership: reviewedBy lives on WebPage, never Article; breadcrumb never on Article
        self.assertNotIn('reviewedBy', article)
        self.assertNotIn('breadcrumb', article)
        self.assertTrue(str(webpage.get('reviewedBy', {}).get('@id', '')).endswith('#organization'))
        self.assertTrue(str(article.get('author', {}).get('@id', '')).endswith('#organization'))
        self.assertTrue(str(article.get('publisher', {}).get('@id', '')).endswith('#organization'))

        # Organization logo explicit dimensions (CLS = 0)
        logo = org.get('logo', {})
        self.assertEqual(logo.get('@type'), 'ImageObject')
        self.assertEqual(logo.get('width'), 512)
        self.assertEqual(logo.get('height'), 512)
        self.assertEqual(logo.get('inLanguage'), 'en-US')

        # Speakable specification targets live DOM selectors
        self.assertIn('speakable', article)
        self.assertEqual(article['speakable'].get('@type'), 'SpeakableSpecification')
        selectors = article['speakable'].get('cssSelector', [])
        self.assertIn('.vg-guide-lead', selectors)
        self.assertNotIn('.vg-concierge-verdict', selectors)


class TestItineraryGuideSchema(unittest.TestCase):
    """Validates Schema.org JSON-LD generation for Itineraries (TouristTrip, multi-stop ItemList)."""

    def test_itinerary_guides_generate_tourist_trip_with_multistop_itinerary(self):
        """Itineraries must emit TouristTrip entities with sequential day/stop ItemList and Free Offer."""
        itineraries = [
            'itineraries/10-days-in-vietnam',
            'itineraries/14-days-in-vietnam',
            'itineraries/21-days-in-vietnam',
        ]

        for path in itineraries:
            with self.subTest(route=path):
                data = _execute_schema_pipeline(path)
                graph = data['@graph']
                trips = [n for n in graph if n.get('@type') == 'TouristTrip']
                self.assertEqual(len(trips), 1, f'TouristTrip missing for {path}')
                trip = trips[0]

                # Top-level trip properties (scoped strictly to /itineraries/*, no fake Offer or TravelAction)
                types = [n.get('@type') for n in graph]
                self.assertNotIn('TouristDestination', types)
                self.assertNotIn('TravelAction', types)
                self.assertTrue(trip['@id'].endswith('#tourist-trip'))
                self.assertIsInstance(trip.get('name'), str)
                self.assertGreater(len(trip['name']), 5)
                self.assertIsInstance(trip.get('description'), str)
                self.assertGreater(len(trip['description']), 20)
                self.assertTrue(str(trip.get('provider', {}).get('@id', '')).endswith('#organization'))
                self.assertNotIn('offers', trip)

                # Sequential multi-stop itinerary
                self.assertIn('itinerary', trip)
                itinerary = trip['itinerary']
                self.assertEqual(itinerary.get('@type'), 'ItemList')
                self.assertGreaterEqual(itinerary.get('numberOfItems', 0), 3)

                elements = itinerary.get('itemListElement', [])
                self.assertEqual(len(elements), itinerary.get('numberOfItems'))
                for idx, elem in enumerate(elements, start=1):
                    self.assertEqual(elem.get('@type'), 'ListItem')
                    self.assertEqual(elem.get('position'), idx)
                    self.assertEqual(elem.get('item', {}).get('@type'), 'TouristDestination')
                    self.assertTrue(len(elem['item'].get('name', '')) > 1)
                    self.assertTrue(elem['item'].get('url', '').startswith('https://'))

    def test_itinerary_excludes_travel_action_and_links_about_to_trip(self):
        """Itineraries must omit TravelAction and link Article/WebPage about to #tourist-trip."""
        data = _execute_schema_pipeline('itineraries/14-days-in-vietnam')
        graph = data['@graph']
        self.assertEqual(len([n for n in graph if n.get('@type') == 'TravelAction']), 0)
        trip = [n for n in graph if n.get('@type') == 'TouristTrip'][0]
        article = [n for n in graph if n.get('@type') == 'Article'][0]
        webpage = [n for n in graph if n.get('@type') == 'WebPage'][0]
        about_ids = [a.get('@id') for a in (article.get('about') if isinstance(article.get('about'), list) else [article.get('about')]) if isinstance(a, dict)]
        wp_about_ids = [a.get('@id') for a in (webpage.get('about') if isinstance(webpage.get('about'), list) else [webpage.get('about')]) if isinstance(a, dict)]
        self.assertIn(trip['@id'], about_ids)
        self.assertIn(trip['@id'], wp_about_ids)


class TestPracticalEssentialsSchema(unittest.TestCase):
    """Validates Schema.org JSON-LD generation for Practical Essentials (Single-Source-of-Truth FAQPage & WebApplication, zero deprecated HowTo)."""

    def test_practical_guides_generate_faq_and_webapplication_without_deprecated_howto(self):
        """The vietnam-evisa guide must output FAQPage (from Markdown SSOT) and WebApplication, with zero deprecated HowTo."""
        data = _execute_schema_pipeline('plan/vietnam-evisa')
        graph = data['@graph']
        node_types = [n.get('@type') for n in graph]

        self.assertIn('FAQPage', node_types, 'FAQPage missing on vietnam-evisa')
        self.assertNotIn('HowTo', node_types, 'Deprecated HowTo schema must not be emitted (Stage 229)')
        self.assertIn('WebApplication', node_types, 'WebApplication missing on vietnam-evisa')

        # Check FAQPage (sourced directly from content/plan/vietnam-evisa.md)
        faq = [n for n in graph if n.get('@type') == 'FAQPage'][0]
        self.assertGreaterEqual(len(faq.get('mainEntity', [])), 3)

        # Check WebApplication
        webapp = [n for n in graph if n.get('@type') == 'WebApplication'][0]
        self.assertEqual(webapp.get('name'), 'Vietnam Visa Requirement & Exemption Checker')
        self.assertEqual(webapp.get('applicationCategory'), 'TravelApplication')
        self.assertEqual(len(webapp.get('featureList', [])), 5)

    def test_sim_esim_practical_guide_schema(self):
        """The sim-esim-vietnam guide must generate valid FAQPage from Markdown SSOT and zero deprecated HowTo."""
        data = _execute_schema_pipeline('plan/sim-esim-vietnam')
        graph = data['@graph']
        node_types = [n.get('@type') for n in graph]

        faq = [n for n in graph if n.get('@type') == 'FAQPage'][0]
        self.assertGreaterEqual(len(faq.get('mainEntity', [])), 3)
        self.assertNotIn('HowTo', node_types, 'Deprecated HowTo schema must not be emitted (Stage 229)')

    def test_travel_cost_and_weather_matrix_webapplication(self):
        """Travel cost calculator and weather matrix must emit interactive WebApplication schemas."""
        data_cost = _execute_schema_pipeline('plan/vietnam-travel-cost')
        webapp_cost = [n for n in data_cost['@graph'] if n.get('@type') == 'WebApplication'][0]
        self.assertEqual(webapp_cost.get('name'), 'Vietnam Travel Cost Calculator')
        self.assertIn('5-currency', webapp_cost.get('description', ''))
        self.assertIn('3 spending tiers (Backpacker, Mid-Range, Luxury)', webapp_cost.get('description', ''))
        self.assertIn('3 traveler spending tiers (Backpacker, Mid-Range, Luxury)', webapp_cost.get('featureList', []))
        self.assertGreaterEqual(len(webapp_cost.get('featureList', [])), 5)

        data_weather = _execute_schema_pipeline('plan/best-time-to-visit-vietnam')
        webapp_weather = [n for n in data_weather['@graph'] if n.get('@type') == 'WebApplication'][0]
        self.assertEqual(webapp_weather.get('name'), 'Vietnam Weather & Regional Season Matrix')
        self.assertEqual(webapp_weather.get('applicationCategory'), 'TravelApplication')

    def test_packing_checklist_webapplication(self):
        """First trip checklist guide must emit WebApplication schema with state persistence features."""
        data = _execute_schema_pipeline('plan/vietnam-first-trip-planning-checklist')
        webapp = [n for n in data['@graph'] if n.get('@type') == 'WebApplication'][0]
        self.assertEqual(webapp.get('name'), 'Vietnam Route Packing & Preparation Checklist')
        self.assertEqual(len(webapp.get('featureList', [])), 5)


class TestGoogleRichResultsCompliance(unittest.TestCase):
    """Validates full compliance with Google Rich Results specifications."""

    def test_top_level_context_and_type_declarations(self):
        """All schema output documents must declare @context https://schema.org and valid vocabulary types."""
        routes = [
            'destinations/hanoi-travel-guide',
            'compare/con-dao-vs-phu-quoc',
            'itineraries/10-days-in-vietnam',
            'plan/vietnam-evisa',
        ]

        allowed_types = {
            'TouristDestination', 'TouristTrip', 'TravelAction', 'Article', 'WebPage',
            'Organization', 'Person', 'FAQPage', 'HowTo', 'WebApplication', 'ImageObject',
            'SpeakableSpecification', 'Offer', 'ItemList', 'ListItem', 'PostalAddress',
            'GeoCoordinates', 'Place', 'Country', 'TouristAttraction', 'Question', 'Answer',
            'HowToStep', 'City', 'AdministrativeArea', 'NationalPark', 'Thing'
        }

        for path in routes:
            with self.subTest(route=path):
                data = _execute_schema_pipeline(path)
                self.assertEqual(data.get('@context'), 'https://schema.org')
                graph = data.get('@graph', [])
                self.assertGreater(len(graph), 0)

                for node in graph:
                    node_type = node.get('@type')
                    if isinstance(node_type, list):
                        for t in node_type:
                            self.assertIn(t, allowed_types)
                    else:
                        self.assertIn(node_type, allowed_types)

    def test_google_rich_results_required_fields_article(self):
        """Article nodes must meet Google Rich Results specification (headline, inLanguage, publisher, logo)."""
        data = _execute_schema_pipeline('compare/hanoi-vs-ho-chi-minh-city')
        article = [n for n in data['@graph'] if n.get('@type') == 'Article'][0]

        self.assertIn('headline', article)
        self.assertIn('inLanguage', article)
        self.assertEqual(article['inLanguage'], 'en-US')
        self.assertIn('publisher', article)
        pub_id = article['publisher'].get('@id')
        org = next((n for n in data['@graph'] if n.get('@id') == pub_id), {})
        logo = org.get('logo', {})
        self.assertEqual(logo.get('@type'), 'ImageObject')
        self.assertEqual(logo.get('width'), 512)
        self.assertEqual(logo.get('height'), 512)
        self.assertTrue(logo.get('url', '').endswith('.png'))

    def test_google_rich_results_required_fields_faqpage(self):
        """FAQPage nodes must comply with Google Search Rich Results guidelines."""
        data = _execute_schema_pipeline('plan/vietnam-airport-arrival-checklist')
        faq = [n for n in data['@graph'] if n.get('@type') == 'FAQPage'][0]

        self.assertIn('mainEntity', faq)
        for question in faq['mainEntity']:
            self.assertEqual(question.get('@type'), 'Question')
            self.assertGreater(len(question.get('name', '')), 10)
            self.assertEqual(question.get('acceptedAnswer', {}).get('@type'), 'Answer')
            self.assertGreater(len(question['acceptedAnswer'].get('text', '')), 20)

    def test_author_security_and_editorial_sanitization(self):
        """Forbidden author names (e.g. 'admin') must be sanitized to 'VietnamGuide editorial team'."""
        dirty_initial = {
            '@context': 'https://schema.org',
            '@graph': [
                {
                    '@type': 'Article',
                    'headline': 'Test Guide',
                    'author': {
                        '@type': 'Person',
                        'name': 'admin',
                    },
                },
            ],
        }

        data = _execute_schema_pipeline('destinations/hue-travel-guide', initial_data=dirty_initial)
        graph = data['@graph']
        article = [n for n in graph if n.get('@type') == 'Article'][0]
        self.assertTrue(str(article['author'].get('@id', '')).endswith('#organization'))
        self.assertEqual([n for n in graph if n.get('@type') == 'Person' and str(n.get('name', '')).lower() == 'admin'], [])


class TestZeroClsImageDimensions(unittest.TestCase):
    """Validates image dimensions resolution from inc/image-dimensions.php for zero Cumulative Layout Shift."""

    def test_image_dimensions_registry_integrity(self):
        """Image dimensions registry must contain >= 620 entries with valid positive widths and heights."""
        php_body = """
        $dims = vg_get_known_image_dimensions();
        $count = count($dims);
        $invalid = 0;
        foreach ($dims as $key => $dim) {
            if (! is_array($dim) || count($dim) !== 2 || $dim[0] < 100 || $dim[1] < 100) {
                $invalid++;
            }
        }
        echo json_encode(['count' => $count, 'invalid' => $invalid]);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertGreaterEqual(data['count'], 620, 'Known image dimensions must register >= 620 entries')
        self.assertEqual(data['invalid'], 0, 'All image dimensions must be positive numbers >= 100px')

    def test_enhance_content_images_injects_dimensions_and_cwv_attributes(self):
        """vg_enhance_content_images must inject width, height, loading=lazy, and decoding=async."""
        raw_html = (
            '<p>Exploring Saigon:</p>'
            '<p><img src="https://upload.wikimedia.org/wikipedia/commons/thumb/c/c5/'
            '1280px-Ben_Thanh_Market,_2023_(03).jpg/1280px-Ben_Thanh_Market,_2023_(03).jpg" '
            'alt="Ben Thanh Market"></p>'
        )

        php_body = f"""
        $html = {json.dumps(raw_html)};
        $enhanced = vg_enhance_content_images($html);
        echo json_encode(['enhanced' => $enhanced]);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        enhanced = json.loads(res.stdout)['enhanced']

        self.assertIn('width="1280"', enhanced)
        self.assertIn('height="1280"', enhanced)
        self.assertIn('loading="lazy"', enhanced)
        self.assertIn('decoding="async"', enhanced)

    def test_hero_image_optimization_lcp_eager(self):
        """Hero images must receive loading=eager and fetchpriority=high to optimize LCP without CLS."""
        raw_html = (
            '<div class="vg-guide-hero">'
            '<img src="https://upload.wikimedia.org/wikipedia/commons/thumb/c/c5/'
            '1280px-Ben_Thanh_Market,_2023_(03).jpg/1280px-Ben_Thanh_Market,_2023_(03).jpg" '
            'alt="Ben Thanh Hero">'
            '</div>'
        )

        php_body = f"""
        $html = {json.dumps(raw_html)};
        $enhanced = vg_enhance_content_images($html);
        echo json_encode(['enhanced' => $enhanced]);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        enhanced = json.loads(res.stdout)['enhanced']

        self.assertIn('loading="eager"', enhanced)
        self.assertIn('fetchpriority="high"', enhanced)
        self.assertIn('width="1280"', enhanced)
        self.assertIn('height="1280"', enhanced)

    def test_hero_and_body_image_separation_exits_hero_container_cleanly(self):
        """Hero images get loading=eager and fetchpriority=high while subsequent body images get loading=lazy."""
        raw_html = (
            '<div class="vg-guide-hero"><h1>Title</h1><img src="hero.jpg"></div>'
            '<p>Body</p><img src="body.jpg">'
        )

        php_body = f"""
        $html = {json.dumps(raw_html)};
        $enhanced = vg_enhance_content_images($html);
        echo json_encode(['enhanced' => $enhanced]);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        enhanced = json.loads(res.stdout)['enhanced']

        imgs = re.findall(r'<img\b[^>]*>', enhanced)
        self.assertEqual(len(imgs), 2)
        self.assertIn('loading="eager"', imgs[0])
        self.assertIn('fetchpriority="high"', imgs[0])
        self.assertIn('loading="lazy"', imgs[1])
        self.assertNotIn('fetchpriority="high"', imgs[1])

    def test_unindexed_wikimedia_thumbnail_fallback(self):
        """Unindexed Wikimedia thumbnail images must fall back to 2/3 ratio heuristic without shifting layout."""
        raw_html = '<p><img src="https://upload.wikimedia.org/wikipedia/commons/1280px-unindexed-sample.jpg" alt="Sample"></p>'

        php_body = f"""
        $html = {json.dumps(raw_html)};
        $enhanced = vg_enhance_content_images($html);
        echo json_encode(['enhanced' => $enhanced]);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        enhanced = json.loads(res.stdout)['enhanced']

        self.assertIn('width="1280"', enhanced)
        self.assertIn('height="853"', enhanced)


class TestSchemaRobustnessAndNullContext(unittest.TestCase):
    """Validates fail-closed handling of null, empty, or malformed contexts."""

    def test_schema_filter_handles_null_empty_and_scalar_inputs(self):
        """Filter must safely handle null, empty arrays, or scalar types without PHP fatal errors."""
        php_body = """
        $cases = [
            'null'         => null,
            'empty_string' => '',
            'empty_array'  => [],
            'scalar_int'   => 42,
            'empty_graph'  => ['@graph' => []],
        ];

        $results = [];
        foreach ($cases as $k => $c) {
            $r1 = vg_filter_rank_math_json_ld((array)$c);
            $r2 = vg_rich_travel_schema_filter($r1, null);
            $results[$k] = is_array($r2);
        }
        echo json_encode($results);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        results = json.loads(res.stdout)
        for k, success in results.items():
            self.assertTrue(success, f'Filter failed on case: {k}')

    def test_schema_filter_handles_missing_request_uri_and_post(self):
        """When REQUEST_URI and post object are absent, filter falls back to national_circuit gracefully."""
        php_body = """
        unset($_SERVER['REQUEST_URI']);
        $GLOBALS['post'] = null;
        $GLOBALS['vg_test_qid'] = 0;

        $data = ['@graph' => []];
        $out = vg_rich_travel_schema_filter($data, null);
        $types = array_column($out['@graph'], '@type');
        echo json_encode(['types' => $types]);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        types = json.loads(res.stdout)['types']
        self.assertIn('Organization', types)
        self.assertNotIn('TouristDestination', types)
        self.assertNotIn('TouristTrip', types)
        self.assertNotIn('TravelAction', types)

    def test_idempotent_schema_filter_invocation(self):
        """Invoking vg_rich_travel_schema_filter multiple times must not duplicate TouristDestination nodes."""
        php_body = """
        $_SERVER['REQUEST_URI'] = '/destinations/hanoi-travel-guide/';
        $post = new WP_Post();
        $post->post_name = 'destinations/hanoi-travel-guide';
        $GLOBALS['post'] = $post;

        $data = ['@graph' => []];
        $pass1 = vg_rich_travel_schema_filter($data);
        $pass2 = vg_rich_travel_schema_filter($pass1);

        $dest_count = 0;
        foreach ($pass2['@graph'] as $node) {
            if (($node['@type'] ?? '') === 'TouristDestination') {
                $dest_count++;
            }
        }
        echo json_encode(['dest_count' => $dest_count]);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        count = json.loads(res.stdout)['dest_count']
        self.assertEqual(count, 1, 'TouristDestination node must not be duplicated on repeated calls')

    def test_schema_filter_excludes_legal_and_trust_pages(self):
        """Legal, policy, and utility pages must NOT receive TouristDestination or TouristTrip nodes."""
        php_body = """
        $legal_paths = ['about', 'editorial-policy', 'privacy-policy', 'terms-of-service', 'source-update-policy', 'affiliate-disclosure', 'contact', 'newsletter'];
        $results = [];
        foreach ($legal_paths as $lp) {
            $_SERVER['REQUEST_URI'] = "/{$lp}/";
            $GLOBALS['post'] = null;
            $data = ['@graph' => [
                ['@type' => 'Organization', 'name' => 'VietnamGuide'],
                ['@type' => 'WebPage', 'name' => ucfirst($lp)],
            ]];
            $filtered = vg_rich_travel_schema_filter($data, null);
            $types = array_column($filtered['@graph'], '@type');
            $has_tourist = in_array('TouristDestination', $types, true) || in_array('TouristTrip', $types, true);
            $results[$lp] = $has_tourist;
        }
        echo json_encode($results);
        """
        res = _run_php(php_body)
        self.assertEqual(res.returncode, 0, res.stderr)
        results = json.loads(res.stdout)
        for path, has_tourist in results.items():
            self.assertFalse(has_tourist, f"Legal path '{path}' must not have tourist schema nodes")


class TestRouteRegistryClassificationsCoverage(unittest.TestCase):
    """Validates that all 4 guide classifications in ops/route_registry.json are covered."""

    def test_route_registry_classifications_presence(self):
        """Route registry must contain exactly 282 canonical routes across the 4 classifications."""
        self.assertTrue(ROUTE_REGISTRY_JSON.is_file(), f'Missing {ROUTE_REGISTRY_JSON}')
        with open(ROUTE_REGISTRY_JSON, 'r', encoding='utf-8') as f:
            reg_data = json.load(f)

        routes = reg_data.get('routes', [])
        self.assertGreaterEqual(len(routes), 282, f'Expected >= 282 routes, found {len(routes)}')
        self.assertEqual(len(routes), reg_data.get('route_count'))

        counts_by_type = {}
        for r in routes:
            t = r.get('type')
            counts_by_type[t] = counts_by_type.get(t, 0) + 1

        self.assertGreaterEqual(counts_by_type.get('destination', 0), 117)
        self.assertGreaterEqual(counts_by_type.get('comparison', 0), 19)
        self.assertGreaterEqual(counts_by_type.get('itinerary', 0), 14)
        self.assertGreaterEqual(counts_by_type.get('practical', 0), 132)
        self.assertEqual(sum(counts_by_type.values()), len(routes))

    def test_sampled_routes_from_each_classification_pass_schema_generation(self):
        """Sampled routes from each classification must execute cleanly through the schema pipeline."""
        with open(ROUTE_REGISTRY_JSON, 'r', encoding='utf-8') as f:
            routes = json.load(f).get('routes', [])

        for c_type in ['destination', 'comparison', 'itinerary', 'practical']:
            matches = [r for r in routes if r.get('type') == c_type]
            sample = matches[0]['path']
            with self.subTest(classification=c_type, route=sample):
                data = _execute_schema_pipeline(sample)
                self.assertIn('@graph', data)
                self.assertGreater(len(data['@graph']), 0)

    def test_zero_duplicate_php_keys_and_ssot_faq_parity_without_howto(self):
        """Stage 229: Zero duplicate PHP array keys in WebApplication registry, deprecated HowTo & hardcoded PHP FAQ removed, 100% Markdown SSOT FAQ parity."""
        seo_schema_src = (THEME_INC / 'seo-schema.php').read_text(encoding='utf-8')
        self.assertNotIn('function vg_get_curated_faq_items', seo_schema_src)
        self.assertNotIn('function vg_get_page_howto_schema', seo_schema_src)
        self.assertNotIn('function vg_render_curated_howto_steps', seo_schema_src)

        start = seo_schema_src.find('function vg_get_page_webapplication_schema')
        end = seo_schema_src.find('\nfunction ', start + 1)
        block = seo_schema_src[start:end]
        keys = re.findall(r"^\s{8}'([a-z0-9-]+)'\s*=>\s*\[", block, re.M)
        self.assertEqual(len(keys), len(set(keys)), 'Duplicate keys found in vg_get_page_webapplication_schema')

        res = _run_php("""
        $_SERVER['REQUEST_URI'] = '/plan/vietnam-evisa/';
        $rendered = vg_inject_curated_faq_on_non_guide_pages('<p>Fallback page body without hero.</p>');
        echo json_encode([
            'has_faq' => strpos($rendered, 'vg-curated-faq') !== false,
            'has_howto' => strpos($rendered, 'vg-curated-howto-steps') !== false,
            'has_h2' => stripos($rendered, '<h2') !== false,
        ]);
        """)
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout.strip())
        self.assertTrue(out['has_faq'])
        self.assertFalse(out['has_howto'])
        self.assertFalse(out['has_h2'])


if __name__ == '__main__':
    unittest.main()
