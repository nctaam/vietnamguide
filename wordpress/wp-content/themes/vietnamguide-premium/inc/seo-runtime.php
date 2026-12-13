<?php
if (! defined('ABSPATH')) {
    exit;
}

/**
 * VietnamGuide SEO Runtime: Robots, Canonical Meta, Sitemaps, Defer, Semantic Tables & IndexNow.
 */

// Category and taxonomy cleanup redirection: route empty category archives to corresponding hubs
add_action('template_redirect', static function (): void {
    if (! is_category() && ! is_tag()) {
        return;
    }

    $currentSlug = '';
    if (is_category()) {
        $cat = get_queried_object();
        if ($cat instanceof WP_Term) {
            $currentSlug = $cat->slug;
        }
    } elseif (is_tag()) {
        $tag = get_queried_object();
        if ($tag instanceof WP_Term) {
            $currentSlug = $tag->slug;
        }
    }

    $routes = [
        'destinations' => home_url('/destinations/'),
        'itineraries'  => home_url('/itineraries/'),
        'plan'         => home_url('/plan/'),
        'compare'      => home_url('/compare/'),
    ];

    $target = $routes[$currentSlug] ?? home_url('/');
    wp_safe_redirect($target, 301);
    exit;
});

// Enforce Google Search Central snippet directives and defensive indexing.
add_filter('wp_robots', static function (array $robots): array {
    if (is_404() || is_search()) {
        return [
            'noindex'  => true,
            'nofollow' => is_404(),
            'follow'   => is_search(),
        ];
    }

    $hasNoindex = ! empty($robots['noindex'])
        || (($robots['index'] ?? null) === false)
        || (($robots['index'] ?? '') === 'noindex');
    if ($hasNoindex) {
        $robots['noindex'] = true;
        unset($robots['index']);
        if (! empty($robots['nofollow']) || (($robots['follow'] ?? null) === false) || (($robots['follow'] ?? '') === 'nofollow')) {
            $robots['nofollow'] = true;
            unset($robots['follow']);
        }
        return $robots;
    }

    if (is_singular() || is_front_page() || is_home()) {
        $robots['index']             = true;
        $robots['follow']            = true;
        $robots['max-snippet']       = -1;
        $robots['max-image-preview'] = 'large';
        $robots['max-video-preview'] = -1;
    }

    return $robots;
}, 99);

add_filter('rank_math/frontend/robots', static function ($robots) {
    if (is_404() || is_search()) {
        return [
            'noindex'  => 'noindex',
            'nofollow' => is_404() ? 'nofollow' : 'follow',
        ];
    }

    if (is_array($robots)) {
        $hasNoindex = ! empty($robots['noindex'])
            || (($robots['index'] ?? '') === 'noindex')
            || in_array('noindex', $robots, true);
        $hasNofollow = ! empty($robots['nofollow'])
            || (($robots['follow'] ?? '') === 'nofollow')
            || in_array('nofollow', $robots, true);

        if ($hasNoindex) {
            unset($robots['index'], $robots['follow'], $robots['noindex'], $robots['nofollow']);
            return array_merge([
                'index'  => 'noindex',
                'follow' => $hasNofollow ? 'nofollow' : 'follow',
            ], $robots);
        }

        unset(
            $robots['index'],
            $robots['follow'],
            $robots['noindex'],
            $robots['nofollow'],
            $robots['max-snippet'],
            $robots['max-image-preview'],
            $robots['max-video-preview']
        );
        $robots = array_merge([
            'index'             => 'index',
            'follow'            => 'follow',
            'max-snippet'       => 'max-snippet:-1',
            'max-image-preview' => 'max-image-preview:large',
            'max-video-preview' => 'max-video-preview:-1',
        ], $robots);
    }

    return $robots;
}, 99);

/**
 * Resolve the canonical route registry record for the current singular request or an explicit path.
 */
