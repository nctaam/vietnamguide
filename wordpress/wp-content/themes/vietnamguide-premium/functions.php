<?php
if (! defined('ABSPATH')) { exit; }
require_once get_theme_file_path('/inc/homepage-data.php');
require_once get_theme_file_path('/inc/guide-routing.php');
require_once get_theme_file_path('/inc/guide-content.php');
require_once get_theme_file_path('/inc/guide-context.php');
require_once get_theme_file_path('/inc/guide-aio.php');
require_once get_theme_file_path('/inc/guide-seo.php');
require_once get_theme_file_path('/inc/guide-itinerary-finder.php');
require_once get_theme_file_path('/inc/guide-cost-calculator.php');
require_once get_theme_file_path('/inc/guide-season-matrix.php');
require_once get_theme_file_path('/inc/guide-visa-checker.php');
require_once get_theme_file_path('/inc/guide-airport-navigator.php');
require_once get_theme_file_path('/inc/guide-packing-checklist.php');
require_once get_theme_file_path('/inc/guide-interactive-map.php');
require_once get_theme_file_path('/inc/guide-photo-dispatch.php');
require_once get_theme_file_path('/inc/guide-analytics.php');

function vg_theme_asset_version(string $relativePath): string
{
    static $versions = [];
    static $fallbackVersion = null;

    $normalizedPath = ltrim(str_replace('\\', '/', $relativePath), '/');
    $allowedPaths = [
        'assets/css/homepage.css' => true,
        'assets/css/subpages.css' => true,
        'assets/css/search-404.css' => true,
        'assets/css/toolkit-core.css' => true,
        'assets/css/toolkit-itinerary-finder.css' => true,
        'assets/css/toolkit-cost-calculator.css' => true,
        'assets/css/toolkit-route-budget.css' => true,
        'assets/css/toolkit-season-matrix.css' => true,
        'assets/css/toolkit-visa-checker.css' => true,
        'assets/css/toolkit-airport-navigator.css' => true,
        'assets/css/toolkit-packing-checklist.css' => true,
        'assets/css/guide-patterns.css' => true,
        'assets/js/homepage.js' => true,
        'assets/css/guide-experience.css' => true,
        'assets/js/guide-experience.js' => true,
        'assets/css/guide-interactive.css' => true,
        'assets/js/guide-interactive.js' => true,
        'assets/js/toolkit-core.js' => true,
        'assets/js/toolkit-itinerary-finder.js' => true,
        'assets/js/toolkit-cost-calculator.js' => true,
        'assets/js/toolkit-route-budget.js' => true,
        'assets/js/toolkit-season-matrix.js' => true,
        'assets/js/toolkit-visa-checker.js' => true,
        'assets/js/toolkit-airport-navigator.js' => true,
        'assets/js/toolkit-packing-checklist.js' => true,
    ];

    if ($fallbackVersion === null) {
        $fallbackVersion = (string) wp_get_theme()->get('Version');
    }
    if (! isset($allowedPaths[$normalizedPath])) {
        return $fallbackVersion;
    }
    if (array_key_exists($normalizedPath, $versions)) {
        return $versions[$normalizedPath];
    }

    $assetPath = get_theme_file_path('/' . $normalizedPath);
    if (! function_exists('hash_file') || ! is_file($assetPath) || ! is_readable($assetPath)) {
        $versions[$normalizedPath] = $fallbackVersion;
        return $versions[$normalizedPath];
    }

    $hash = @hash_file('sha256', $assetPath);
    $versions[$normalizedPath] = is_string($hash) && preg_match('/\A[a-f0-9]{64}\z/', $hash) === 1
        ? $hash
        : $fallbackVersion;

    return $versions[$normalizedPath];
}

