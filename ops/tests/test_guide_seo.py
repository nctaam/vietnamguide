# -*- coding: utf-8 -*-
"""
Unit and Contract Tests for VietnamGuide SEO, Schema, Semantic Markup, and Agentic A11y.

Validates the full SEO implementation:
1. Snippet Controls: wp_robots filter, rank_math/frontend/robots, and meta fallback on public canonical routes vs defensive noindex on 404/search.
2. Schema Synchronization: Article.dateModified ISO 8601 formatting and sync with route registry records.
3. Google Discover Threshold: Article.image contains an ImageObject with width >= 1200px.
4. Author E-E-A-T: Person profile url (/editorial-policy/#team) and worksFor linkage to #organization.
5. Semantic Tables: Injection of <caption>, <th scope="col"> in thead, and <th scope="row"> on first cell of tbody rows.
6. Image SEO: Contextual fallback alt text generation on empty or missing alt attributes.
7. AI Crawler Directives: Removal of non-standard LLMs-Txt: from robots.txt while retaining rewrite endpoints.
8. Internal Link Graph: Zero orphan routes across all 282 routes in ops/route_registry.json.
9. Agentic Accessibility Tree: Live status announcers, aria-pressed toggles, heading hierarchy, and zero SVG pin focus trap.
10. Template Breadcrumbs & CWV: Semantic breadcrumb nav and fetchpriority="high" on hero images.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ops.compile_route_registry import compile_route_registry
from ops.tariff_sentinel import audit_route_registry, audit_registry_parity, audit_travel_clusters

THEME_INC = REPO_ROOT / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium' / 'inc'
THEME_DIR = REPO_ROOT / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium'
MU_PLUGIN = REPO_ROOT / 'wordpress' / 'wp-content' / 'mu-plugins' / 'vietnamguide-core.php'
ROUTE_REGISTRY_JSON = REPO_ROOT / 'ops' / 'route_registry.json'
THEME_REGISTRY_JSON = THEME_INC / 'guide-route-registry.json'
THEME_ROLLOUT_PHP = THEME_INC / 'guide-rollout.php'
GUIDE_SEO_PHP = THEME_INC / 'guide-seo.php'
GUIDE_AIO_PHP = THEME_INC / 'guide-aio.php'
IMAGE_DIMS_PHP = THEME_INC / 'image-dimensions.php'
INTERACTIVE_MAP_PHP = THEME_INC / 'guide-interactive-map.php'
PHOTO_DISPATCH_PHP = THEME_INC / 'guide-photo-dispatch.php'
GUIDE_CONTEXT_PHP = THEME_INC / 'guide-context.php'
VISA_CHECKER_PHP = THEME_INC / 'guide-visa-checker.php'
COST_CALC_PHP = THEME_INC / 'guide-cost-calculator.php'
GUIDE_PAGE_PHP = THEME_DIR / 'template-parts' / 'guide-page.php'
GUIDE_EXP_CSS = THEME_DIR / 'assets' / 'css' / 'guide-experience.css'


def _build_php_harness(php_body: str) -> str:
    """Build a standalone PHP harness script with complete WordPress environment mocks."""
    mu_path = str(MU_PLUGIN).replace('\\', '/')
    content_path = str(THEME_INC / 'guide-content.php').replace('\\', '/')
    seo_path = str(GUIDE_SEO_PHP).replace('\\', '/')
    aio_path = str(GUIDE_AIO_PHP).replace('\\', '/')
    dims_path = str(IMAGE_DIMS_PHP).replace('\\', '/')
    routing_path = str(THEME_INC / 'guide-routing.php').replace('\\', '/')
    theme_path = str(THEME_DIR).replace('\\', '/')
    wp_root = str(REPO_ROOT / 'wordpress').replace('\\', '/')

    return f"""<?php
error_reporting(E_ALL & ~E_DEPRECATED);
ini_set('display_errors', '1');

define('ABSPATH', '{wp_root}/');

if (! function_exists('__return_false')) {{
    function __return_false(): bool {{ return false; }}
}}

if (! class_exists('WP_Post')) {{
    class WP_Post {{
        public $ID = 1;
        public $post_type = 'page';
        public $post_name = 'vietnam-travel-cost';
        public $post_title = 'Vietnam Travel Cost: Complete Daily Budget Breakdown 2026';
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
                $raw = preg_replace('/>$/', ' ' . $attr_str . '>', $raw, 1);
            }}
        }}

        public function has_class(string $class_name): bool {{
            $class_attr = $this->get_attribute('class');
            if (! $class_attr) {{
                return false;
            }}
            $classes = preg_split('/\\s+/', trim($class_attr));
            return in_array($class_name, $classes, true);
        }}

        public function get_updated_html(): string {{
            $out = '';
            foreach ($this->tokens as $t) {{
                $out .= $t['raw'];
            }}
            return $out;
        }}
    }}
}}

$GLOBALS['vg_mock_filters'] = [];
$GLOBALS['vg_mock_actions'] = [];

function add_filter($tag, $callback, $priority = 10, $accepted_args = 1) {{
    $GLOBALS['vg_mock_filters'][$tag][] = [
        'callback' => $callback,
        'priority' => $priority,
        'args'     => $accepted_args,
    ];
}}

function apply_filters($tag, $value, ...$args) {{
    if (! isset($GLOBALS['vg_mock_filters'][$tag])) {{
        return $value;
    }}
    $filters = $GLOBALS['vg_mock_filters'][$tag];
    usort($filters, function($a, $b) {{ return $a['priority'] <=> $b['priority']; }});
    foreach ($filters as $f) {{
        $pass_args = array_merge([$value], $args);
        $pass_args = array_slice($pass_args, 0, $f['args']);
        $value = call_user_func_array($f['callback'], $pass_args);
    }}
    return $value;
}}

function add_action($tag, $callback, $priority = 10, $accepted_args = 1) {{
    $GLOBALS['vg_mock_actions'][$tag][] = [
        'callback' => $callback,
        'priority' => $priority,
        'args'     => $accepted_args,
    ];
}}

function do_action($tag, ...$args) {{
    if (! isset($GLOBALS['vg_mock_actions'][$tag])) {{
        return;
    }}
    $actions = $GLOBALS['vg_mock_actions'][$tag];
    usort($actions, function($a, $b) {{ return $a['priority'] <=> $b['priority']; }});
    foreach ($actions as $act) {{
        $pass_args = array_slice($args, 0, $act['args']);
        call_user_func_array($act['callback'], $pass_args);
    }}
}}

function add_shortcode($tag, $callback) {{}}
function shortcode_atts($pairs, $atts, $shortcode = '') {{
    $atts = (array)$atts;
    $out = [];
    foreach ($pairs as $name => $default) {{
        $out[$name] = array_key_exists($name, $atts) ? $atts[$name] : $default;
    }}
    return $out;
}}

$GLOBALS['vg_is_singular'] = true;
$GLOBALS['vg_is_404'] = false;
$GLOBALS['vg_is_search'] = false;
$GLOBALS['vg_is_front_page'] = false;
$GLOBALS['vg_is_home'] = false;

function is_singular($post_types = '') {{ return $GLOBALS['vg_is_singular'] ?? true; }}
function is_front_page() {{ return $GLOBALS['vg_is_front_page'] ?? false; }}
function is_home() {{ return $GLOBALS['vg_is_home'] ?? false; }}
function is_404() {{ return $GLOBALS['vg_is_404'] ?? false; }}
function is_search() {{ return $GLOBALS['vg_is_search'] ?? false; }}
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
function esc_js($s) {{ return addslashes((string)$s); }}
function esc_attr__($s, $d = '') {{ return $s; }}
function esc_attr_e($s, $d = '') {{ echo $s; }}
function esc_html_e($s, $d = '') {{ echo $s; }}
function wp_strip_all_tags($s) {{ return strip_tags((string)$s); }}
function get_option($k, $d = '') {{ return $d; }}
function wp_safe_redirect($t, $s = 302) {{}}
function __($s, $d = '') {{ return $s; }}
function get_stylesheet_directory_uri() {{ return 'https://vietnamguide.net/wp-content/themes/vietnamguide-premium'; }}
function get_template_directory() {{ return '{theme_path}'; }}
function get_theme_file_uri($p = '') {{ return 'https://vietnamguide.net/wp-content/themes/vietnamguide-premium' . $p; }}
function get_theme_file_path($p = '') {{ return '{theme_path}' . $p; }}
function sanitize_key($k) {{ return preg_replace('/[^a-z0-9_-]/', '', strtolower((string)$k)); }}
function sanitize_text_field($t) {{ return trim(strip_tags((string)$t)); }}
function wp_json_encode($data, $options = 0, $depth = 512) {{ return json_encode($data, $options, $depth); }}

require_once '{mu_path}';
require_once '{dims_path}';
require_once '{routing_path}';
require_once '{content_path}';
require_once '{seo_path}';
require_once '{aio_path}';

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