function vg_get_current_registry_seo_record(?string $overridePath = null): ?array
{
    if (! function_exists('vg_guide_registry_record')) {
        return null;
    }

    $candidates = [];
    if (is_string($overridePath) && trim($overridePath) !== '') {
        $parsed = parse_url($overridePath, PHP_URL_PATH);
        $candidates[] = trim(is_string($parsed) && $parsed !== '' ? $parsed : $overridePath, '/');
    } elseif (is_singular()) {
        $post = get_post();
        if ($post instanceof WP_Post && function_exists('vg_get_guide_path') && function_exists('get_page_uri')) {
            $candidates[] = vg_get_guide_path($post);
        }
        if (isset($_SERVER['REQUEST_URI'])) {
            $parsed = parse_url((string) $_SERVER['REQUEST_URI'], PHP_URL_PATH);
            if (is_string($parsed)) {
                $candidates[] = trim($parsed, '/');
            }
        }
        if (function_exists('get_permalink')) {
            $permalink = get_permalink();
            if (is_string($permalink) && $permalink !== '') {
                $parsed = parse_url($permalink, PHP_URL_PATH);
                if (is_string($parsed)) {
                    $candidates[] = trim($parsed, '/');
                }
            }
        }
    }

    foreach ($candidates as $path) {
        if (! is_string($path) || $path === '') {
            continue;
        }
        $record = vg_guide_registry_record($path);
        if (is_array($record)) {
            return $record;
        }
    }

    return null;
}

// Synchronize frontend SERP <title>, <meta name="description">, and social cards with the 282-route canonical registry.
function vg_filter_canonical_registry_title(string $title): string
{
    $record = vg_get_current_registry_seo_record();
    if (is_array($record) && ! empty($record['title']) && is_string($record['title'])) {
        return $record['title'];
    }
    return $title;
}
add_filter('pre_get_document_title', 'vg_filter_canonical_registry_title', 99);
add_filter('rank_math/frontend/title', 'vg_filter_canonical_registry_title', 99);
add_filter('rank_math/opengraph/facebook/title', 'vg_filter_canonical_registry_title', 99);
add_filter('rank_math/opengraph/twitter/title', 'vg_filter_canonical_registry_title', 99);

function vg_filter_canonical_registry_description(string $description): string
{
    $record = vg_get_current_registry_seo_record();
    if (is_array($record) && ! empty($record['description']) && is_string($record['description'])) {
        return $record['description'];
    }
    return $description;
}
add_filter('rank_math/frontend/description', 'vg_filter_canonical_registry_description', 99);
add_filter('rank_math/opengraph/facebook/description', 'vg_filter_canonical_registry_description', 99);
add_filter('rank_math/opengraph/twitter/description', 'vg_filter_canonical_registry_description', 99);

// Synchronize XML Sitemap <lastmod> with the canonical route registry last_reviewed timestamp.
function vg_format_registry_iso8601(string $dateStr): string
{
    $trimmed = trim($dateStr);
    if (preg_match('/^\d{4}-\d{2}-\d{2}$/', $trimmed)) {
        return $trimmed . 'T12:00:00+07:00';
    }
    return date('Y-m-d\TH:i:sP', strtotime($trimmed . ' 12:00:00 +07:00'));
}

function vg_sync_sitemap_entry_lastmod($url, string $type = '', $object = null)
{
    if (! is_array($url) || empty($url['loc']) || ! is_string($url['loc'])) {
        return $url;
    }
    $record = vg_get_current_registry_seo_record($url['loc']);
    if (is_array($record) && ! empty($record['last_reviewed']) && is_string($record['last_reviewed'])) {
        $url['mod'] = vg_format_registry_iso8601($record['last_reviewed']);
    }
    return $url;
}
add_filter('rank_math/sitemap/entry', 'vg_sync_sitemap_entry_lastmod', 20, 3);
add_filter('rank_math/sitemap/enable_caching', '__return_false');

function vg_sync_wp_sitemap_entry_lastmod(array $entry, $post = null): array
{
    if (empty($entry['loc']) || ! is_string($entry['loc'])) {
        return $entry;
    }
    $record = vg_get_current_registry_seo_record($entry['loc']);
    if (is_array($record) && ! empty($record['last_reviewed']) && is_string($record['last_reviewed'])) {
        $entry['lastmod'] = vg_format_registry_iso8601($record['last_reviewed']);
    }
    return $entry;
}
add_filter('wp_sitemaps_posts_entry', 'vg_sync_wp_sitemap_entry_lastmod', 20, 2);