function vg_should_enqueue_interactive_assets(?WP_Post $post = null): bool
{
    if (function_exists('is_front_page') && is_front_page()) {
        return true;
    }

    $post = $post ?? (function_exists('get_post') ? get_post() : null);

    $guidePath = '';
    if ($post instanceof WP_Post && function_exists('vg_get_guide_path') && function_exists('get_page_uri')) {
        $guidePath = trim((string) vg_get_guide_path($post), '/');
    }
    if ($guidePath === '' && isset($_SERVER['REQUEST_URI'])) {
        $parsedPath = parse_url((string) $_SERVER['REQUEST_URI'], PHP_URL_PATH);
        if (is_string($parsedPath)) {
            $guidePath = trim($parsedPath, '/');
        }
    }

    if (
        $guidePath === 'destinations'
        || $guidePath === 'itineraries'
        || str_starts_with($guidePath, 'destinations/')
        || str_starts_with($guidePath, 'compare/')
        || str_starts_with($guidePath, 'itineraries/')
    ) {
        return true;
    }

    if ($post instanceof WP_Post) {
        $slug = (string) ($post->post_name ?? '');
        if ($slug === 'destinations' || $slug === 'itineraries' || str_ends_with($slug, '-travel-guide') || str_contains($slug, '-vs-')) {
            return true;
        }
    }

    if (! ($post instanceof WP_Post) || ! is_string($post->post_content) || $post->post_content === '') {
        return false;
    }

    if (function_exists('has_shortcode')) {
        if (has_shortcode($post->post_content, 'vg_interactive_map') || has_shortcode($post->post_content, 'vg_photo_dispatch')) {
            return true;
        }
    }

    return str_contains($post->post_content, '[vg_interactive_map')
        || str_contains($post->post_content, '[vg_photo_dispatch');
}

function vg_enqueue_interactive_shortcode_assets(): void
{
    if (function_exists('wp_enqueue_style')) {
        wp_enqueue_style(
            'vietnamguide-guide-interactive',
            get_theme_file_uri('/assets/css/guide-interactive.css'),
            ['vietnamguide-homepage'],
            vg_theme_asset_version('/assets/css/guide-interactive.css')
        );
    }
    if (function_exists('wp_enqueue_script')) {
        wp_enqueue_script(
            'vietnamguide-guide-interactive',
            get_theme_file_uri('/assets/js/guide-interactive.js'),
            [],
            vg_theme_asset_version('/assets/js/guide-interactive.js'),
            true
        );
    }
}

add_action('after_setup_theme', static function (): void {
    add_theme_support('automatic-feed-links');
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('responsive-embeds');
    add_theme_support('align-wide');
    add_theme_support('html5', ['search-form', 'gallery', 'caption', 'style', 'script']);
    add_theme_support('editor-styles');
    add_editor_style(['assets/css/homepage.css', 'assets/css/guide-patterns.css']);
    register_nav_menus([
        'primary' => __('Primary navigation', 'vietnamguide-premium'),
        'footer' => __('Footer navigation', 'vietnamguide-premium'),
    ]);
});
function vg_enqueue_toolkit_style(string $toolkitKey): void
{
    $allowed = [
        'itinerary-finder'  => '/assets/css/toolkit-itinerary-finder.css',
        'cost-calculator'   => '/assets/css/toolkit-cost-calculator.css',
        'route-budget'      => '/assets/css/toolkit-route-budget.css',
        'season-matrix'     => '/assets/css/toolkit-season-matrix.css',
        'visa-checker'      => '/assets/css/toolkit-visa-checker.css',
        'airport-navigator' => '/assets/css/toolkit-airport-navigator.css',
        'packing-checklist' => '/assets/css/toolkit-packing-checklist.css',
    ];
    $allowedJs = [
        'itinerary-finder'  => '/assets/js/toolkit-itinerary-finder.js',
        'cost-calculator'   => '/assets/js/toolkit-cost-calculator.js',
        'route-budget'      => '/assets/js/toolkit-route-budget.js',
        'season-matrix'     => '/assets/js/toolkit-season-matrix.js',
        'visa-checker'      => '/assets/js/toolkit-visa-checker.js',
        'airport-navigator' => '/assets/js/toolkit-airport-navigator.js',
        'packing-checklist' => '/assets/js/toolkit-packing-checklist.js',
    ];
    if (! isset($allowed[$toolkitKey])) {
        return;
    }
    if (function_exists('wp_enqueue_style')) {
        wp_enqueue_style(
            'vietnamguide-toolkit-core',
            get_theme_file_uri('/assets/css/toolkit-core.css'),
            ['vietnamguide-homepage'],
            vg_theme_asset_version('/assets/css/toolkit-core.css')
        );
        wp_enqueue_style(
            'vietnamguide-toolkit-' . $toolkitKey,
            get_theme_file_uri($allowed[$toolkitKey]),
            ['vietnamguide-toolkit-core'],
            vg_theme_asset_version($allowed[$toolkitKey])
        );
    }
    if (function_exists('wp_enqueue_script') && isset($allowedJs[$toolkitKey])) {
        wp_enqueue_script(
            'vietnamguide-toolkit-core',
            get_theme_file_uri('/assets/js/toolkit-core.js'),
            [],
            vg_theme_asset_version('/assets/js/toolkit-core.js'),
            true
        );
        wp_enqueue_script(
            'vietnamguide-toolkit-' . $toolkitKey,
            get_theme_file_uri($allowedJs[$toolkitKey]),
            ['vietnamguide-toolkit-core'],
            vg_theme_asset_version($allowedJs[$toolkitKey]),
            true
        );
    }
}