class TestGuideSEO(unittest.TestCase):
    """Unit and Contract Tests for VietnamGuide SEO & Accessibility Engine."""

    @classmethod
    def setUpClass(cls):
        with open(ROUTE_REGISTRY_JSON, 'r', encoding='utf-8') as f:
            cls.registry_data = json.load(f)
            cls.routes = cls.registry_data.get('routes', [])

    def setUp(self):
        self.routes = self.__class__.routes

    def test_wp_robots_filter_canonical_public_routes(self):
        """Canonical public routes must receive max-snippet:-1, max-image-preview:large, max-video-preview:-1."""
        php_code = """
        $GLOBALS['vg_is_singular'] = true;
        $GLOBALS['vg_is_404'] = false;
        $GLOBALS['vg_is_search'] = false;

        $wp_robots = apply_filters('wp_robots', []);
        $rm_robots = apply_filters('rank_math/frontend/robots', []);

        ob_start();
        do_action('wp_head');
        $head_output = ob_get_clean();

        echo json_encode([
            'wp_robots'   => $wp_robots,
            'rm_robots'   => $rm_robots,
            'head_output' => $head_output,
        ]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}\n{res.stdout}")
        data = json.loads(res.stdout)

        # Check wp_robots filter
        wp = data['wp_robots']
        self.assertTrue(wp.get('index'), "wp_robots must set index=true on canonical routes")
        self.assertTrue(wp.get('follow'), "wp_robots must set follow=true on canonical routes")
        self.assertEqual(wp.get('max-snippet'), -1, "wp_robots must specify max-snippet=-1")
        self.assertEqual(wp.get('max-image-preview'), 'large', "wp_robots must specify max-image-preview=large")
        self.assertEqual(wp.get('max-video-preview'), -1, "wp_robots must specify max-video-preview=-1")

        # Check Rank Math filter
        rm = data['rm_robots']
        self.assertEqual(rm.get('index'), 'index')
        self.assertEqual(rm.get('follow'), 'follow')
        self.assertEqual(rm.get('max-snippet'), 'max-snippet:-1')
        self.assertEqual(rm.get('max-image-preview'), 'max-image-preview:large')
        self.assertEqual(rm.get('max-video-preview'), 'max-video-preview:-1')

        # Check fallback meta output
        head = data['head_output']
        self.assertIn('name="robots"', head)
        self.assertIn('max-snippet:-1', head)
        self.assertIn('max-image-preview:large', head)
        self.assertIn('max-video-preview:-1', head)

    def test_defensive_noindex_on_404_and_search(self):
        """Defensive indexing: 404 routes must emit noindex, nofollow; search routes must emit noindex, follow."""
        # 1. Test 404
        php_404 = """
        $GLOBALS['vg_is_singular'] = false;
        $GLOBALS['vg_is_404'] = true;
        $GLOBALS['vg_is_search'] = false;

        $wp_robots = apply_filters('wp_robots', []);
        $rm_robots = apply_filters('rank_math/frontend/robots', []);

        ob_start();
        do_action('wp_head');
        $head_output = ob_get_clean();

        echo json_encode([
            'wp_robots'   => $wp_robots,
            'rm_robots'   => $rm_robots,
            'head_output' => $head_output,
        ]);
        """
        res_404 = _run_php(php_404)
        self.assertEqual(res_404.returncode, 0, f"PHP 404 error:\n{res_404.stderr}")
        data_404 = json.loads(res_404.stdout)
        self.assertTrue(data_404['wp_robots'].get('noindex'), "404 must have noindex: true")
        self.assertTrue(data_404['wp_robots'].get('nofollow'), "404 must have nofollow: true")
        self.assertEqual(data_404['rm_robots'].get('noindex'), 'noindex')
        self.assertEqual(data_404['rm_robots'].get('nofollow'), 'nofollow')
        self.assertIn('<meta name="robots" content="noindex, nofollow">', data_404['head_output'])

        # 2. Test search
        php_search = """
        $GLOBALS['vg_is_singular'] = false;
        $GLOBALS['vg_is_404'] = false;
        $GLOBALS['vg_is_search'] = true;

        $wp_robots = apply_filters('wp_robots', []);
        $rm_robots = apply_filters('rank_math/frontend/robots', []);

        ob_start();
        do_action('wp_head');
        $head_output = ob_get_clean();

        echo json_encode([
            'wp_robots'   => $wp_robots,
            'rm_robots'   => $rm_robots,
            'head_output' => $head_output,
        ]);
        """
        res_search = _run_php(php_search)
        self.assertEqual(res_search.returncode, 0, f"PHP search error:\n{res_search.stderr}")
        data_search = json.loads(res_search.stdout)
        self.assertTrue(data_search['wp_robots'].get('noindex'), "Search must have noindex: true")
        self.assertTrue(data_search['wp_robots'].get('follow'), "Search must have follow: true")
        self.assertEqual(data_search['rm_robots'].get('noindex'), 'noindex')
        self.assertEqual(data_search['rm_robots'].get('nofollow'), 'follow')
        self.assertIn('<meta name="robots" content="noindex, follow">', data_search['head_output'])

    def test_schema_article_date_modified_iso8601_sync(self):
        """Article.dateModified must be valid ISO 8601 and synchronized with registry reviewed_at/last_reviewed."""
        php_code = """
        $route = '/itineraries/10-days-in-vietnam/';
        $post = new WP_Post();
        $post->post_name = 'itineraries/10-days-in-vietnam';
        $post->post_title = '10 Days in Vietnam: Best Route for First-Time Visitors';
        $GLOBALS['post'] = $post;

        $_SERVER['REQUEST_URI'] = $route;

        $initial_data = [
            '@context' => 'https://schema.org',
            '@graph'   => [
                [
                    '@type' => 'Article',
                    '@id'   => 'https://vietnamguide.net' . $route . '#article',
                ],
            ],
        ];

        $enriched = apply_filters('rank_math/json_ld', $initial_data, null);
        echo json_encode($enriched);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}\n{res.stdout}")
        schema = json.loads(res.stdout)

        graph = schema.get('@graph', [])
        article_nodes = [node for node in graph if node.get('@type') == 'Article']
        self.assertTrue(len(article_nodes) > 0, "Schema graph must contain an Article node")
        article = article_nodes[0]

        # Verify dateModified
        date_modified = article.get('dateModified')
        self.assertIsNotNone(date_modified, "Article.dateModified must exist")
        iso_pattern = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$'
        self.assertRegex(
            date_modified,
            iso_pattern,
            f"dateModified '{date_modified}' must conform strictly to ISO 8601 with timezone offset",
        )

        # Verify synchronization with registry
        reg_record = None
        for item in self.routes:
            p = item.get('path', '')
            if p == 'itineraries/10-days-in-vietnam' or p == '/itineraries/10-days-in-vietnam/':
                reg_record = item
                break
        self.assertIsNotNone(reg_record, "Route record must exist in registry")
        expected_date = reg_record.get('reviewed_at') or reg_record.get('last_reviewed')
        self.assertTrue(date_modified.startswith(expected_date), f"dateModified {date_modified} must sync with registry date {expected_date}")

    def test_schema_google_discover_image_threshold(self):
        """Article.image must contain an ImageObject with width >= 1200px and height >= 675px for Google Discover eligibility."""
        php_code = """
        $route = '/costs/vietnam-travel-cost/';
        $post = new WP_Post();
        $post->post_name = 'vietnam-travel-cost';
        $GLOBALS['post'] = $post;
        $_SERVER['REQUEST_URI'] = $route;

        $initial_data = [
            '@context' => 'https://schema.org',
            '@graph'   => [
                [
                    '@type' => 'Article',
                    '@id'   => 'https://vietnamguide.net' . $route . '#article',
                ],
            ],
        ];

        $enriched = apply_filters('rank_math/json_ld', $initial_data, null);
        echo json_encode($enriched);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        schema = json.loads(res.stdout)

        graph = schema.get('@graph', [])
        article_nodes = [node for node in graph if node.get('@type') == 'Article']
        self.assertTrue(len(article_nodes) > 0)
        article = article_nodes[0]

        img = article.get('image')
        self.assertIsNotNone(img, "Article.image must be populated")
        if isinstance(img, dict) and '@id' in img and '@type' not in img:
            img_obj = next((n for n in graph if n.get('@id') == img['@id']), None)
            self.assertIsNotNone(img_obj, "Article.image @id must resolve to an ImageObject node in @graph")
        elif isinstance(img, dict):
            img_obj = img
        elif isinstance(img, list) and len(img) > 0 and isinstance(img[0], dict):
            img_obj = img[0]
        else:
            self.fail(f"Article.image must be an ImageObject dict or @id ref, got: {type(img)}")

        self.assertEqual(img_obj.get('@type'), 'ImageObject', "Image must declare @type => ImageObject")
        width = int(img_obj.get('width', 0))
        height = int(img_obj.get('height', 0))
        self.assertGreaterEqual(
            width, 1200,
            f"Google Discover image threshold requires width >= 1200px, got {width}px"
        )
        self.assertGreaterEqual(
            height, 675,
            f"Google Discover image threshold requires height >= 675px, got {height}px"
        )
        self.assertTrue(img_obj.get('url', '').startswith('https://'), "Image URL must be secure HTTPS")

    def test_author_eeat_profile_and_works_for_linkage(self):
        """Article.author, Article.publisher, and WebPage.reviewedBy must link cleanly to #organization with zero synthetic team Person nodes."""
        php_code = """
        $route = '/plan/vietnam-travel-cost/';
        $post = new WP_Post();
        $post->post_name = 'vietnam-travel-cost';
        $GLOBALS['post'] = $post;
        $_SERVER['REQUEST_URI'] = $route;

        $initial_data = [
            '@context' => 'https://schema.org',
            '@graph'   => [
                [
                    '@type' => 'WebPage',
                    '@id'   => 'https://vietnamguide.net' . $route . '#webpage',
                ],
                [
                    '@type' => 'Article',
                    '@id'   => 'https://vietnamguide.net' . $route . '#article',
                    'author' => [
                        '@type' => 'Person',
                        'name'  => 'VietnamGuide editorial team',
                    ],
                ],
                [
                    '@type' => 'Person',
                    '@id'   => 'https://vietnamguide.net/#person',
                    'name'  => 'VietnamGuide editorial team',
                    'publishingPrinciples' => 'https://vietnamguide.net/editorial-policy/',
                ],
            ],
        ];

        $enriched = apply_filters('rank_math/json_ld', $initial_data, null);
        echo json_encode($enriched);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        schema = json.loads(res.stdout)
        graph = schema.get('@graph', [])

        # Synthetic team Person nodes must be stripped; no Person may carry publishingPrinciples
        person_nodes = [node for node in graph if node.get('@type') == 'Person']
        self.assertEqual(len(person_nodes), 0, "Synthetic team Person nodes must be removed")

        org_nodes = [node for node in graph if node.get('@type') == 'Organization']
        self.assertTrue(len(org_nodes) > 0, "Schema graph must contain an Organization node")
        org = org_nodes[0]
        self.assertEqual(org.get('publishingPrinciples'), 'https://vietnamguide.net/editorial-policy/')

        article = [node for node in graph if node.get('@type') == 'Article'][0]
        webpage = [node for node in graph if node.get('@type') == 'WebPage'][0]
        self.assertTrue(str(article.get('author', {}).get('@id', '')).endswith('#organization'))
        self.assertTrue(str(article.get('publisher', {}).get('@id', '')).endswith('#organization'))
        self.assertNotIn('reviewedBy', article)
        self.assertNotIn('breadcrumb', article)
        self.assertTrue(str(webpage.get('reviewedBy', {}).get('@id', '')).endswith('#organization'))

    def test_semantic_table_enhancements(self):
        """vg_enhance_table_markup must inject <caption>, <th scope="col">, and <th scope="row">."""
        php_code = """
        $input_table = '<table>' .
            '<thead><tr><th>Route Segment</th><th>Transit Time</th><th>Cost</th></tr></thead>' .
            '<tbody>' .
            '<tr><td>Hanoi to Ha Giang</td><td>6 hours</td><td>$14</td></tr>' .
            '<tr><td>Ha Giang to Dong Van</td><td>4 hours</td><td>$8</td></tr>' .
            '</tbody>' .
            '</table>';

        $output = vg_enhance_table_markup($input_table);
        echo json_encode(['html' => $output]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out_html = json.loads(res.stdout)['html']

        # 1. Must contain <caption>
        self.assertIn('<caption', out_html, "Enhanced table must inject a <caption>")
        # 2. Must contain <th scope="col"> in thead
        self.assertIn('<th scope="col">Route Segment</th>', out_html)
        self.assertIn('<th scope="col">Transit Time</th>', out_html)
        self.assertIn('<th scope="col">Cost</th>', out_html)
        # 3. Must inject <th scope="row"> in first cell of tbody tr
        self.assertIn('<th scope="row">Hanoi to Ha Giang</th>', out_html)
        self.assertIn('<th scope="row">Ha Giang to Dong Van</th>', out_html)
        # 4. Subsequent cells in tbody must remain <td>
        self.assertIn('<td>6 hours</td>', out_html)
        self.assertIn('<td>$14</td>', out_html)

    def test_stage226_server_side_decision_table_scroll_wrapper_idempotency(self):
        """Stage 226: vg_enhance_content_tables must wrap unwrapped decision tables in .vg-decision-table__scroll idempotently while skipping pre-wrapped and toolkit tables."""
        php_code = """
        $bare = '<p>Intro</p><table class="vg-decision-table"><thead><tr><th>City</th><th>Days</th></tr></thead><tbody><tr><td>Hanoi</td><td>3</td></tr></tbody></table>';
        $once = vg_enhance_content_tables($bare);
        $twice = vg_enhance_content_tables($once);

        $block = '<figure class="wp-block-table"><table><thead><tr><th>A</th><th>B</th></tr></thead><tbody><tr><td>1</td><td>2</td></tr></tbody></table></figure>';
        $block_out = vg_enhance_content_tables($block);

        $toolkit = '<div class="vg-calc-tariffs-table-wrap"><table class="vg-calc-tariffs-table"><thead><tr><th>Site</th><th>Fee</th></tr></thead><tbody><tr><td>Hue</td><td>200k</td></tr></tbody></table></div>';
        $toolkit_out = vg_enhance_content_tables($toolkit);

        echo json_encode([
            'once' => $once,
            'twice' => $twice,
            'block_out' => $block_out,
            'toolkit_out' => $toolkit_out,
        ]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        data = json.loads(res.stdout)
        self.assertEqual(data['once'].count('vg-decision-table__scroll'), 1)
        self.assertIn('<div class="vg-decision-table__scroll" tabindex="0"><table', data['once'])
        self.assertEqual(data['once'], data['twice'], "vg_enhance_content_tables must be strictly idempotent")
        self.assertEqual(data['block_out'].count('vg-decision-table__scroll'), 0, "wp-block-table must not be double-wrapped")
        self.assertEqual(data['toolkit_out'].count('vg-decision-table__scroll'), 0, "toolkit tables must remain untouched")

    def test_contextual_fallback_alt_on_content_images(self):
        """vg_enhance_content_images must provide contextual fallback alt text when missing or empty."""
        php_code = """
        $post = new WP_Post();
        $post->post_title = 'Ha Long Bay Cruise Guide';
        $GLOBALS['post'] = $post;

        $input_html = '<div>' .
            '<img src="/assets/images/halong-bay.jpg">' .
            '<img src="/assets/images/titov-island.jpg" alt="">' .
            '<img src="/assets/images/sung-sot-cave.jpg" alt="Interior stalactites of Sung Sot Cave">' .
            '</div>';

        $output = vg_enhance_content_images($input_html);
        echo json_encode(['html' => $output]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out_html = json.loads(res.stdout)['html']

        # The image without alt must now have an alt derived contextually
        self.assertNotIn('<img src="/assets/images/halong-bay.jpg">', out_html)
        self.assertIn('alt="Halong Bay - VietnamGuide"', out_html)
        # The image with empty alt="" must also be populated
        self.assertNotIn('alt=""', out_html)
        self.assertIn('alt="Titov Island - VietnamGuide"', out_html)
        # The image with existing non-empty alt must be preserved verbatim
        self.assertIn('alt="Interior stalactites of Sung Sot Cave"', out_html)

    def test_robots_txt_ai_crawler_directives_no_llms_txt_header(self):
        """Robots.txt must NOT emit non-standard LLMs-Txt: lines while preserving valid AI crawler directives."""
        php_code = """
        $initial = "User-agent: *\\nDisallow: /wp-admin/\\n";
        $robots = vg_add_ai_crawler_directives($initial, true);
        echo json_encode(['robots' => $robots]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        robots_txt = json.loads(res.stdout)['robots']

        # Non-standard directives must be removed
        self.assertNotIn('LLMs-Txt:', robots_txt, "robots.txt must NOT contain non-standard 'LLMs-Txt:' header")
        self.assertNotIn('LLMs-Full-Txt:', robots_txt, "robots.txt must NOT contain non-standard 'LLMs-Full-Txt:' header")

        # Valid AI user-agents must be defined (including AI search/retrieval crawlers)
        self.assertIn('User-agent: GPTBot', robots_txt)
        self.assertIn('User-agent: OAI-SearchBot', robots_txt)
        self.assertIn('User-agent: ChatGPT-User', robots_txt)
        self.assertIn('User-agent: ClaudeBot', robots_txt)
        self.assertIn('User-agent: Claude-SearchBot', robots_txt)
        self.assertIn('User-agent: PerplexityBot', robots_txt)
        self.assertIn('User-agent: Perplexity-User', robots_txt)
        self.assertIn('User-agent: Google-Extended', robots_txt)
        self.assertIn('User-agent: Applebot-Extended', robots_txt)
        self.assertIn('Allow: /', robots_txt)

        # Virtual rewrite endpoints for /llms.txt and /llms-full.txt must exist in guide-aio.php
        with open(GUIDE_AIO_PHP, 'r', encoding='utf-8') as f:
            aio_src = f.read()
        self.assertIn('llms.txt', aio_src, "guide-aio.php must handle /llms.txt virtual endpoint")
        self.assertIn('llms-full.txt', aio_src, "guide-aio.php must handle /llms-full.txt virtual endpoint")

    def test_internal_link_graph_zero_orphan_routes(self):
        """Internal link graph must contain 282 valid routes with 0 orphans and strict SHA-256 byte parity."""
        # 1. File parity check
        with open(ROUTE_REGISTRY_JSON, 'rb') as f1, open(THEME_REGISTRY_JSON, 'rb') as f2:
            h1 = hashlib.sha256(f1.read()).hexdigest()
            h2 = hashlib.sha256(f2.read()).hexdigest()
        self.assertEqual(h1, h2, "ops/route_registry.json and inc/guide-route-registry.json must have 100% SHA-256 byte parity")

        # 2. Total route count
        self.assertGreaterEqual(len(self.routes), 282, "Registry must contain at least 282 canonical routes")

        # 3. Graph connectivity and orphan check
        valid_parents = {'destinations', 'itineraries', 'compare', 'plan'}

        orphans = []
        for r in self.routes:
            path = r.get('path', '')
            parent = r.get('parent')

            if not path:
                orphans.append(f"Invalid empty path in route: {r}")
            elif parent not in valid_parents:
                orphans.append(f"Orphan route without valid parent category: {path} (parent={parent})")

        self.assertEqual(len(orphans), 0, f"Found orphan routes in internal link graph: {orphans}")

    def test_agentic_accessibility_tree(self):
        """Interactive components must declare role=status, aria-live=polite, aria-pressed, and level-3 headings."""
        # 1. Interactive map
        with open(INTERACTIVE_MAP_PHP, 'r', encoding='utf-8') as f:
            map_code = f.read()
        self.assertIn('role="heading" aria-level="3"', map_code, "Interactive map title must use aria-level=3")
        self.assertIn('id="vg-map-aria-status"', map_code)
        self.assertIn('role="status"', map_code)
        self.assertIn('aria-live="polite"', map_code)
        self.assertIn('<noscript>', map_code, "Interactive map must provide <noscript> accessible fallback")
        self.assertIn('<th scope="row">', map_code, "<noscript> table must have <th scope='row'> headers")
        # Ensure SVG map is not aria-hidden and SVG pins have keyboard tabindex="0", role="button", and aria-label
        self.assertNotIn('<svg class="vg-map-svg" viewBox="0 0 320 540" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">', map_code)
        self.assertIn('class="vg-map-pin-group', map_code)
        self.assertIn('tabindex="0" role="button"', map_code)
        interactive_js = (THEME_DIR / 'assets' / 'js' / 'guide-interactive.js').read_text(encoding='utf-8')
        self.assertIn("e.key === 'ArrowRight' || e.key === 'ArrowLeft'", interactive_js)

        # 2. Photo dispatch
        with open(PHOTO_DISPATCH_PHP, 'r', encoding='utf-8') as f:
            dispatch_code = f.read()
        self.assertIn('role="heading" aria-level="3"', dispatch_code, "Photo dispatch title must use aria-level=3")
        self.assertIn('id="vg-dispatch-aria-status"', dispatch_code)
        self.assertIn('role="status"', dispatch_code)
        self.assertIn('aria-live="polite"', dispatch_code)

        # 3. Visa checker
        with open(VISA_CHECKER_PHP, 'r', encoding='utf-8') as f:
            visa_code = f.read()
        self.assertIn('role="heading" aria-level="3"', visa_code, "Visa checker title must use aria-level=3")
        self.assertIn('aria-pressed=', visa_code, "Visa checker entry mode buttons must declare aria-pressed")
        self.assertIn('id="vg-vc-results"', visa_code)
        self.assertIn('role="status"', visa_code)
        self.assertIn('aria-live="polite"', visa_code)

        # 4. Cost calculator
        with open(COST_CALC_PHP, 'r', encoding='utf-8') as f:
            calc_code = f.read()
        self.assertIn('role="heading" aria-level="3"', calc_code, "Cost calculator title must use aria-level=3")
        self.assertIn('id="vg-calc-aria-status" class="screen-reader-text" role="status" aria-live="polite"', calc_code)
        self.assertIn('class="vg-calc-results"', calc_code)
        self.assertIn('aria-pressed=', calc_code, "Cost calculator buttons/pills must declare aria-pressed")

        # Invariant: 0 <h2> tags across all interactive components
        for comp_name, src in [('map', map_code), ('dispatch', dispatch_code), ('visa', visa_code), ('calc', calc_code)]:
            h2_matches = re.findall(r'<h2\b', src, re.IGNORECASE)
            self.assertEqual(len(h2_matches), 0, f"{comp_name} must have 0 <h2> tags")

    def test_template_parts_guide_page_semantics_and_cwv(self):
        """guide-page.php must render semantic HTML breadcrumbs matching JSON-LD, guard against duplicate breadcrumbs, and set fetchpriority=high on hero."""
        with open(GUIDE_PAGE_PHP, 'r', encoding='utf-8') as f:
            gp_code = f.read()

        # Semantic breadcrumbs + deduplication guard when $heroHtml already contains a Breadcrumb nav
        self.assertIn('stripos($heroHtml, \'aria-label="Breadcrumb\') === false', gp_code)
        self.assertIn('class="vg-guide-breadcrumb"', gp_code)
        self.assertIn('aria-label="<?php esc_attr_e(\'Breadcrumbs\', \'vietnamguide-premium\'); ?>"', gp_code)
        self.assertIn('class="vg-breadcrumbs-list"', gp_code)
        self.assertIn('class="vg-breadcrumb-item"', gp_code)

        # Horizontal flex list styling for .vg-breadcrumbs-list in guide-experience.css
        with open(GUIDE_EXP_CSS, 'r', encoding='utf-8') as f:
            css_code = f.read()
        self.assertIn('.vg-breadcrumbs-list', css_code)
        self.assertIn('list-style: none', css_code)

        # LCP Hero fetchpriority
        self.assertIn('fetchpriority="high"', gp_code, "Hero cover image must have fetchpriority='high' for CWV LCP optimization")

    def test_serp_title_and_description_golden_window_100_percent(self):
        """All 282 routes must have titles <= 60 chars and meta descriptions strictly within the 147-157 char Google SERP Golden Window."""
        title_violations = []
        desc_violations = []
        for r in self.routes:
            path = r.get('path', '')
            title = r.get('title', '')
            desc = r.get('description', '')
            if not (1 <= len(title) <= 60):
                title_violations.append((path, len(title), title))
            if not (147 <= len(desc) <= 157):
                desc_violations.append((path, len(desc), desc))

        self.assertEqual(len(title_violations), 0, f"Found route titles exceeding 60 chars: {title_violations}")
        self.assertEqual(len(desc_violations), 0, f"Found route descriptions outside 147-157 char Golden Window: {desc_violations}")

    def test_guide_context_object_caching_contract(self):
        """vg_build_guide_context must cache its derived route context via wp_cache_get / wp_cache_set in group vietnamguide_context."""
        with open(GUIDE_CONTEXT_PHP, 'r', encoding='utf-8') as f:
            ctx_code = f.read()
        self.assertIn("wp_cache_get($cacheKey, 'vietnamguide_context'", ctx_code)
        self.assertIn("wp_cache_set($cacheKey, $context, 'vietnamguide_context'", ctx_code)

    def test_canonical_registry_title_description_and_schema_headline_sync(self):
        """Canonical registry title (<=60 chars) and Golden Window description (147-157 chars) must override stale Rank Math DB values across document title, meta description, OpenGraph, and JSON-LD schema."""
        php_code = r"""
$_SERVER['REQUEST_URI'] = '/destinations/mang-den-travel-guide/';
$p = new WP_Post();
$p->ID = 777;
$p->post_type = 'page';
$p->post_name = 'mang-den-travel-guide';
$p->post_title = 'Mang Den Travel Guide 2026: Cool Highland Pines, Waterfalls & Kon Tum';
$GLOBALS['post'] = $p;

$filtered_doc_title = apply_filters('pre_get_document_title', 'Stale Long Title From Database Exceeding Sixty Characters');
$filtered_rm_title  = apply_filters('rank_math/frontend/title', 'Stale Rank Math Title');
$filtered_og_title  = apply_filters('rank_math/opengraph/facebook/title', 'Stale OG Title');
$filtered_rm_desc   = apply_filters('rank_math/frontend/description', 'Stale short description.');
$filtered_tw_desc   = apply_filters('rank_math/opengraph/twitter/description', 'Stale twitter description.');

$mock_json_ld = [
    'WebPage' => [
        '@type'        => 'WebPage',
        'name'         => 'Stale WebPage Name',
        'description'  => 'Stale WebPage Desc',
        'dateModified' => '2024-01-01T00:00:00+07:00',
    ],
    'richSnippet' => [
        '@type'        => 'Article',
        'headline'     => 'Stale Article Headline',
        'description'  => 'Stale Article Description',
        'dateModified' => '2024-01-01T00:00:00+07:00',
    ],
];
$filtered_schema = apply_filters('rank_math/json_ld', $mock_json_ld, null);

echo json_encode([
    'doc_title' => $filtered_doc_title,
    'rm_title'  => $filtered_rm_title,
    'og_title'  => $filtered_og_title,
    'rm_desc'   => $filtered_rm_desc,
    'tw_desc'   => $filtered_tw_desc,
    'schema'    => $filtered_schema,
]);
"""
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out = json.loads(res.stdout)

        mang_den_record = next(
            r for r in self.routes if r.get('path') == 'destinations/mang-den-travel-guide'
        )
        expected_title = mang_den_record['title']
        expected_desc = mang_den_record['description']
        expected_lastmod = f"{mang_den_record['last_reviewed']}T12:00:00+07:00"

        self.assertEqual(out['doc_title'], expected_title)
        self.assertEqual(out['rm_title'], expected_title)
        self.assertEqual(out['og_title'], expected_title)
        self.assertLessEqual(len(out['rm_title']), 60)

        self.assertEqual(out['rm_desc'], expected_desc)
        self.assertEqual(out['tw_desc'], expected_desc)
        self.assertTrue(147 <= len(out['rm_desc']) <= 157)

        self.assertEqual(out['schema']['richSnippet']['headline'], expected_title)
        self.assertEqual(out['schema']['richSnippet']['description'], expected_desc)
        self.assertEqual(out['schema']['WebPage']['name'], expected_title)
        self.assertEqual(out['schema']['WebPage']['description'], expected_desc)
        self.assertEqual(out['schema']['WebPage']['dateModified'], expected_lastmod)

    def test_sitemap_lastmod_sync_with_registry(self):
        """XML Sitemap entries (Rank Math and WP Core) must synchronize lastmod with canonical registry last_reviewed."""
        php_code = r"""
$rm_entry = [
    'loc' => 'https://vietnamguide.net/destinations/mang-den-travel-guide/',
    'mod' => '2025-01-01T00:00:00+00:00',
];
$filtered_rm = apply_filters('rank_math/sitemap/entry', $rm_entry, 'post', null);

$p = new WP_Post();
$p->ID = 777;
$p->post_name = 'destinations/mang-den-travel-guide';
$GLOBALS['post'] = $p;
$wp_entry = [
    'loc'     => 'https://vietnamguide.net/destinations/mang-den-travel-guide/',
    'lastmod' => '2025-01-01T00:00:00+00:00',
];
$filtered_wp = apply_filters('wp_sitemaps_posts_entry', $wp_entry, $p, 'page');

echo json_encode([
    'rm_mod'     => $filtered_rm['mod'],
    'wp_lastmod' => $filtered_wp['lastmod'],
]);
"""
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out = json.loads(res.stdout)
        mang_den_record = next(
            r for r in self.routes if r.get('path') == 'destinations/mang-den-travel-guide'
        )
        expected_lastmod = f"{mang_den_record['last_reviewed']}T12:00:00+07:00"
        self.assertEqual(out['rm_mod'], expected_lastmod)
        self.assertEqual(out['wp_lastmod'], expected_lastmod)

    def test_travel_clusters_registry_all_12_clusters(self):
        """All 12 travel clusters in vg_get_travel_clusters_registry() must be defined with valid schemas, geo coordinates, and journey links."""
        php_code = """
        $clusters = vg_get_travel_clusters_registry();
        echo json_encode([
            'keys'     => array_keys($clusters),
            'clusters' => $clusters,
        ]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        data = json.loads(res.stdout)
        keys = data['keys']
        clusters = data['clusters']

        expected_12 = [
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
        ]
        self.assertEqual(len(keys), 12, "vg_get_travel_clusters_registry must contain exactly 12 clusters")
        self.assertEqual(keys, expected_12, "Cluster keys must match canonical 12 travel clusters list")

        # Validate 4 new clusters
        new_4 = ['central_highlands', 'phong_nha_caves', 'mekong_delta', 'far_north_frontier']
        for cid in new_4:
            self.assertIn(cid, clusters, f"Cluster {cid} must exist in registry")
            c = clusters[cid]
            self.assertEqual(c['id'], cid)
            self.assertIn('destination_schema', c)
            self.assertIn('trip_schema', c)
            self.assertIn('action_schema', c)
            self.assertIn('journey_links', c)

            # Check geo coordinates in Vietnam bounding box
            geo = c['destination_schema']['geo']
            lat = float(geo['latitude'])
            lon = float(geo['longitude'])
            self.assertTrue(8.0 <= lat <= 24.0, f"{cid} latitude {lat} outside Vietnam bounds [8.0, 24.0]")
            self.assertTrue(102.0 <= lon <= 110.0, f"{cid} longitude {lon} outside Vietnam bounds [102.0, 110.0]")

            # Check journey links
            self.assertGreaterEqual(len(c['journey_links']), 3, f"{cid} must define at least 3 journey links")
            for jl in c['journey_links']:
                self.assertIn('name', jl)
                self.assertIn('url', jl)
                self.assertIn('transit', jl)
                self.assertIn('badge', jl)
                self.assertIn('desc', jl)

        # Validate all 12 clusters
        for cid, c in clusters.items():
            with self.subTest(cluster=cid):
                dest = c['destination_schema']
                self.assertTrue(len(dest.get('name', '')) > 0)
                self.assertTrue(len(dest.get('description', '')) > 0)
                self.assertTrue(dest.get('wikidata', '').startswith('https://www.wikidata.org/wiki/'))
                self.assertTrue(dest.get('wikipedia', '').startswith('https://en.wikipedia.org/wiki/'))
                self.assertGreaterEqual(len(dest.get('attractions', [])), 3)

                trip = c['trip_schema']
                self.assertTrue(len(trip.get('name', '')) > 0)
                self.assertGreaterEqual(len(trip.get('stops', [])), 3)

                action = c['action_schema']
                self.assertTrue(len(action.get('name', '')) > 0)
                self.assertTrue(len(action.get('method', '')) > 0)

    def test_travel_cluster_path_resolution_regional_mapping(self):
        """vg_find_travel_cluster_by_path() must accurately resolve regional routes to their regional clusters rather than national fallback."""
        test_routes = [
            # 4 New clusters
            ('destinations/da-lat-travel-guide', 'central_highlands'),
            ('destinations/mang-den-travel-guide', 'central_highlands'),
            ('destinations/where-to-stay-in-buon-ma-thuot', 'central_highlands'),
            ('destinations/where-to-stay-in-pleiku', 'central_highlands'),
            ('destinations/where-to-stay-in-kon-tum', 'central_highlands'),
            ('destinations/where-to-stay-in-bao-loc', 'central_highlands'),
            ('destinations/phong-nha-travel-guide', 'phong_nha_caves'),
            ('destinations/where-to-stay-in-dong-hoi', 'phong_nha_caves'),
            ('plan/phong-nha-cave-treks', 'phong_nha_caves'),
            ('destinations/mekong-delta-travel-guide', 'mekong_delta'),
            ('destinations/where-to-stay-in-can-tho', 'mekong_delta'),
            ('destinations/where-to-stay-in-chau-doc', 'mekong_delta'),
            ('destinations/where-to-stay-in-ben-tre', 'mekong_delta'),
            ('destinations/where-to-stay-in-ca-mau', 'mekong_delta'),
            ('destinations/where-to-stay-in-ha-tien', 'mekong_delta'),
            ('plan/vietnam-to-cambodia-boat-guide', 'mekong_delta'),
            ('destinations/cao-bang-travel-guide', 'far_north_frontier'),
            ('destinations/ba-be-lake-travel-guide', 'far_north_frontier'),
            ('destinations/where-to-stay-in-mai-chau', 'far_north_frontier'),
            ('destinations/where-to-stay-in-bac-ha', 'far_north_frontier'),
            ('destinations/where-to-stay-in-dien-bien-phu', 'far_north_frontier'),
            ('itineraries/northeast-vietnam-itinerary', 'far_north_frontier'),
            # Existing regional clusters
            ('destinations/hanoi-travel-guide', 'northern_triangle'),
            ('destinations/hanoi-old-quarter-walking-tour', 'northern_triangle'),
            ('destinations/ha-long-bay-travel-guide', 'ha_long_bay'),
            ('destinations/cat-ba-island-guide', 'ha_long_bay'),
            ('destinations/ninh-binh-travel-guide', 'ninh_binh'),
            ('destinations/trang-an-boat-tour-guide', 'ninh_binh'),
            ('destinations/da-nang-travel-guide', 'central_heritage'),
            ('destinations/hoi-an-ancient-town-guide', 'central_heritage'),
            ('destinations/hue-imperial-city-guide', 'central_heritage'),
            ('destinations/ho-chi-minh-city-travel-guide', 'southern_delta'),
            ('destinations/saigon-street-food-guide', 'southern_delta'),
            ('destinations/cu-chi-tunnels-guide', 'southern_delta'),
            ('destinations/sapa-travel-guide', 'northern_highlands'),
            ('destinations/ha-giang-loop-planning-guide', 'northern_highlands'),
            ('destinations/mu-cang-chai-travel-guide', 'northern_highlands'),
            ('destinations/pu-luong-travel-guide', 'northern_highlands'),
            ('destinations/phu-quoc-travel-guide', 'coastal_islands'),
            ('destinations/con-dao-travel-guide', 'coastal_islands'),
            ('destinations/nha-trang-travel-guide', 'coastal_islands'),
            ('destinations/quy-nhon-travel-guide', 'coastal_islands'),
            ('destinations/mui-ne-travel-guide', 'coastal_islands'),
            # Valid national circuit fallbacks
            ('plan/vietnam-travel-guide', 'national_circuit'),
            ('plan/vietnam-evisa-guide', 'national_circuit'),
            ('plan/sim-esim-vietnam', 'national_circuit'),
            ('itineraries/10-days-in-vietnam', 'national_circuit'),
        ]

        php_code = """
        $tests = """ + json.dumps([r[0] for r in test_routes]) + """;
        $results = [];
        foreach ($tests as $t) {
            $cl = vg_find_travel_cluster_by_path($t);
            $results[$t] = $cl['id'] ?? 'unknown';
        }
        echo json_encode($results);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        mapped = json.loads(res.stdout)

        for path, expected_cluster in test_routes:
            with self.subTest(route=path):
                self.assertEqual(
                    mapped.get(path),
                    expected_cluster,
                    f"Route {path} should map to {expected_cluster}, got {mapped.get(path)}",
                )

    def test_schema_org_json_ld_tourist_destination_and_trip_entities(self):
        """Schema.org JSON-LD output must include TouristDestination, TouristTrip, TravelAction, containedInPlace, geo, includesAttraction, and ImageObject with width >= 1200px."""
        sample_routes = [
            'destinations/da-lat-travel-guide',
            'destinations/phong-nha-travel-guide',
            'destinations/mekong-delta-travel-guide',
            'destinations/cao-bang-travel-guide',
            'destinations/hanoi-travel-guide',
        ]
        for route_path in sample_routes:
            with self.subTest(route=route_path):
                php_code = f"""
                $route = '/{route_path}/';
                $post = new WP_Post();
                $post->post_name = '{route_path}';
                $post->post_title = 'Travel Guide';
                $GLOBALS['post'] = $post;
                $_SERVER['REQUEST_URI'] = $route;

                $initial_data = [
                    '@context' => 'https://schema.org',
                    '@graph'   => [
                        [
                            '@type' => 'Article',
                            '@id'   => 'https://vietnamguide.net' . $route . '#article',
                            'headline' => 'Sample Article',
                        ],
                        [
                            '@type' => 'WebPage',
                            '@id'   => 'https://vietnamguide.net' . $route . '#webpage',
                            'name'  => 'Sample Page',
                        ],
                    ],
                ];

                $enriched = apply_filters('rank_math/json_ld', $initial_data, null);
                echo json_encode($enriched);
                """
                res = _run_php(php_code)
                self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
                data = json.loads(res.stdout)
                graph = data.get('@graph', [])

                # 1. TouristDestination
                dest_nodes = [n for n in graph if n.get('@type') == 'TouristDestination']
                self.assertTrue(len(dest_nodes) >= 1, "Must contain TouristDestination node")
                dest = dest_nodes[0]
                self.assertIn('containedInPlace', dest)
                self.assertIn('geo', dest)
                self.assertEqual(dest['geo'].get('@type'), 'GeoCoordinates')
                lat = float(dest['geo']['latitude'])
                lon = float(dest['geo']['longitude'])
                self.assertTrue(8.0 <= lat <= 24.0, f"Latitude {lat} out of bounds")
                self.assertTrue(102.0 <= lon <= 110.0, f"Longitude {lon} out of bounds")

                self.assertIn('includesAttraction', dest)
                self.assertGreaterEqual(len(dest['includesAttraction']), 1)
                for attr in dest['includesAttraction']:
                    self.assertEqual(attr.get('@type'), 'TouristAttraction')
                    self.assertIsNotNone(attr.get('name'))

                # 2. TouristTrip and TravelAction must NOT be emitted on /destinations/*
                self.assertEqual(len([n for n in graph if n.get('@type') == 'TouristTrip']), 0)
                self.assertEqual(len([n for n in graph if n.get('@type') == 'TravelAction']), 0)

                # 3. Article image resolves to #primaryimage ImageObject >= 1200px
                art_nodes = [n for n in graph if n.get('@type') == 'Article']
                self.assertTrue(len(art_nodes) >= 1)
                article = art_nodes[0]
                img_ref = article.get('image')
                self.assertIsNotNone(img_ref)
                img_id = img_ref.get('@id') if isinstance(img_ref, dict) else None
                img_obj = next((n for n in graph if n.get('@id') == img_id), img_ref)
                self.assertEqual(img_obj.get('@type'), 'ImageObject')
                self.assertGreaterEqual(int(img_obj.get('width', 0)), 1200)

                # 5. Linkage via about property
                self.assertIn('about', article)
                about_list = article['about'] if isinstance(article['about'], list) else [article['about']]
                about_ids = [a.get('@id') for a in about_list if isinstance(a, dict)]
                self.assertIn(dest['@id'], about_ids)

    def test_tri_file_registry_synchronization_and_sha256_parity(self):
        """Registry tri-file parity check across ops/route_registry.json, inc/guide-route-registry.json, and inc/guide-rollout.php."""
        parity_ok = compile_route_registry(ROUTE_REGISTRY_JSON, THEME_REGISTRY_JSON, THEME_ROLLOUT_PHP, check_only=True)
        self.assertTrue(parity_ok, "Tri-file registry must have 100% SHA-256 byte parity")

        audit_res = audit_registry_parity(REPO_ROOT)
        self.assertTrue(audit_res['passed'], f"Parity audit failed: {audit_res.get('errors')}")

    def test_route_registry_empirical_signal_density_threshold(self):
        """Route registry must maintain empirical signal density >= 98% (current 100% verified across 282/282 routes)."""
        rep = audit_route_registry(ROUTE_REGISTRY_JSON)
        self.assertGreaterEqual(rep['route_count'], 282, "Must audit at least 282 routes")
        self.assertGreaterEqual(rep['empirical_coverage_pct'], 98.0, "Empirical density must be >= 98.0%")
        self.assertEqual(rep['empirical_coverage_pct'], 100.0, "Empirical density must be 100.0%")
        self.assertEqual(rep['empirical_counts']['any_empirical_signal'], rep['route_count'], "All canonical routes must have empirical signals")
        self.assertEqual(len(rep['invalid_date_routes']), 0, "No invalid dates allowed")
        self.assertEqual(len(rep['stale_routes']), 0, "No stale routes allowed")
        self.assertEqual(len(rep['title_violations']), 0, "No title violations allowed")
        self.assertEqual(len(rep['description_violations']), 0, "No description violations allowed")

    def test_cluster_aware_discover_image_object_and_exact_dimensions(self):
        """Discover ImageObject must resolve cluster-specific self-hosted >=1200x675px assets with exact natural dimensions."""
        expected_cases = [
            ('destinations/sapa-travel-guide', 'editorial-2026/sapa-rice-terraces.jpg', 1260, 681),
            ('destinations/da-lat-travel-guide', 'editorial-2026/da-lat-xuan-huong-lake.jpg', 1260, 681),
            ('destinations/phong-nha-travel-guide', 'editorial-2026/phong-nha-son-river.jpg', 1280, 720),
            ('destinations/mekong-delta-travel-guide', 'editorial-2026/mekong-delta-can-tho.jpg', 1260, 681),
            ('destinations/cao-bang-travel-guide', 'editorial-2026/ha-giang-tu-san-canyon.jpg', 1260, 681),
            ('destinations/phu-quoc-travel-guide', 'editorial-2026/phu-quoc-kem-beach.jpg', 1600, 1066),
        ]
        for uri_path, expected_file, exp_w, exp_h in expected_cases:
            with self.subTest(uri_path=uri_path):
                php_code = f"""
                require_once '{(REPO_ROOT / "wordpress/wp-content/themes/vietnamguide-premium/inc/image-dimensions.php").as_posix()}';
                $slug = basename('{uri_path}');
                $post = new WP_Post();
                $post->ID = 700;
                $post->post_name = $slug;
                $GLOBALS['post'] = $post;
                $GLOBALS['vg_queried_id'] = 700;
                $GLOBALS['vg_permalinks'][700] = 'https://vietnamguide.net/{uri_path}/';
                $_SERVER['REQUEST_URI'] = '/{uri_path}/';

                $initial_data = [
                    '@context' => 'https://schema.org',
                    '@graph'   => [
                        [
                            '@type' => 'Article',
                            '@id'   => 'https://vietnamguide.net/{uri_path}/#article',
                            'headline' => 'Sample Article',
                        ],
                        [
                            '@type' => 'WebPage',
                            '@id'   => 'https://vietnamguide.net/{uri_path}/#webpage',
                            'name'  => 'Sample Page',
                        ],
                    ],
                ];
                $enriched = apply_filters('rank_math/json_ld', $initial_data, null);
                echo json_encode($enriched);
                """
                res = _run_php(php_code)
                self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
                data = json.loads(res.stdout)
                graph = data.get('@graph', [])
                article = next(n for n in graph if n.get('@type') == 'Article')
                webpage = next(n for n in graph if n.get('@type') == 'WebPage')
                dest = next(n for n in graph if n.get('@type') == 'TouristDestination')

                img_ref = article.get('image', {})
                img = next((n for n in graph if n.get('@id') == img_ref.get('@id')), img_ref)
                self.assertTrue(img.get('url', '').endswith(expected_file), f"Expected {expected_file}, got {img.get('url')}")
                self.assertEqual(img.get('width'), exp_w)
                self.assertEqual(img.get('height'), exp_h)
                self.assertTrue(len(img.get('caption', '')) > 10)
                self.assertEqual(webpage.get('primaryImageOfPage', {}).get('@id'), img.get('@id'))
                self.assertEqual(dest.get('image', {}).get('@id'), img.get('@id'))

    def test_expanded_faq_schema_coverage_and_zero_deprecated_howto(self):
        """Regional cluster hubs with authored Markdown FAQs emit valid FAQPage nodes via SSOT, and deprecated HowTo is removed (Stage 229)."""
        faq_slugs = [
            'destinations/hanoi-travel-guide',
            'destinations/ho-chi-minh-city-travel-guide',
            'destinations/da-lat-travel-guide',
            'destinations/phong-nha-travel-guide',
            'destinations/sapa-travel-guide',
            'destinations/ha-giang-loop-planning-guide',
            'destinations/ninh-binh-travel-guide',
            'destinations/ha-long-bay-travel-guide',
            'destinations/da-nang-travel-guide',
            'destinations/hoi-an-ancient-town-guide',
            'destinations/hue-imperial-city-guide',
            'destinations/phu-quoc-travel-guide',
            'plan/vietnam-evisa',
            'plan/vietnam-airport-arrival-checklist',
        ]
        php_code = f"""
        $faq_paths = {json.dumps(faq_slugs)};
        $faq_results = [];
        foreach ($faq_paths as $p) {{
            $node = vg_get_page_faq_schema($p, "https://vietnamguide.net/{{$p}}/");
            $faq_results[$p] = is_array($node) ? count($node['mainEntity'] ?? []) : 0;
        }}
        echo json_encode([
            'faq' => $faq_results,
            'has_howto_fn' => function_exists('vg_get_page_howto_schema'),
            'has_curated_faq_fn' => function_exists('vg_get_curated_faq_items'),
        ]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out = json.loads(res.stdout)
        self.assertFalse(out['has_howto_fn'], "Deprecated vg_get_page_howto_schema() must be removed (Stage 229)")
        self.assertFalse(out['has_curated_faq_fn'], "Duplicated PHP vg_get_curated_faq_items() must be removed (Stage 229)")
        for p, count in out['faq'].items():
            self.assertGreaterEqual(count, 2, f"SSOT Markdown FAQPage for {p} must have >= 2 Q&As, got {count}")

    def test_aio_llms_txt_documents_all_12_regional_travel_clusters(self):
        """inc/guide-aio.php must document all 12 regional travel clusters in /llms.txt and /llms-full.txt."""
        aio_php = (REPO_ROOT / 'wordpress/wp-content/themes/vietnamguide-premium/inc/guide-aio.php').read_text(encoding='utf-8')
        self.assertIn('## Regional Travel Clusters (12 Geographic Corridors)', aio_php)
        self.assertIn('### 1.8 Regional Geographic Profiles (12 Canonical Travel Clusters)', aio_php)
        for cluster_marker in ['Cluster 1 —', 'Cluster 6 —', 'Cluster 7 —', 'Cluster 10 —', 'Cluster 12 —']:
            self.assertIn(cluster_marker, aio_php)

    def test_rank_math_head_json_ld_buffer_restores_native_types_and_unescaped_entities(self):
        """rank_math/head priority 89/91 output buffering must undo Rank Math's post-filter HTML entity escaping and string coercion."""
        php_code = r"""
        add_action('rank_math/head', static function (): void {
            $polluted_payload = [
                '@context' => 'https://schema.org',
                '@graph'   => [
                    [
                        '@type' => 'ImageObject',
                        '@id'   => 'https://vietnamguide.net/destinations/mang-den-travel-guide/#primaryimage',
                        'url'   => 'https://vietnamguide.net/wp-content/uploads/2026/03/mang-den-pine-forest-kon-tum-vietnam.jpg',
                        'width' => '1280',
                        'height' => '853',
                        'caption' => 'Mang Den Travel Guide 2026: Pine Plateau &amp; Waterfalls',
                    ],
                    [
                        '@type' => 'TouristDestination',
                        '@id'   => 'https://vietnamguide.net/destinations/mang-den-travel-guide/#tourist-destination',
                        'name'  => 'Da Lat &amp; Central Highlands',
                        'publicAccess' => '1',
                        'isAccessibleForFree' => '',
                        'geo'   => [
                            '@type'     => 'GeoCoordinates',
                            'latitude'  => '11.9404',
                            'longitude' => '108.4583',
                        ],
                    ],
                    [
                        '@type' => 'TouristTrip',
                        '@id'   => 'https://vietnamguide.net/destinations/mang-den-travel-guide/#tourist-trip',
                        'itinerary' => [
                            '@type'           => 'ItemList',
                            'numberOfItems'   => '4',
                            'itemListElement' => [
                                [
                                    '@type'    => 'ListItem',
                                    'position' => '1',
                                    'item'     => [
                                        '@type' => 'TouristDestination',
                                        'name'  => 'Da Lat &amp; Pine Plateau',
                                    ],
                                ],
                            ],
                        ],
                    ],
                ],
            ];
            echo '<script type="application/ld+json" class="rank-math-schema">' . wp_json_encode($polluted_payload) . '</script>';
        }, 90);

        ob_start();
        do_action('rank_math/head');
        $rendered_html = ob_get_clean();

        echo json_encode(['html' => $rendered_html]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        rendered_html = json.loads(res.stdout)['html']

        self.assertNotIn('&amp;', rendered_html, "JSON-LD script block must not contain raw &amp; HTML entities")
        match = re.search(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', rendered_html, re.DOTALL)
        self.assertIsNotNone(match, "Rendered rank_math/head output must contain JSON-LD script tag")

        parsed = json.loads(match.group(1))
        graph = parsed['@graph']
        img = graph[0]
        dest = graph[1]
        trip = graph[2]

        self.assertIs(type(img['width']), int)
        self.assertEqual(img['width'], 1280)
        self.assertIs(type(img['height']), int)
        self.assertEqual(img['height'], 853)
        self.assertEqual(img['caption'], 'Mang Den Travel Guide 2026: Pine Plateau & Waterfalls')

        self.assertEqual(dest['name'], 'Da Lat & Central Highlands')
        self.assertIs(dest['publicAccess'], True)
        self.assertIs(dest['isAccessibleForFree'], False)
        self.assertIs(type(dest['geo']['latitude']), float)
        self.assertAlmostEqual(dest['geo']['latitude'], 11.9404)
        self.assertIs(type(dest['geo']['longitude']), float)
        self.assertAlmostEqual(dest['geo']['longitude'], 108.4583)

        self.assertIs(type(trip['itinerary']['numberOfItems']), int)
        self.assertEqual(trip['itinerary']['numberOfItems'], 4)
        self.assertIs(type(trip['itinerary']['itemListElement'][0]['position']), int)
        self.assertEqual(trip['itinerary']['itemListElement'][0]['position'], 1)
        self.assertEqual(trip['itinerary']['itemListElement'][0]['item']['name'], 'Da Lat & Pine Plateau')

    def test_robots_deduplication_when_rank_math_active_and_canonical_ordering(self):
        """When Rank Math is active, wp_head must not emit a duplicate fallback meta robots tag, and rank_math/frontend/robots must enforce canonical directive order."""
        php_code = r"""
        define('RANK_MATH_VERSION', '1.0.230');
        $GLOBALS['vg_is_singular'] = true;
        $GLOBALS['vg_is_404'] = false;
        $GLOBALS['vg_is_search'] = false;

        $rm_robots = apply_filters('rank_math/frontend/robots', [
            'follow' => 'follow',
            'index'  => 'index',
        ]);

        ob_start();
        do_action('wp_head');
        $head_output = ob_get_clean();

        echo json_encode([
            'rm_keys'     => array_keys($rm_robots),
            'rm_values'   => array_values($rm_robots),
            'head_output' => $head_output,
        ]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out = json.loads(res.stdout)

        self.assertEqual(
            out['rm_keys'][:5],
            ['index', 'follow', 'max-snippet', 'max-image-preview', 'max-video-preview'],
            "rank_math/frontend/robots must normalize directive order starting with index, follow",
        )
        self.assertNotIn(
            'name="robots"',
            out['head_output'],
            "wp_head must not emit a duplicate fallback <meta name=\"robots\"> tag when Rank Math is active",
        )

    def test_non_travel_trust_pages_receive_eeat_person_name_and_organization_enrichment(self):
        """Trust and policy pages (/editorial-policy/) must receive full Organization/Person/Article E-E-A-T enrichment and Person.name fallback while omitting TouristDestination/Trip/Action."""
        php_code = r"""
        $_SERVER['REQUEST_URI'] = '/editorial-policy/';
        $post = new WP_Post();
        $post->ID = 901;
        $post->post_name = 'editorial-policy';
        $post->post_title = 'VietnamGuide Editorial Policy & Independent Standards';
        $GLOBALS['post'] = $post;

        $initial_data = [
            '@context' => 'https://schema.org',
            '@graph'   => [
                [
                    '@type' => 'Organization',
                    '@id'   => 'https://vietnamguide.net/#organization',
                    'name'  => 'VietnamGuide.net',
                ],
                [
                    '@type' => 'WebPage',
                    '@id'   => 'https://vietnamguide.net/editorial-policy/#webpage',
                    'url'   => 'https://vietnamguide.net/editorial-policy/',
                ],
                [
                    '@type' => 'Person',
                    '@id'   => 'https://vietnamguide.net/editorial-policy/#author',
                ],
                [
                    '@type'  => 'Article',
                    '@id'    => 'https://vietnamguide.net/editorial-policy/#richSnippet',
                    'author' => [
                        '@id' => 'https://vietnamguide.net/editorial-policy/#author',
                    ],
                ],
            ],
        ];

        $enriched = apply_filters('rank_math/json_ld', $initial_data, null);
        echo json_encode($enriched);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        data = json.loads(res.stdout)
        graph = data['@graph']
        types = [n.get('@type') for n in graph]

        self.assertNotIn('TouristDestination', types)
        self.assertNotIn('TouristTrip', types)
        self.assertNotIn('TravelAction', types)
        self.assertNotIn('Person', types)

        org = next(n for n in graph if n.get('@type') == 'Organization')
        self.assertEqual(org.get('publishingPrinciples'), 'https://vietnamguide.net/editorial-policy/')
        self.assertEqual(org.get('correctionsPolicy'), 'https://vietnamguide.net/source-update-policy/')
        self.assertIn('knowsAbout', org)

        webpage = next(n for n in graph if n.get('@type') == 'WebPage')
        self.assertTrue(str(webpage.get('reviewedBy', {}).get('@id', '')).endswith('#organization'))

        article = next(n for n in graph if n.get('@type') == 'Article')
        self.assertTrue(str(article.get('author', {}).get('@id', '')).endswith('#organization'))
        self.assertTrue(str(article.get('publisher', {}).get('@id', '')).endswith('#organization'))
        self.assertNotIn('reviewedBy', article)
        self.assertNotIn('breadcrumb', article)
        img_id = article['image'].get('@id')
        img_obj = next(n for n in graph if n.get('@id') == img_id)
        self.assertGreaterEqual(img_obj.get('width', 0), 1200)

    def test_lcp_hero_image_preloading_contract(self):
        """Stage 223: wp_head must prioritize home-hero.webp on static front page (even when is_singular() is true), emit responsive imagesrcset for editorial-2026 heroes, and vg_enhance_content_images must inject 768w srcset only for >=1100px editorial-2026 images."""
        seo_src = (THEME_INC / 'seo-runtime.php').read_text(encoding='utf-8')

        # Static front-page preload branch MUST precede is_singular() so WordPress static front page is never shadowed
        idx_front = seo_src.find('if (is_front_page() || is_home())')
        idx_sing = seo_src.find('elseif (is_singular())', idx_front)
        self.assertGreater(idx_front, 0, "Front-page preload check must exist in guide-seo.php")
        self.assertGreater(idx_sing, idx_front, "is_front_page() preload must run BEFORE is_singular() to avoid static front-page shadowing")
        self.assertIn("home-hero.webp", seo_src, "guide-seo.php must preload home-hero.webp on front page for CWV LCP optimization")
        self.assertIn('<link rel="preload" as="image" type="image/webp"', seo_src)
        self.assertIn('<link rel="preload" as="image" href="', seo_src)
        self.assertIn('fetchpriority="high"', seo_src)

        # Runtime verification of static front-page preload, singular hero preload, + responsive editorial-2026 srcset helper & content filter
        php_code = r"""
        $GLOBALS['vg_is_front_page'] = true;
        $GLOBALS['vg_is_singular'] = true;
        $_SERVER['REQUEST_URI'] = '/';
        ob_start();
        do_action('wp_head');
        $front_head = ob_get_clean();

        $GLOBALS['vg_is_front_page'] = false;
        $GLOBALS['vg_is_singular'] = true;
        $_SERVER['REQUEST_URI'] = '/destinations/hanoi-travel-guide/';
        $post = new WP_Post();
        $post->ID = 42;
        $post->post_name = 'hanoi-travel-guide';
        $post->post_content = '<div class="vg-guide-hero"><img class="wp-block-cover__image-background" src="https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg" alt="Hanoi"></div>';
        $GLOBALS['post'] = $post;
        ob_start();
        do_action('wp_head');
        $singular_head = ob_get_clean();

        $srcset_1600 = vg_build_editorial_responsive_srcset('https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg', 1600);
        $srcset_870  = vg_build_editorial_responsive_srcset('https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-old-quarter-street.jpg', 870);
        $srcset_768w = vg_build_editorial_responsive_srcset('https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake-768w.jpg', 1600);
        $srcset_ext  = vg_build_editorial_responsive_srcset('https://vietnamguide.net/wp-content/themes/vietnamguide-premium/assets/images/ha-long-bay-vietnam-hero.jpg', 1920);
        $webp_1600   = vg_build_editorial_responsive_srcset('https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg', 1600, true);
        $webp_870    = vg_build_editorial_responsive_srcset('https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-old-quarter-street.jpg', 870, true);

        $sample_html = '<div class="vg-guide-hero"><img class="wp-block-cover__image-background" src="https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg" alt="Hanoi"></div>'
            . '<figure><img src="https://vietnamguide.net/wp-content/uploads/editorial-2026/phu-quoc-kem-beach.jpg" alt="Phu Quoc"></figure>'
            . '<figure><img src="https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-old-quarter-street.jpg" alt="Old Quarter"></figure>';
        $enhanced = vg_enhance_content_images($sample_html);
        $enhanced_twice = vg_enhance_content_images($enhanced);

        echo json_encode([
            'front_has_webp_preload' => str_contains($front_head, 'home-hero.webp'),
            'front_has_wrong_halong' => str_contains($front_head, 'rel="preload" as="image" href="https://vietnamguide.net/wp-content/themes/vietnamguide-premium/assets/images/ha-long-bay-vietnam-hero.jpg"'),
            'singular_head'          => $singular_head,
            'srcset_1600'            => $srcset_1600,
            'srcset_870'             => $srcset_870,
            'srcset_768w'            => $srcset_768w,
            'srcset_ext'             => $srcset_ext,
            'webp_1600'              => $webp_1600,
            'webp_870'               => $webp_870,
            'enhanced'               => $enhanced,
            'picture_count_once'     => substr_count($enhanced, '<picture class="vg-picture">'),
            'picture_count_twice'    => substr_count($enhanced_twice, '<picture class="vg-picture">'),
        ]);
        """
        proc = _run_php(php_code)
        self.assertEqual(proc.returncode, 0, f"PHP error:\n{proc.stderr}")
        res = json.loads(proc.stdout)
        self.assertTrue(res['front_has_webp_preload'], "Static front page (is_front_page && is_singular) must preload home-hero.webp")
        self.assertFalse(res['front_has_wrong_halong'], "Static front page must NOT preload ha-long-bay-vietnam-hero.jpg")
        self.assertIn('type="image/webp"', res['singular_head'])
        self.assertIn('hanoi-hoan-kiem-lake-768w.jpg.webp 768w, https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg.webp 1600w', res['singular_head'])
        self.assertIn('imagesizes="(max-width: 768px) 96vw, 100vw"', res['singular_head'])
        self.assertEqual(
            res['srcset_1600'],
            'https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake-768w.jpg 768w, https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg 1600w',
        )
        self.assertEqual(
            res['webp_1600'],
            'https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake-768w.jpg.webp 768w, https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg.webp 1600w',
        )
        self.assertEqual(
            res['webp_870'],
            'https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-old-quarter-street.jpg.webp',
        )
        self.assertIsNone(res['srcset_870'], "Images narrower than 1100px must not emit -768w.jpg srcset")
        self.assertIsNone(res['srcset_768w'], "Already-768w derivatives must not double-append -768w")
        self.assertIsNone(res['srcset_ext'], "Non-editorial-2026 theme assets must not emit editorial -768w srcset")
        self.assertEqual(res['picture_count_once'], 3, "All 3 editorial-2026 images must be wrapped in <picture class=\"vg-picture\">")
        self.assertEqual(res['picture_count_twice'], 3, "vg_enhance_content_images <picture> wrapping must be strictly idempotent")
        self.assertIn('<source type="image/webp" srcset="https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake-768w.jpg.webp 768w, https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg.webp 1600w" sizes="(max-width: 768px) 96vw, 100vw">', res['enhanced'])
        self.assertIn('<source type="image/webp" srcset="https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-old-quarter-street.jpg.webp">', res['enhanced'])
        self.assertIn('hanoi-hoan-kiem-lake-768w.jpg 768w', res['enhanced'])
        self.assertIn('sizes="(max-width: 768px) 96vw, 100vw"', res['enhanced'])
        self.assertIn('phu-quoc-kem-beach-768w.jpg 768w', res['enhanced'])
        self.assertIn('sizes="(max-width: 768px) 92vw, 760px"', res['enhanced'])
        self.assertNotIn('hanoi-old-quarter-street-768w.jpg', res['enhanced'])

    def test_curated_faq_schema_has_100_percent_visible_accordion_parity(self):
        """Every route with curated FAQPage JSON-LD schema must render matching visible <details>/<summary> Q&As with zero <h2> tags."""
        php_code = r"""
        $routes_to_check = [
            '/plan/vietnam-evisa/',
            '/destinations/hanoi-travel-guide/',
            '/destinations/ha-long-bay-travel-guide/',
            '/compare/da-nang-vs-hoi-an/',
            '/plan/vietnam-airport-arrival-checklist/',
        ];
        $results = [];
        foreach ($routes_to_check as $uri) {
            $schema = vg_get_page_faq_schema($uri, 'https://vietnamguide.net' . $uri);
            $html   = vg_render_curated_faq_accordion($uri, '<p>Existing guide body paragraph.</p>');
            $dedup  = vg_render_curated_faq_accordion($uri, $html);
            $questions = [];
            foreach (($schema['mainEntity'] ?? []) as $q_node) {
                $questions[] = $q_node['name'] ?? '';
            }
            $results[$uri] = [
                'question_count' => count($questions),
                'all_visible'    => array_reduce($questions, function($carry, $q) use ($html) {
                    return $carry && (strpos($html, htmlspecialchars($q, ENT_QUOTES, 'UTF-8')) !== false || strpos($html, $q) !== false);
                }, true),
                'has_h2'         => stripos($html, '<h2') !== false,
                'has_details'    => strpos($html, '<details class="vg-faq-item"') !== false,
                'dedup_empty'    => $dedup === '',
            ];
        }
        echo json_encode($results);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out = json.loads(res.stdout)
        for uri, info in out.items():
            self.assertGreaterEqual(info['question_count'], 3, f"Expected >= 3 FAQ items on {uri}")
            self.assertTrue(info['all_visible'], f"All FAQPage schema questions must be visibly rendered on {uri}")
            self.assertFalse(info['has_h2'], f"Visible FAQ accordion on {uri} must not emit <h2> tags")
            self.assertTrue(info['has_details'], f"Visible FAQ accordion on {uri} must use semantic <details>")
            self.assertTrue(info['dedup_empty'], f"Visible FAQ accordion on {uri} must be idempotent when already present")

    def test_wikimedia_discover_images_cryptographic_md5_path_integrity(self):
        """Stage 219: All 20 Discover images in seo-media.php and 12 dispatches in guide-photo-dispatch.php must use self-hosted editorial-2026 JPEGs registered in image-dimensions.php with zero Wikimedia URLs."""
        seo_src = "\n".join(
            (THEME_INC / name).read_text(encoding='utf-8')
            for name in ('guide-seo.php', 'seo-media.php', 'seo-clusters.php', 'seo-schema.php', 'seo-runtime.php')
        )
        with open(PHOTO_DISPATCH_PHP, 'r', encoding='utf-8') as f:
            dispatch_src = f.read()
        with open(IMAGE_DIMS_PHP, 'r', encoding='utf-8') as f:
            dims_src = f.read()

        # Zero upload.wikimedia.org URLs or preconnect hints remaining in guide-seo.php or guide-photo-dispatch.php (Stages 219-220)
        wiki_img_pat = r'https://upload\.wikimedia\.org'
        self.assertEqual(len(re.findall(wiki_img_pat, seo_src)), 0, "guide-seo.php must not reference upload.wikimedia.org URLs or preconnect hints")
        self.assertEqual(len(re.findall(wiki_img_pat, dispatch_src)), 0, "guide-photo-dispatch.php must not reference upload.wikimedia.org URLs")

        editorial_pat = r'https://vietnamguide\.net/wp-content/uploads/editorial-2026/([a-z0-9-]+\.jpg)'
        seo_matches = re.findall(editorial_pat, seo_src)
        dispatch_matches = re.findall(editorial_pat, dispatch_src)
        dim_matches = re.findall(editorial_pat, dims_src)
        self.assertGreaterEqual(len(seo_matches), 20, "Must find all 20 regional & sub-destination self-hosted Discover image URLs in guide-seo.php")
        self.assertGreaterEqual(len(dispatch_matches), 12, "Must find all 12 self-hosted editorial URLs in guide-photo-dispatch.php")
        self.assertGreaterEqual(len(set(dim_matches)), 189, "image-dimensions.php must register all 189 self-hosted editorial-2026 JPEGs (37 Stage 219 + 94 Stage 220 + 1 Stage 221 + 57 Stage 222)")
        self.assertIn("'vietnam-vnd-banknotes.jpg'", dims_src, "Stage 221 real VND banknotes photo must be registered in image-dimensions.php")
        self.assertIn("'mu-cang-chai-terraces.jpg'", dims_src, "Stage 222 legacy 2026/09 migration photos must be registered in image-dimensions.php")
        for fname in sorted(set(seo_matches + dispatch_matches)):
            self.assertIn(f"'{fname}'", dims_src, f"Self-hosted editorial image {fname} must be registered in image-dimensions.php")

    def test_9_gateway_webapplication_schema_and_toolkit_ground_truth(self):
        """9-gateway WebApplication schema and Itinerary Finder / Packing Checklist / Cost Calculator 2026 ground truth must remain intact."""
        php_code = """
        $evisa_app = vg_get_page_webapplication_schema('plan/vietnam-evisa', 'https://vietnamguide.net/plan/vietnam-evisa/');
        $airport_app = vg_get_page_webapplication_schema('plan/vietnam-airport-arrival-checklist', 'https://vietnamguide.net/plan/vietnam-airport-arrival-checklist/');
        echo json_encode([
            'evisa_app'   => $evisa_app,
            'airport_app' => $airport_app,
        ]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out = json.loads(res.stdout)
        self.assertIn('83 international checkpoints', out['evisa_app']['description'])
        self.assertIn('24 countries under Resolutions 44/NQ-CP & 229/NQ-CP', out['evisa_app']['description'])
        self.assertIn('9 gateway airports (HAN, SGN, DAD, CXR, PQC, HUI, DLI, VDH, HPH)', out['airport_app']['description'])

        if_src = (THEME_DIR / 'inc' / 'guide-itinerary-finder.php').read_text(encoding='utf-8')
        pc_src = (THEME_DIR / 'inc' / 'guide-packing-checklist.php').read_text(encoding='utf-8')
        cc_src = (THEME_DIR / 'inc' / 'guide-cost-calculator.php').read_text(encoding='utf-8')
        self.assertIn('120,000 VND heritage ticket', if_src)
        self.assertIn('420,000 VND 3-site combo pass', if_src)
        self.assertIn('9 gateway airports (HAN, SGN, DAD, CXR, PQC, HUI, DLI, VDH, HPH)', if_src)
        self.assertIn('Decree 49/2017 &amp; 163/2024', pc_src)
        self.assertIn('9 gateway airports (HAN, SGN, DAD, CXR, PQC, HUI, DLI, VDH, HPH)', pc_src)
        self.assertIn('VPBank charges 0 VND ATM fee', cc_src)
        self.assertIn('Ha Tien–Phu Quoc / Rach Gia–Phu Quoc', cc_src)
        self.assertIn('Grab bays & fares for 9 airports (HAN, SGN, DAD...)', cc_src)

    def test_subdestination_discover_image_resolution_and_stage229_modular_seo(self):
        """Sub-destinations resolve self-hosted >=1200px Discover images, Dong Van Wikidata Q-ID holds, and Stage 229 modular SEO files prune deprecated HowTo & duplicated PHP FAQ."""
        subdest_cases = [
            ('destinations/hue-travel-guide', 'editorial-2026/hue-imperial-citadel.jpg', 1260, 681),
            ('destinations/da-nang-travel-guide', 'editorial-2026/da-nang-my-khe-beach.jpg', 1280, 720),
            ('destinations/my-son-sanctuary-guide', 'editorial-2026/my-son-sanctuary.jpg', 1600, 1143),
            ('destinations/cat-ba-travel-guide', 'editorial-2026/lan-ha-bay-cat-ba.jpg', 1382, 953),
            ('destinations/bai-tu-long-bay-guide', 'editorial-2026/bai-tu-long-bay.jpg', 1600, 1000),
            ('destinations/con-dao-travel-guide', 'editorial-2026/con-dao-beach.jpg', 1260, 681),
            ('destinations/nha-trang-travel-guide', 'editorial-2026/nha-trang-beach.jpg', 1260, 681),
            ('destinations/quy-nhon-travel-guide', 'editorial-2026/quy-nhon-ky-co-beach.jpg', 1600, 1067),
            ('destinations/mui-ne-travel-guide', 'editorial-2026/mui-ne-beach.jpg', 1600, 1067),
        ]
        for mod in ('guide-seo.php', 'seo-media.php', 'seo-clusters.php', 'seo-schema.php', 'seo-runtime.php'):
            self.assertTrue((THEME_INC / mod).is_file(), f"Missing Stage 229 SEO module: {mod}")
        self.assertLessEqual(len(GUIDE_SEO_PHP.read_text(encoding='utf-8').splitlines()), 40, "guide-seo.php must remain a clean modular bootstrapper")

        php_code = f"""
        $subdest_paths = {json.dumps([c[0] for c in subdest_cases])};
        $subdest_imgs = [];
        foreach ($subdest_paths as $p) {{
            $subdest_imgs[$p] = vg_resolve_discover_image_object($p);
        }}
        $clusters = vg_get_travel_clusters_registry();
        $no_faq_schema = vg_get_page_faq_schema('about', 'https://vietnamguide.net/about/');
        $no_faq_html   = vg_render_curated_faq_accordion('about', '<p>About page with no FAQ.</p>');
        echo json_encode([
            'subdest_imgs'  => $subdest_imgs,
            'nh_attr'       => $clusters['northern_highlands']['destination_schema']['attractions'] ?? [],
            'no_faq_schema' => $no_faq_schema,
            'no_faq_html'   => $no_faq_html,
            'has_howto'     => function_exists('vg_get_page_howto_schema'),
            'has_curated'   => function_exists('vg_get_curated_faq_items'),
        ]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out = json.loads(res.stdout)

        for uri_path, expected_file, exp_w, exp_h in subdest_cases:
            img = out['subdest_imgs'][uri_path]
            self.assertTrue(img['url'].endswith(expected_file), f"Expected {expected_file} for {uri_path}, got {img['url']}")
            self.assertEqual(img['width'], exp_w)
            self.assertEqual(img['height'], exp_h)

        dong_van = next((a for a in out['nh_attr'] if a.get('name') == 'Dong Van Karst Plateau'), {})
        self.assertEqual(dong_van.get('wikidata'), 'https://www.wikidata.org/wiki/Q10744325')
        self.assertIsNone(out['no_faq_schema'], "Routes without visible authored FAQ must emit null FAQPage schema")
        self.assertEqual(out['no_faq_html'], '', "Routes without authored FAQ must emit empty accordion")
        self.assertFalse(out['has_howto'], "Deprecated HowTo schema generator must be removed")
        self.assertFalse(out['has_curated'], "Hardcoded PHP FAQ registry must be removed")

    def test_track_p0c_lcp_preload_aio_and_interactive_enqueue(self):
        """Track P0-C: LCP hero preload imagesrcset, AIO 404/search X-Robots-Tag guard, markdown /llms-full.txt highlights, and early interactive CSS enqueue."""
        seo_src = (THEME_INC / 'seo-runtime.php').read_text(encoding='utf-8')
        self.assertIn('imagesrcset=', seo_src)
        self.assertIn('imagesizes="100vw"', seo_src)
        self.assertIn('home-hero-640.webp', seo_src)
        self.assertIn('home-hero-960.webp', seo_src)

        with open(GUIDE_AIO_PHP, 'r', encoding='utf-8') as f:
            aio_src = f.read()
        self.assertIn('function vg_send_ai_crawler_headers()', aio_src)
        self.assertIn('function vg_extract_markdown_route_highlights(', aio_src)
        self.assertIn('is_404()', aio_src)
        self.assertIn('is_search()', aio_src)

        with open(PHOTO_DISPATCH_PHP, 'r', encoding='utf-8') as f:
            dispatch_src = f.read()
        self.assertIn('function vg_resolve_dispatch_image_url(', dispatch_src)
        self.assertIn("'hoi-an'              => 'central-heritage-hero.jpg'", dispatch_src)
        interactive_js = (THEME_DIR / 'assets' / 'js' / 'guide-interactive.js').read_text(encoding='utf-8')
        self.assertIn("e.key === 'ArrowRight' || e.key === 'ArrowLeft'", interactive_js)

    def test_stage209_json_ld_script_breakout_protection_and_upstream_noindex_preservation(self):
        """Stage 209: JSON-LD normalization must hex-encode < and > to prevent </script> breakout, preserve upstream noindex, and resolve markdown route highlights."""
        php_code = r"""
        $GLOBALS['vg_is_singular'] = true;
        $GLOBALS['vg_is_404'] = false;
        $GLOBALS['vg_is_search'] = false;

        $wp_noindex = apply_filters('wp_robots', ['noindex' => true, 'nofollow' => true]);
        $rm_noindex = apply_filters('rank_math/frontend/robots', ['index' => 'noindex', 'follow' => 'nofollow']);

        $raw_script = '<script type="application/ld+json">' . json_encode([
            'description' => '&lt;/script&gt;&lt;script&gt;window.__auditExecuted=true&lt;/script&gt;',
        ]) . '</script>';
        $normalized_script = vg_normalize_serialized_json_ld_html($raw_script);

        $highlights = vg_extract_markdown_route_highlights('plan/vietnam-in-july');

        echo json_encode([
            'wp_noindex'        => $wp_noindex,
            'rm_noindex'        => $rm_noindex,
            'normalized_script' => $normalized_script,
            'highlights'        => $highlights,
        ]);
        """
        res = _run_php(php_code)
        self.assertEqual(res.returncode, 0, f"PHP error:\n{res.stderr}")
        out = json.loads(res.stdout)

        self.assertTrue(out['wp_noindex'].get('noindex'))
        self.assertTrue(out['wp_noindex'].get('nofollow'))
        self.assertNotIn('index', out['wp_noindex'])
        self.assertEqual(out['rm_noindex'].get('index'), 'noindex')
        self.assertEqual(out['rm_noindex'].get('follow'), 'nofollow')

        norm = out['normalized_script']
        self.assertEqual(norm.lower().count('</script>'), 1, "Normalized JSON-LD must not contain unescaped closing </script> inside JSON payload")
        self.assertIn(r'\u003C/script\u003E', norm)
        self.assertTrue(len(out['highlights']) > 0, "vg_extract_markdown_route_highlights must resolve content/plan/vietnam-in-july.md")


if __name__ == '__main__':
    unittest.main()