// Core Web Vitals & Resource Hints: Preconnect to media CDN, preload LCP hero image, verification, and PWA manifest
add_action('wp_head', static function (): void {
    $themeUrl = get_stylesheet_directory_uri();
    $googleVerification = defined('VG_GOOGLE_SITE_VERIFICATION')
        ? (string) VG_GOOGLE_SITE_VERIFICATION
        : (string) get_option('vg_google_site_verification', 'G5wVuwqeUiubxqR-z_1BOA5opV1xwI4PKy-piHsN6Xc');

    $headTags = [];
    if (! defined('RANK_MATH_VERSION') && ! class_exists('RankMath')) {
        if (is_404() || is_search()) {
            $headTags[] = '<meta name="robots" content="' . (is_404() ? 'noindex, nofollow' : 'noindex, follow') . '">';
        } elseif (is_singular() || is_front_page() || is_home()) {
            $headTags[] = '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">';
            $seoRecord = vg_get_current_registry_seo_record();
            if (is_array($seoRecord) && ! empty($seoRecord['description'])) {
                $headTags[] = '<meta name="description" content="' . esc_attr((string) $seoRecord['description']) . '">';
            }
        }
    }

    if ($googleVerification !== '') {
        $headTags[] = '<meta name="google-site-verification" content="' . esc_attr($googleVerification) . '">';
    }

    $bingId = defined('VG_BING_VERIFICATION_ID')
        ? (string) VG_BING_VERIFICATION_ID
        : (string) get_option('vg_bing_verification_id', '852EF594B29D4DA5A639612DA3430B0F');
    if ($bingId !== '') {
        $headTags[] = '<meta name="msvalidate.01" content="' . esc_attr($bingId) . '">';
    }

    $headTags = array_merge($headTags, [
        '<meta name="theme-color" content="#0b5d4e">',
        '<meta name="apple-mobile-web-app-capable" content="yes">',
        '<meta name="apple-mobile-web-app-status-bar-style" content="default">',
        '<meta name="apple-mobile-web-app-title" content="VietnamGuide">',
        '<link rel="manifest" href="' . esc_url($themeUrl . '/site.webmanifest') . '">',
        '<link rel="apple-touch-icon" href="' . esc_url($themeUrl . '/assets/images/vg-icon-192.png') . '">',
        '<link rel="icon" type="image/svg+xml" href="' . esc_url($themeUrl . '/assets/images/vg-icon.svg') . '">',
        '<link rel="preconnect" href="https://pagead2.googlesyndication.com" crossorigin>',
        '<link rel="dns-prefetch" href="https://pagead2.googlesyndication.com">',
        '<link rel="alternate" type="application/rss+xml" title="' . esc_attr__('VietnamGuide - Vietnam Travel Guides', 'vietnamguide-premium') . '" href="' . esc_url(home_url('/feed/')) . '">',
    ]);

    if (is_front_page() || is_home()) {
        $homeHeroWebp = $themeUrl . '/assets/images/home-hero.webp';
        $homeHeroSrcset = esc_url($themeUrl . '/assets/images/home-hero-640.webp') . ' 640w, '
            . esc_url($themeUrl . '/assets/images/home-hero-960.webp') . ' 960w, '
            . esc_url($homeHeroWebp) . ' 1376w';
        $headTags[] = '<link rel="preload" as="image" type="image/webp" href="' . esc_url($homeHeroWebp) . '" imagesrcset="' . esc_attr($homeHeroSrcset) . '" imagesizes="100vw" fetchpriority="high">';
    } elseif (is_singular()) {
        $heroImage = '';
        if (function_exists('get_post')) {
            $post = get_post();
            if ($post instanceof WP_Post && is_string($post->post_content) && strpos($post->post_content, 'vg-guide-hero') !== false) {
                if (preg_match('/class=["\'][^"\']*vg-guide-hero[\s\S]*?<img[^>]+src=["\']([^"\']+)["\']/i', $post->post_content, $heroMatch)) {
                    $heroImage = trim((string) $heroMatch[1]);
                }
            }
        }
        if ($heroImage === '') {
            $heroImage = vg_get_default_og_image_url();
        }
        if ($heroImage !== '') {
            [$heroW] = vg_resolve_image_dimensions_by_url($heroImage);
            $heroWebpSrcset = vg_build_editorial_responsive_srcset($heroImage, (int) $heroW, true);
            if ($heroWebpSrcset !== null) {
                if ((int) $heroW >= 1100) {
                    $headTags[] = '<link rel="preload" as="image" type="image/webp" href="' . esc_url($heroImage . '.webp') . '" imagesrcset="' . esc_attr($heroWebpSrcset) . '" imagesizes="(max-width: 768px) 96vw, 100vw" fetchpriority="high">';
                } else {
                    $headTags[] = '<link rel="preload" as="image" type="image/webp" href="' . esc_url($heroWebpSrcset) . '" fetchpriority="high">';
                }
            } else {
                $headTags[] = '<link rel="preload" as="image" href="' . esc_url($heroImage) . '" fetchpriority="high">';
            }
        }
    }

    echo implode("\n", $headTags) . "\n";
}, 1);