/**
 * Determine the exact minimal set of per-toolkit CSS modules needed for the current page.
 * Single-source-of-truth parity with each toolkit module's auto-injection slug list and shortcodes.
 *
 * @return string[]
 */
function vg_get_required_toolkit_styles(?WP_Post $post = null): array
{
    if (
        (function_exists('is_front_page') && is_front_page())
        || (function_exists('is_404') && is_404())
        || (function_exists('is_search') && is_search())
    ) {
        return [];
    }

    $post = $post ?? (function_exists('get_post') ? get_post() : null);
    $slug = ($post instanceof WP_Post && is_string($post->post_name)) ? trim($post->post_name) : '';
    $content = ($post instanceof WP_Post && is_string($post->post_content)) ? $post->post_content : '';
    $uri = ($post instanceof WP_Post && function_exists('get_page_uri')) ? trim((string) get_page_uri($post), '/') : '';

    $needed = [];
    $hasShortcodeOrClass = static function (string $shortcode, string $classMarker) use ($content): bool {
        if ($content === '') {
            return false;
        }
        if (function_exists('has_shortcode') && has_shortcode($content, $shortcode)) {
            return true;
        }
        return str_contains($content, '[' . $shortcode) || str_contains($content, $classMarker);
    };

    if (
        (function_exists('vg_get_itinerary_finder_slugs') && in_array($slug, vg_get_itinerary_finder_slugs(), true))
        || $hasShortcodeOrClass('vg_itinerary_finder', 'vg-itinerary-finder')
    ) {
        $needed['itinerary-finder'] = true;
    }

    $isCostTarget = (function_exists('vg_get_cost_calculator_slugs') && in_array($slug, vg_get_cost_calculator_slugs(), true))
        || in_array($uri, ['costs/vietnam-travel-cost', 'costs', 'plan/where-to-stay-in-vietnam-base-decisions', 'plan/money-cash-cards-atms', 'plan/tipping-in-vietnam'], true);
    if ($isCostTarget || $hasShortcodeOrClass('vg_cost_calculator', 'vg-cost-calculator')) {
        $needed['cost-calculator'] = true;
    }
    $isRouteBudgetTarget = ! $isCostTarget
        && function_exists('vg_get_route_budget_preset_map')
        && isset(vg_get_route_budget_preset_map()[$slug]);
    if ($isRouteBudgetTarget || $hasShortcodeOrClass('vg_route_budget', 'vg-route-budget-widget')) {
        $needed['route-budget'] = true;
    }

    if (
        (function_exists('vg_get_season_matrix_slugs') && in_array($slug, vg_get_season_matrix_slugs(), true))
        || $hasShortcodeOrClass('vg_season_matrix', 'vg-season-matrix')
    ) {
        $needed['season-matrix'] = true;
    }

    if (
        (function_exists('vg_get_visa_checker_slugs') && in_array($slug, vg_get_visa_checker_slugs(), true))
        || $hasShortcodeOrClass('vg_visa_checker', 'vg-visa-checker')
    ) {
        $needed['visa-checker'] = true;
    }

    if (
        (function_exists('vg_get_airport_navigator_slugs') && in_array($slug, vg_get_airport_navigator_slugs(), true))
        || $hasShortcodeOrClass('vg_airport_navigator', 'vg-airport-navigator')
    ) {
        $needed['airport-navigator'] = true;
    }

    if (
        (function_exists('vg_get_packing_checklist_slugs') && in_array($slug, vg_get_packing_checklist_slugs(), true))
        || $hasShortcodeOrClass('vg_packing_checklist', 'vg-checklist-widget')
    ) {
        $needed['packing-checklist'] = true;
    }

    return array_keys($needed);
}