/**
 * Adds the `defer` attribute to non-critical theme JavaScript bundles to keep the
 * initial HTML parsing critical path unblocked (Core Web Vitals FCP/LCP/INP).
 */
function vg_defer_theme_scripts(string $tag, string $handle, string $src): string
{
    $deferredHandles = [
        'vietnamguide-homepage'                  => true,
        'vietnamguide-guide-experience'          => true,
        'vietnamguide-guide-interactive'         => true,
        'vietnamguide-toolkit-core'              => true,
        'vietnamguide-toolkit-itinerary-finder'  => true,
        'vietnamguide-toolkit-cost-calculator'   => true,
        'vietnamguide-toolkit-route-budget'      => true,
        'vietnamguide-toolkit-season-matrix'     => true,
        'vietnamguide-toolkit-visa-checker'      => true,
        'vietnamguide-toolkit-airport-navigator' => true,
        'vietnamguide-toolkit-packing-checklist' => true,
    ];
    if (! isset($deferredHandles[$handle])) {
        return $tag;
    }
    if (stripos($tag, ' defer') !== false || stripos($tag, ' async') !== false) {
        return $tag;
    }
    return (string) preg_replace('/(<' . 'script\b)/i', '$1 defer', $tag, 1);
}
if (function_exists('add_filter')) {
    add_filter('script_loader_tag', 'vg_defer_theme_scripts', 10, 3);
}

// Register PWA Service Worker for offline field guide caching (without disruptive install popup banner)
add_action('wp_footer', static function (): void {
    $swUrl = esc_url(home_url('/sw.js'));
    ?>
    <script>
    (function () {
        if ("serviceWorker" in navigator && (window.location.protocol === "https:" || window.location.hostname === "localhost")) {
            window.addEventListener("load", function () {
                navigator.serviceWorker.register("<?php echo $swUrl; ?>", { scope: "/" }).catch(function () {});
            });
        }
    })();
    </script>
    <?php
}, 99);


/**
 * Decode raw HTML entities (&amp; -> &) in document title across all pages.
 */
add_filter('document_title_parts', static function ($parts) {
    if (is_array($parts)) {
        foreach ($parts as $key => $val) {
            if (is_string($val)) {
                $parts[$key] = html_entity_decode($val, ENT_QUOTES | ENT_HTML5, 'UTF-8');
            }
        }
    }
    return $parts;
}, 99);

add_filter('rank_math/frontend/title', static function ($title) {
    return is_string($title) ? html_entity_decode($title, ENT_QUOTES | ENT_HTML5, 'UTF-8') : $title;
}, 99);

/**
 * Enrich thin meta descriptions on legal and utility pages for optimal SERP snippets.
 */
add_filter('rank_math/frontend/description', static function ($desc) {
    if (! is_string($desc) || trim($desc) === '' || trim($desc) === 'Terms of Service' || strlen(trim($desc)) < 30) {
        $uri = isset($_SERVER['REQUEST_URI']) ? (string) $_SERVER['REQUEST_URI'] : '';
        $path = strtolower(trim((string) parse_url($uri, PHP_URL_PATH), '/'));
        if ($path === 'terms-of-service') {
            return 'Official terms of service, editorial policies, and user agreements for VietnamGuide.net independent travel advisories, route guides, and planning tools.';
        }
    }
    return $desc;
}, 99);

/**
 * ==========================================================================
 * Stage 21: Semantic Tabular Data & Table Caption Optimization
 * ==========================================================================
 * Automatically enhances decision tables with descriptive, query-focused
 * <caption> elements, guarantees semantic <thead> with <th scope="col">, and
 * formats row headers for Google Featured Snippet table extraction.
 */

function vg_humanize_table_class(string $classAttr): string
{
    static $curated = [
        'vg-evisa-official-basics'                  => 'Vietnam E-Visa Official Requirements, Fees & Validity Rules',
        'vg-evisa-decision-table'                   => 'Vietnam Visa Type Comparison by Travel Purpose & Route',
        'vg-evisa-mistake-checks'                   => 'Common E-Visa Application Mistakes and How to Avoid Them',
        'vg-sim-esim-basics-table'                  => 'Vietnam Mobile Connectivity Options: eSIM vs Physical SIM',
        'vg-sim-packages-tariffs'                   => 'Official Vietnam 4G Data Packages, Carrier Tariffs & Registration',
        'vg-sim-esim-decision-table'                => 'SIM vs eSIM Comparison by Trip Length & Device',
        'vg-trang-an-tam-coc-glance'                => 'Trang An vs Tam Coc Boat Tour Comparison at a Glance',
        'vg-trang-an-tam-coc-decision-matrix'       => 'Trang An vs Tam Coc Landscape, Safety & Circuit Comparison',
        'vg-trang-an-tam-coc-route-comparison'      => 'Trang An Cave Routes vs Tam Coc River Experience',
        'vg-ha-long-lan-ha-glance-table'            => 'Ha Long Bay vs Lan Ha Bay Cruise Comparison at a Glance',
        'vg-halong-lanha-pricing'                   => 'Harbor Levies, Entrance Fees and Cruise Transit Costs',
        'vg-ha-long-lan-ha-decision-matrix'         => 'Ha Long Bay vs Lan Ha Bay Scenery, Crowd Density & Logistics',
        'vg-ninh-binh-ha-long-transfer-glance'      => 'Ninh Binh to Ha Long Bay Direct Transfer at a Glance',
        'vg-ninh-binh-ha-long-transfer-mode-matrix' => 'Limousine Shuttle vs Private Car vs Rail Comparison',
        'vg-cost-budget-ranges'                     => 'Vietnam Daily Travel Budget Ranges by Traveler Style',
        'vg-cost-scenario-budgets'                  => 'Estimated Vietnam Land-Only Travel Expenses by Trip Length',
        'vg-da-nang-hoi-an-glance-table'            => 'Da Nang vs Hoi An Destination Comparison at a Glance',
        'vg-da-nang-hoi-an-matrix'                  => 'Da Nang vs Hoi An Beach, Heritage & Dining Comparison',
        'vg-sapa-transport-modes'                   => 'Hanoi to Sapa Transport Modes: Speed, Cost & Comfort Comparison',
        'vg-ha-giang-easy-rider-matrix'             => 'Ha Giang Loop Tour Modes: Easy Rider vs Self-Drive vs Private Car',
        'vg-destinations-corridors'                 => 'Major Vietnam Routes & Travel Times',
        'vg-plan-benchmarks'                        => 'Key Vietnam Planning Benchmarks',
    ];

    $classes = preg_split('/\s+/', trim($classAttr));
    foreach ($classes as $c) {
        if (isset($curated[$c])) {
            return $curated[$c];
        }
    }

    $specific = '';
    foreach ($classes as $c) {
        if ($c !== 'vg-decision-table' && $c !== 'vg-comparison-matrix' && str_starts_with($c, 'vg-')) {
            $specific = $c;
            break;
        }
    }

    if ($specific === '') {
        return 'Vietnam Travel Planning Summary';
    }

    $raw = str_replace(['vg-', '-table'], '', $specific);
    $words = explode('-', $raw);
    $capitalized = [];
    $ignore = ['matrix', 'comparison'];
    foreach ($words as $w) {
        if (! in_array(strtolower($w), $ignore, true)) {
            $capitalized[] = ucfirst(strtolower($w));
        }
    }

    $title = implode(' ', $capitalized);
    if (! str_ends_with(strtolower($title), 'comparison') && ! str_ends_with(strtolower($title), 'guide') && ! str_ends_with(strtolower($title), 'breakdown')) {
        $title .= ' Comparison';
    }

    return $title;
}