add_action('wp_enqueue_scripts', static function (): void {
    wp_enqueue_style('vietnamguide-homepage', get_theme_file_uri('/assets/css/homepage.css'), [], vg_theme_asset_version('/assets/css/homepage.css'));
    wp_enqueue_style('vietnamguide-guide-patterns', get_theme_file_uri('/assets/css/guide-patterns.css'), ['vietnamguide-homepage'], vg_theme_asset_version('/assets/css/guide-patterns.css'));
    wp_enqueue_script('vietnamguide-homepage', get_theme_file_uri('/assets/js/homepage.js'), [], vg_theme_asset_version('/assets/js/homepage.js'), true);
    if (! (function_exists('is_front_page') && is_front_page())) {
        wp_enqueue_style(
            'vietnamguide-subpages',
            get_theme_file_uri('/assets/css/subpages.css'),
            ['vietnamguide-homepage'],
            vg_theme_asset_version('/assets/css/subpages.css')
        );
    }
    if ((function_exists('is_search') && is_search()) || (function_exists('is_404') && is_404())) {
        wp_enqueue_style(
            'vietnamguide-search-404',
            get_theme_file_uri('/assets/css/search-404.css'),
            ['vietnamguide-homepage'],
            vg_theme_asset_version('/assets/css/search-404.css')
        );
    }
    if (vg_is_guide_experience_page()) {
        wp_enqueue_style(
            'vietnamguide-guide-experience',
            get_theme_file_uri('/assets/css/guide-experience.css'),
            ['vietnamguide-guide-patterns'],
            vg_theme_asset_version('/assets/css/guide-experience.css')
        );
        wp_enqueue_script(
            'vietnamguide-guide-experience',
            get_theme_file_uri('/assets/js/guide-experience.js'),
            [],
            vg_theme_asset_version('/assets/js/guide-experience.js'),
            true
        );
    }
    foreach (vg_get_required_toolkit_styles() as $toolkitKey) {
        vg_enqueue_toolkit_style($toolkitKey);
    }
    if (vg_should_enqueue_interactive_assets()) {
        vg_enqueue_interactive_shortcode_assets();
    }
});

// Dequeue unused block-pattern stylesheet on static front page, search, and 404 templates (0% used per CDP CSS coverage)
add_action('wp_enqueue_scripts', static function (): void {
    $skipPatterns = (function_exists('is_front_page') && is_front_page())
        || (function_exists('is_search') && is_search())
        || (function_exists('is_404') && is_404());
    if ($skipPatterns && function_exists('wp_dequeue_style')) {
        wp_dequeue_style('vietnamguide-guide-patterns');
    }
}, 20);

add_action('init', static function (): void {
    if (function_exists('is_admin') && is_admin()) {
        return;
    }
    remove_action('wp_head', 'print_emoji_detection_script', 7);
    remove_action('wp_print_styles', 'print_emoji_styles');
    remove_action('wp_enqueue_scripts', 'wp_enqueue_emoji_styles');
    remove_filter('the_content_feed', 'wp_staticize_emoji');
    remove_filter('comment_text_rss', 'wp_staticize_emoji');
    remove_filter('wp_mail', 'wp_staticize_emoji_for_email');
    add_filter('emoji_svg_url', '__return_false');

    remove_action('wp_enqueue_scripts', 'wp_enqueue_global_styles');
    remove_action('wp_footer', 'wp_enqueue_global_styles', 1);
    remove_action('wp_body_open', 'wp_global_styles_render_svg_filters');
});

add_action('wp_enqueue_scripts', static function (): void {
    if (function_exists('is_admin') && is_admin()) {
        return;
    }
    if (function_exists('wp_dequeue_style')) {
        wp_dequeue_style('global-styles');
        wp_dequeue_style('classic-theme-styles');
        wp_dequeue_style('wp-block-library-theme');
        wp_dequeue_style('wp-block-cover');
    }
    if (function_exists('wp_deregister_style')) {
        wp_deregister_style('wp-block-cover');
    }
}, 100);