function vg_enhance_table_markup(string $tableHtml): string
{
    if (! preg_match('/^<table\b([^>]*)>(.*)<\/table>$/is', trim($tableHtml), $m)) {
        return $tableHtml;
    }

    $attrs = $m[1];
    $inner = $m[2];

    // 1. In existing thead, ensure all <th> have scope="col"
    $inner = preg_replace_callback('/<thead\b([^>]*)>(.*?)<\/thead>/is', static function ($theadMatches) {
        $theadAttrs = $theadMatches[1];
        $theadContent = $theadMatches[2];
        $theadContent = preg_replace_callback('/<th\b([^>]*)>/i', static function ($thMatches) {
            $thAttrs = $thMatches[1];
            if (stripos($thAttrs, 'scope=') === false) {
                return '<th scope="col"' . $thAttrs . '>';
            }
            return $thMatches[0];
        }, $theadContent);
        return '<thead' . $theadAttrs . '>' . $theadContent . '</thead>';
    }, $inner);

    // 2. If table lacks <thead>, inspect the first <tr>
    if (stripos($inner, '<thead') === false) {
        if (preg_match('/<tr\b[^>]*>(.*?)<\/tr>/is', $inner, $firstTrMatches)) {
            $trContent = $firstTrMatches[1];
            // Check if it is a 2-column key-value glance table (e.g. data-label="Question")
            if (stripos($trContent, 'data-label="Question"') !== false) {
                $theadBlock = "\n<thead>\n<tr><th scope=\"col\">Topic</th><th scope=\"col\">Summary</th></tr>\n</thead>";
                $inner = $theadBlock . "\n" . $inner;
            } elseif (stripos($trContent, '<th') !== false) {
                // If first row already uses <th>, wrap it in <thead>
                $inner = preg_replace('/(<tr\b[^>]*>.*?<\/tr>)/is', "<thead>\n$1\n</thead>", $inner, 1);
                $inner = preg_replace_callback('/<thead>\s*<tr\b([^>]*)>(.*?)<\/tr>\s*<\/thead>/is', static function ($m) {
                    $trAttrs = $m[1];
                    $thRow = preg_replace_callback('/<th\b([^>]*)>/i', static function ($thMatches) {
                        $thAttrs = $thMatches[1];
                        if (stripos($thAttrs, 'scope=') === false) {
                            return '<th scope="col"' . $thAttrs . '>';
                        }
                        return $thMatches[0];
                    }, $m[2]);
                    return "<thead>\n<tr{$trAttrs}>{$thRow}</tr>\n</thead>";
                }, $inner);
            }
        }
    }

    // 3. Ensure <caption> exists
    if (stripos($inner, '<caption') === false) {
        $classAttr = '';
        if (preg_match('/class=[\'"]([^\'"]+)[\'"]/i', $attrs, $classMatch)) {
            $classAttr = $classMatch[1];
        }
        $captionText = vg_humanize_table_class($classAttr);
        $captionTag = "\n<caption class=\"vg-table-caption\">" . htmlspecialchars($captionText, ENT_QUOTES, 'UTF-8') . "</caption>";
        $inner = $captionTag . "\n" . ltrim($inner);
    }

    // 4. In <tbody><tr> (or body <tr> outside <thead>), convert leading <td> to <th scope="row">
    $transformFirstCell = static function (string $trHtml): string {
        return preg_replace_callback('/(<tr\b[^>]*>\s*)(<td\b([^>]*)>(.*?)<\/td>|<th\b([^>]*)>(.*?)<\/th>)/is', static function ($m) {
            $trOpen = $m[1];
            if (stripos($m[2], '<td') === 0) {
                $attrs = $m[3] ?? '';
                $content = $m[4] ?? '';
                if (stripos($attrs, 'scope=') === false) {
                    return $trOpen . '<th scope="row"' . $attrs . '>' . $content . '</th>';
                }
                return $trOpen . '<th' . $attrs . '>' . $content . '</th>';
            }
            $thAttrs = $m[5] ?? '';
            $thContent = $m[6] ?? '';
            if (stripos($thAttrs, 'scope=') === false) {
                return $trOpen . '<th scope="row"' . $thAttrs . '>' . $thContent . '</th>';
            }
            return $trOpen . $m[2];
        }, $trHtml);
    };

    if (stripos($inner, '<tbody') !== false) {
        $inner = preg_replace_callback('/<tbody\b([^>]*)>(.*?)<\/tbody>/is', static function ($tbMatches) use ($transformFirstCell) {
            $tbAttrs = $tbMatches[1];
            $tbContent = $tbMatches[2];
            $tbContent = preg_replace_callback('/<tr\b[^>]*>.*?<\/tr>/is', static function ($trMatches) use ($transformFirstCell) {
                return $transformFirstCell($trMatches[0]);
            }, $tbContent);
            return '<tbody' . $tbAttrs . '>' . $tbContent . '</tbody>';
        }, $inner);
    } else {
        if (preg_match('/^(.*<\/thead>)(.*)$/is', $inner, $split)) {
            $head = $split[1];
            $body = preg_replace_callback('/<tr\b[^>]*>.*?<\/tr>/is', static function ($trMatches) use ($transformFirstCell) {
                return $transformFirstCell($trMatches[0]);
            }, $split[2]);
            $inner = $head . $body;
        }
    }

    return '<table' . $attrs . '>' . $inner . '</table>';
}

function vg_enhance_content_tables(string $content): string
{
    if (stripos($content, '<table') === false) {
        return $content;
    }

    return preg_replace_callback(
        '/(<(?:div|figure)\b[^>]*class=[\'"][^\'"]*\b(?:vg-decision-table__scroll|wp-block-table)\b[^\'"]*[\'"][^>]*>\s*)?(<table\b[^>]*>.*?<\/table>)/is',
        static function ($matches) {
            $wrapperPrefix = $matches[1] ?? '';
            $tableHtml = $matches[2];
            if (preg_match('/^<table\b[^>]*class=[\'"][^\'"]*\b(vg-ref-table|vg-sm-matrix-table|vg-sm-heatmap-table|vg-sm-holiday-table|vg-calc-tariffs-table)\b/i', $tableHtml)) {
                return $wrapperPrefix . $tableHtml;
            }
            $enhanced = vg_enhance_table_markup($tableHtml);
            if ($wrapperPrefix !== '') {
                return $wrapperPrefix . $enhanced;
            }
            return '<div class="vg-decision-table__scroll" tabindex="0">' . $enhanced . '</div>';
        },
        $content
    );
}

add_filter('the_content', 'vg_enhance_content_tables', 20);


/**
 * Include pages in the main RSS feed so search engines, feed aggregators,
 * and discovery bots syndicate all Vietnam travel field guides and toolkits.
 */
add_filter('request', static function (array $query_vars): array {
    if (isset($query_vars['feed']) && ! isset($query_vars['post_type'])) {
        $query_vars['post_type'] = ['page', 'post'];
    }
    return $query_vars;
});

/**
 * Serve Webmaster verification files (BingSiteAuth.xml and IndexNow key).
 */
function vg_handle_webmaster_verification_endpoints(): void
{
    $requestUri = $_SERVER['REQUEST_URI'] ?? '';
    $path = trim((string) parse_url($requestUri, PHP_URL_PATH), '/');

    // 1. Bing Webmaster XML verification file (/BingSiteAuth.xml)
    if (strtolower($path) === 'bingsiteauth.xml') {
        $bingId = defined('VG_BING_VERIFICATION_ID')
            ? (string) VG_BING_VERIFICATION_ID
            : (string) get_option('vg_bing_verification_id', '852EF594B29D4DA5A639612DA3430B0F');
        header('Content-Type: application/xml; charset=utf-8');
        header('X-Robots-Tag: noindex');
        echo "<?xml version=\"1.0\"?>\n<users>\n    <user>" . esc_html(strtoupper($bingId)) . "</user>\n</users>\n";
        exit;
    }

    // 2. IndexNow Key plain-text verification file (/{key}.txt)
    $indexNowKey = defined('VG_INDEXNOW_KEY')
        ? (string) VG_INDEXNOW_KEY
        : (string) get_option('vg_indexnow_key', '852ef594b29d4da5a639612da3430b0f');
    if ($indexNowKey !== '' && strtolower($path) === strtolower($indexNowKey . '.txt')) {
        header('Content-Type: text/plain; charset=utf-8');
        header('X-Robots-Tag: noindex');
        echo esc_html($indexNowKey) . "\n";
        exit;
    }
}
add_action('init', 'vg_handle_webmaster_verification_endpoints', 1);

/**
 * Dispatch IndexNow API notifications for updated URLs.
 *
 * @param string[] $urls
 * @return bool True if dispatched.
 */