add_action('wp_print_styles', static function (): void {
    if (function_exists('is_admin') && is_admin()) {
        return;
    }
    if (function_exists('wp_dequeue_style')) {
        wp_dequeue_style('wp-block-cover');
    }
    if (function_exists('wp_deregister_style')) {
        wp_deregister_style('wp-block-cover');
    }
}, 1);
function vg_primary_menu_fallback(): void
{
    $data = vg_homepage_data();
    echo '<ul class="vg-nav-list">';
    foreach ($data['navigation'] as $item) {
        $label = $item['label'];
        if ($label === 'Destinations') {
            echo '<li class="vg-nav-item vg-has-megamenu">';
            printf('<a href="%1$s" class="vg-nav-link">%2$s <span class="vg-nav-caret" aria-hidden="true">&dtrif;</span></a>', esc_url($item['url']), esc_html($label));
            echo '<div class="vg-megamenu-panel" role="region" aria-label="Destinations">';
            echo '<div class="vg-megamenu-grid">';
            echo '<div class="vg-megamenu-col">';
            echo '<span class="vg-megamenu-heading">North</span>';
            echo '<ul class="vg-megamenu-links">';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/hanoi-travel-guide')) . '"><strong>Hanoi</strong> <span>Old Quarter and street food</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/ha-long-bay-travel-guide')) . '"><strong>Ha Long Bay</strong> <span>Limestone islands and cruises</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/ninh-binh-travel-guide')) . '"><strong>Ninh Binh</strong> <span>River boats and cycling</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/sapa-travel-guide')) . '"><strong>Sa Pa</strong> <span>Mountain valleys and trekking</span></a></li>';
            echo '</ul>';
            echo '</div>';
            echo '<div class="vg-megamenu-col">';
            echo '<span class="vg-megamenu-heading">Central</span>';
            echo '<ul class="vg-megamenu-links">';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/hoi-an-ancient-town-guide')) . '"><strong>Hoi An</strong> <span>Walkable old town and beach</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/da-nang-travel-guide')) . '"><strong>Da Nang</strong> <span>Beaches and central airport</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/phong-nha-travel-guide')) . '"><strong>Phong Nha</strong> <span>Caves and national park</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/hue-imperial-city-guide')) . '"><strong>Hue</strong> <span>Imperial city and local food</span></a></li>';
            echo '</ul>';
            echo '</div>';
            echo '<div class="vg-megamenu-col">';
            echo '<span class="vg-megamenu-heading">South &amp; Islands</span>';
            echo '<ul class="vg-megamenu-links">';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/ho-chi-minh-city-travel-guide')) . '"><strong>Ho Chi Minh City</strong> <span>Food, museums, and day trips</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/phu-quoc-travel-guide')) . '"><strong>Phu Quoc</strong> <span>Beaches and island resorts</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/con-dao-travel-guide')) . '"><strong>Con Dao</strong> <span>Quiet island and snorkeling</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('destinations/mekong-delta-travel-guide')) . '"><strong>Mekong Delta</strong> <span>Canals and floating markets</span></a></li>';
            echo '</ul>';
            echo '</div>';
            echo '</div>';
            echo '<div class="vg-megamenu-footer">';
            $vgGuideTotal = function_exists('vg_guide_route_registry') ? count(vg_guide_route_registry()) : 282;
            echo '<span class="vg-megamenu-meta">' . esc_html((string) $vgGuideTotal) . ' Vietnam travel guides</span>';
            echo '<a href="' . esc_url(vg_home_url('destinations')) . '" class="vg-megamenu-action">All destinations &rarr;</a>';
            echo '</div>';
            echo '</div>';
            echo '</li>';
        } elseif ($label === 'Itineraries') {
            echo '<li class="vg-nav-item vg-has-megamenu">';
            printf('<a href="%1$s" class="vg-nav-link">%2$s <span class="vg-nav-caret" aria-hidden="true">&dtrif;</span></a>', esc_url($item['url']), esc_html($label));
            echo '<div class="vg-megamenu-panel vg-megamenu-panel--compact" role="region" aria-label="Itineraries">';
            echo '<div class="vg-megamenu-grid vg-megamenu-grid--2col">';
            echo '<div class="vg-megamenu-col">';
            echo '<span class="vg-megamenu-heading">By Trip Length</span>';
            echo '<ul class="vg-megamenu-links">';
            echo '<li><a href="' . esc_url(vg_home_url('itineraries/7-days-in-vietnam')) . '"><strong>7 Days</strong> <span>North or Central highlights</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('itineraries/10-days-in-vietnam')) . '"><strong>10 Days</strong> <span>North, Central, and South</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('itineraries/14-days-in-vietnam')) . '"><strong>14 Days</strong> <span>Two weeks at an easy pace</span></a></li>';
            echo '<li><a href="' . esc_url(vg_home_url('itineraries/21-days-in-vietnam')) . '"><strong>21 Days</strong> <span>Mountains, coast, and islands</span></a></li>';
            echo '</ul>';
            echo '</div>';
            echo '<div class="vg-megamenu-col">';
            echo '<span class="vg-megamenu-heading">Route Finder</span>';
            echo '<div class="vg-megamenu-card">';
            echo '<strong>Find a route that fits your trip</strong>';
            echo '<p>Filter routes by days, travel style, and arrival city, with real travel times and costs.</p>';
            echo '<a href="' . esc_url(vg_home_url('itineraries')) . '" class="vg-megamenu-action">Open itinerary finder &rarr;</a>';
            echo '</div>';
            echo '</div>';
            echo '</div>';
            echo '</div>';
            echo '</li>';
        } else {
            printf('<li class="vg-nav-item"><a href="%1$s" class="vg-nav-link">%2$s</a></li>', esc_url($item['url']), esc_html($label));
        }
    }
    echo '</ul>';
}