function vg_dispatch_indexnow(array $urls): bool
{
    if (empty($urls)) {
        return false;
    }

    $host = 'vietnamguide.net';
    $key = defined('VG_INDEXNOW_KEY')
        ? (string) VG_INDEXNOW_KEY
        : (string) get_option('vg_indexnow_key', '852ef594b29d4da5a639612da3430b0f');
    $keyLocation = "https://{$host}/{$key}.txt";

    $payload = [
        'host' => $host,
        'key' => $key,
        'keyLocation' => $keyLocation,
        'urlList' => array_values(array_unique($urls)),
    ];

    $endpoints = [
        'https://api.indexnow.org/indexnow',
        'https://www.bing.com/indexnow',
    ];

    $args = [
        'method'      => 'POST',
        'timeout'     => 5,
        'redirection' => 2,
        'httpversion' => '1.1',
        'blocking'    => false, // Non-blocking: zero latency for editorial UI
        'headers'     => [
            'Content-Type' => 'application/json; charset=utf-8',
            'User-Agent'   => 'VietnamGuide-Pinger/1.0',
        ],
        'body'        => wp_json_encode($payload),
        'data_format' => 'body',
    ];

    foreach ($endpoints as $endpoint) {
        wp_remote_post($endpoint, $args);
    }

    return true;
}

/**
 * Dispatch real-time WebSub / PubSubHubbub publish pings to Google & RSS aggregators.
 */
function vg_dispatch_websub_pings(string $feedUrl = ''): void
{
    if ($feedUrl === '') {
        $feedUrl = home_url('/feed/');
    }

    $hubs = [
        'https://pubsubhubbub.appspot.com/',
        'https://superfeedr.com/hubbub',
    ];

    $args = [
        'method'   => 'POST',
        'timeout'  => 5,
        'blocking' => false,
        'headers'  => [
            'Content-Type' => 'application/x-www-form-urlencoded',
            'User-Agent'   => 'VietnamGuide-Pinger/1.0',
        ],
        'body'     => [
            'hub.mode' => 'publish',
            'hub.url'  => $feedUrl,
        ],
    ];

    foreach ($hubs as $hub) {
        wp_remote_post($hub, $args);
    }
}

/**
 * Invalidate LiteSpeed cache tags for sitemaps and feed so crawlers fetch fresh data immediately.
 */
function vg_purge_search_discovery_caches(string $postUrl): void
{
    if (function_exists('do_action')) {
        do_action('litespeed_purge_url', $postUrl);
        do_action('litespeed_purge_url', home_url('/feed/'));
        do_action('litespeed_purge_url', home_url('/sitemap_index.xml'));
        do_action('litespeed_purge_url', home_url('/page-sitemap.xml'));
    }
}

/**
 * Hook into post status transitions to automatically broadcast publishing signals to search engines.
 *
 * @param string  $new_status
 * @param string  $old_status
 * @param WP_Post $post
 */
function vg_handle_post_publish_discovery(string $new_status, string $old_status, WP_Post $post): void
{
    // 1. Only trigger when post is currently published
    if ($new_status !== 'publish') {
        return;
    }

    // 2. Only process public post types ('page' or 'post')
    if (! in_array($post->post_type, ['page', 'post'], true)) {
        return;
    }

    // 3. Ignore autosaves, revisions, or password-protected posts
    if (wp_is_post_revision($post->ID) || wp_is_post_autosave($post->ID) || ! empty($post->post_password)) {
        return;
    }

    // 4. Debounce protection: prevent duplicate pings within 120 seconds for the same post ID
    $lockKey = 'vg_ping_lock_' . $post->ID;
    if (get_transient($lockKey) !== false) {
        return;
    }
    set_transient($lockKey, time(), 120);

    $permalink = get_permalink($post->ID);
    if (! is_string($permalink) || $permalink === '') {
        return;
    }

    // 5. Invalidate sitemap & feed cache
    vg_purge_search_discovery_caches($permalink);

    // 6. Broadcast to IndexNow (Bing, Yandex, Naver, Seznam)
    vg_dispatch_indexnow([$permalink]);

    // 7. Broadcast to WebSub / PubSubHubbub (Google & RSS feed crawlers)
    vg_dispatch_websub_pings();

    // 8. Record telemetry in WordPress option for monitoring
    update_option('vg_last_search_engine_ping', [
        'timestamp' => current_time('mysql', true),
        'post_id'   => $post->ID,
        'post_type' => $post->post_type,
        'url'       => $permalink,
        'event'     => ($old_status === 'publish') ? 'post_updated' : 'post_published',
    ], false);
}
add_action('transition_post_status', 'vg_handle_post_publish_discovery', 10, 3);

