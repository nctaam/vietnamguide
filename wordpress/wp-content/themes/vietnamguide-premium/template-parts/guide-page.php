<?php
if (! defined('ABSPATH') || ! is_array($args ?? null) || ! vg_is_valid_guide_context($args)) {
    return;
}

$type = (string) $args['type'];
$typeLabels = [
    'destination' => __('Destination', 'vietnamguide-premium'),
    'itinerary' => __('Itinerary', 'vietnamguide-premium'),
    'comparison' => __('Comparison', 'vietnamguide-premium'),
    'practical' => __('Practical', 'vietnamguide-premium'),
];
$typeLabel = $typeLabels[$type];
$headings = is_array($args['headings'] ?? null) ? $args['headings'] : [];
$reviewed = (string) ($args['reviewed_at'] ?? '');
$readingTime = (int) ($args['reading_time'] ?? 0);
$sourceCount = (int) ($args['source_count'] ?? 0);
$bestFor = (string) ($args['best_for'] ?? '');
$skipIf = (string) ($args['skip_if'] ?? '');
$relatedRoutes = is_array($args['related_routes'] ?? null) ? $args['related_routes'] : [];
if ($relatedRoutes !== [] && ! empty($args['body_html']) && str_contains((string) $args['body_html'], 'vg-contextual-journey')) {
    $journeyPaths = [];
    if (preg_match('/<section[^>]*class="[^"]*vg-contextual-journey[^"]*"[^>]*>[\s\S]*?<\/section>/i', (string) $args['body_html'], $journeySectionMatch)) {
        if (preg_match_all('/href=["\']([^"\']+)["\']/i', (string) $journeySectionMatch[0], $journeyHrefMatches)) {
            foreach ($journeyHrefMatches[1] as $journeyHref) {
                $journeyPath = strtolower(trim((string) wp_parse_url(html_entity_decode((string) $journeyHref, ENT_QUOTES, 'UTF-8'), PHP_URL_PATH), '/'));
                if ($journeyPath !== '') {
                    $journeyPaths[$journeyPath] = true;
                }
            }
        }
    }
    if ($journeyPaths !== []) {
        $relatedRoutes = array_values(array_filter($relatedRoutes, static function (array $route) use ($journeyPaths): bool {
            $routePath = strtolower(trim((string) wp_parse_url((string) ($route['url'] ?? ''), PHP_URL_PATH), '/'));
            return $routePath === '' || ! isset($journeyPaths[$routePath]);
        }));
    }
}
$hubUrls = [
    'destination' => home_url('/destinations/'),
    'itinerary'   => home_url('/itineraries/'),
    'comparison'  => home_url('/compare/'),
    'practical'   => home_url('/plan/'),
];
$hubNames = [
    'destination' => __('Destinations', 'vietnamguide-premium'),
    'itinerary'   => __('Itineraries', 'vietnamguide-premium'),
    'comparison'  => __('Comparisons', 'vietnamguide-premium'),
    'practical'   => __('Travel Planning', 'vietnamguide-premium'),
];
$hubUrl = $hubUrls[$type] ?? home_url('/');
$hubName = $hubNames[$type] ?? $typeLabel;
$pageTitle = (string) ($args['title'] ?? get_the_title());
?>
<article
    id="post-<?php the_ID(); ?>"
    <?php post_class('vg-guide-experience vg-guide-experience--' . sanitize_html_class($type)); ?>
    data-vg-guide
    data-vg-guide-type="<?php echo esc_attr($type); ?>"
>
    <?php
    $heroHtml = (string) ($args['hero_html'] ?? '');
    if (stripos($heroHtml, '<img') !== false && stripos($heroHtml, 'fetchpriority') === false) {
        $heroHtml = preg_replace('/<img\b(?![^>]*\bfetchpriority=)/i', '<img fetchpriority="high"', $heroHtml);
    }
    if (stripos($heroHtml, 'aria-label="Breadcrumb') === false) :
    ?>
    <nav aria-label="<?php esc_attr_e('Breadcrumbs', 'vietnamguide-premium'); ?>" class="vg-guide-breadcrumb">
        <ol class="vg-breadcrumbs-list" itemscope itemtype="https://schema.org/BreadcrumbList">
            <li class="vg-breadcrumb-item" itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem">
                <a href="<?php echo esc_url(home_url('/')); ?>" itemprop="item"><span itemprop="name"><?php esc_html_e('Home', 'vietnamguide-premium'); ?></span></a>
                <meta itemprop="position" content="1">
            </li>
            <li class="vg-breadcrumb-sep" aria-hidden="true">&rsaquo;</li>
            <li class="vg-breadcrumb-item" itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem">
                <a href="<?php echo esc_url($hubUrl); ?>" itemprop="item"><span itemprop="name"><?php echo esc_html($hubName); ?></span></a>
                <meta itemprop="position" content="2">
            </li>
            <li class="vg-breadcrumb-sep" aria-hidden="true">&rsaquo;</li>
            <li class="vg-breadcrumb-item is-active" itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem" aria-current="page">
                <span itemprop="name"><?php echo esc_html($pageTitle); ?></span>
                <meta itemprop="position" content="3">
            </li>
        </ol>
    </nav>
    <?php endif; ?>

    <?php echo $heroHtml; ?>

    <div class="vg-guide-meta" role="list" aria-label="<?php esc_attr_e('Guide details', 'vietnamguide-premium'); ?>">
        <span role="listitem"><?php echo esc_html($typeLabel); ?></span>
        <?php if ($readingTime > 0) : ?>
            <span role="listitem"><?php echo esc_html(sprintf(_n('%d minute read', '%d minutes read', $readingTime, 'vietnamguide-premium'), $readingTime)); ?></span>
        <?php endif; ?>
    </div>

    <?php if (count($headings) >= 2) : ?>
        <?php echo vg_render_guide_toc($headings, 'vg-guide-jump'); ?>
    <?php endif; ?>

    <div class="vg-guide-spine">
        <div class="vg-guide-spine__toc">
            <?php echo (string) ($args['toc_html'] ?? ''); ?>
        </div>

        <div class="vg-guide-article">
            <?php
            $renderedBodyHtml = (string) $args['body_html'];
            if (function_exists('vg_render_curated_faq_accordion')) {
                $guideFaqUri = (string) wp_parse_url((string) ($args['permalink'] ?? ''), PHP_URL_PATH);
                if ($guideFaqUri === '' && function_exists('vg_get_guide_path')) {
                    $guideFaqUri = vg_get_guide_path(get_post((int) ($args['post_id'] ?? 0)));
                }
                $faqAccordionHtml = vg_render_curated_faq_accordion($guideFaqUri, $renderedBodyHtml);
                if ($faqAccordionHtml !== '') {
                    $journeyPos = stripos($renderedBodyHtml, '<section class="vg-contextual-journey"');
                    if ($journeyPos !== false) {
                        $renderedBodyHtml = substr($renderedBodyHtml, 0, $journeyPos)
                            . $faqAccordionHtml . "\n"
                            . substr($renderedBodyHtml, $journeyPos);
                    } else {
                        $renderedBodyHtml .= "\n" . $faqAccordionHtml;
                    }
                }
            }
            echo $renderedBodyHtml;
            ?>
            <?php
            wp_link_pages([
                'before' => '<nav class="vg-page-links" aria-label="' . esc_attr__('Page navigation', 'vietnamguide-premium') . '">',
                'after' => '</nav>',
            ]);
            ?>
            <div class="vg-share-bar">
                <span class="vg-share-label"><?php esc_html_e('Share:', 'vietnamguide-premium'); ?></span>
                <button type="button" class="vg-copy-link" data-vg-copy-link aria-label="<?php esc_attr_e('Copy guide link to clipboard', 'vietnamguide-premium'); ?>">
                    <span class="vg-copy-link__icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg></span>
                    <span class="vg-copy-link__text"><?php esc_html_e('Copy link', 'vietnamguide-premium'); ?></span>
                </button>
                <button type="button" class="vg-print-guide" data-vg-print aria-label="<?php esc_attr_e('Print or save this guide as PDF', 'vietnamguide-premium'); ?>">
                    <span class="vg-print-guide__icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg></span>
                    <span class="vg-print-guide__text"><?php esc_html_e('Print / Save PDF', 'vietnamguide-premium'); ?></span>
                </button>
            </div>
        </div>

        <?php if ($bestFor !== '' || $skipIf !== '' || $reviewed !== '' || $sourceCount > 0) : ?>
            <aside class="vg-guide-trust" aria-label="<?php esc_attr_e('Guide summary', 'vietnamguide-premium'); ?>">
                <?php if ($bestFor !== '') : ?><div class="vg-guide-trust__item vg-guide-trust__item--guidance"><strong><?php esc_html_e('Best for', 'vietnamguide-premium'); ?></strong><span><?php echo esc_html($bestFor); ?></span></div><?php endif; ?>
                <?php if ($skipIf !== '') : ?><div class="vg-guide-trust__item vg-guide-trust__item--guidance"><strong><?php esc_html_e('Skip if', 'vietnamguide-premium'); ?></strong><span><?php echo esc_html($skipIf); ?></span></div><?php endif; ?>
                <?php if ($reviewed !== '') : ?><div class="vg-guide-trust__item vg-guide-trust__item--policy"><strong><?php esc_html_e('Last updated', 'vietnamguide-premium'); ?></strong><span><?php echo esc_html($reviewed); ?></span></div><?php endif; ?>
                <?php if ($sourceCount > 0) : ?><div class="vg-guide-trust__item vg-guide-trust__item--policy"><strong><?php esc_html_e('Sources', 'vietnamguide-premium'); ?></strong><span><?php echo esc_html((string) $sourceCount); ?> <?php esc_html_e('checked sources', 'vietnamguide-premium'); ?></span></div><?php endif; ?>
                <div class="vg-guide-trust__item vg-guide-trust__item--policy"><strong><?php esc_html_e('Editorial policy', 'vietnamguide-premium'); ?></strong><span><a href="<?php echo esc_url(home_url('/editorial-policy/')); ?>"><?php esc_html_e('Independent & checked', 'vietnamguide-premium'); ?></a></span></div>
            </aside>
        <?php endif; ?>
    </div>

    <?php
    $guideSlug = strtolower(trim((string) get_post_field('post_name'), '/'));
    $skipNewsletterSlugs = ['newsletter', 'contact', 'about', 'editorial-policy', 'privacy-policy', 'terms-of-service', 'affiliate-disclosure', 'source-update-policy'];
    if ($guideSlug !== '' && ! in_array($guideSlug, $skipNewsletterSlugs, true) && function_exists('vg_render_guide_end_newsletter_bar')) :
        $nlSourcePath = function_exists('vg_get_guide_path') ? trim((string) vg_get_guide_path(get_post()), '/') : $guideSlug;
        ?>
        <div class="vg-shell">
            <?php echo vg_render_guide_end_newsletter_bar($nlSourcePath); ?>
        </div>
    <?php endif; ?>

    <?php if ($relatedRoutes !== []) : ?>
        <nav class="vg-guide-related vg-shell" aria-label="<?php esc_attr_e('Related guides', 'vietnamguide-premium'); ?>">
            <p class="vg-kicker"><?php esc_html_e('Next up', 'vietnamguide-premium'); ?></p>
            <h2><?php esc_html_e('Related guides', 'vietnamguide-premium'); ?></h2>
            <ul>
                <?php foreach ($relatedRoutes as $route) : ?>
                    <li><a href="<?php echo esc_url((string) $route['url']); ?>"><?php echo esc_html((string) $route['title']); ?><span aria-hidden="true">&rarr;</span></a></li>
                <?php endforeach; ?>
            </ul>
        </nav>
    <?php endif; ?>

    <!-- Reading Progress & Floating Navigation Dock -->
    <div id="vg-reading-progress" class="vg-reading-progress" role="progressbar" aria-label="<?php esc_attr_e('Reading progress', 'vietnamguide-premium'); ?>" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100"></div>

    <aside id="vg-floating-dock" class="vg-floating-dock" aria-label="<?php esc_attr_e('Guide navigation', 'vietnamguide-premium'); ?>">
        <div class="vg-dock-inner">
            <button type="button" class="vg-dock-btn vg-dock-btn--top" id="vg-dock-top" aria-label="<?php esc_attr_e('Scroll to top', 'vietnamguide-premium'); ?>" title="<?php esc_attr_e('Back to top', 'vietnamguide-premium'); ?>">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/></svg>
                <span class="vg-dock-label"><?php esc_html_e('Top', 'vietnamguide-premium'); ?></span>
            </button>
            <?php if (count($headings) >= 2) : ?>
                <button type="button" class="vg-dock-btn vg-dock-btn--toc" id="vg-dock-toc" aria-label="<?php esc_attr_e('Jump to sections', 'vietnamguide-premium'); ?>" title="<?php esc_attr_e('Sections', 'vietnamguide-premium'); ?>">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
                    <span class="vg-dock-label"><?php esc_html_e('Sections', 'vietnamguide-premium'); ?></span>
                </button>
            <?php endif; ?>
            <button type="button" class="vg-dock-btn vg-dock-btn--tools" id="vg-dock-tools" aria-expanded="false" aria-haspopup="dialog" aria-label="<?php esc_attr_e('Open planning tools', 'vietnamguide-premium'); ?>">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
                <span class="vg-dock-label"><?php esc_html_e('Tools', 'vietnamguide-premium'); ?></span>
            </button>
            <div class="vg-dock-progress-indicator" id="vg-dock-pct" aria-hidden="true">0%</div>
        </div>

        <div id="vg-dock-popover" class="vg-dock-popover" role="dialog" aria-label="<?php esc_attr_e('Planning tools', 'vietnamguide-premium'); ?>" hidden>
            <div class="vg-dock-popover-header">
                <strong><?php esc_html_e('Planning tools', 'vietnamguide-premium'); ?></strong>
                <button type="button" id="vg-dock-close" class="vg-dock-close" aria-label="<?php esc_attr_e('Close tools menu', 'vietnamguide-premium'); ?>">&times;</button>
            </div>
            <nav class="vg-dock-tools-grid" aria-label="<?php esc_attr_e('Quick planning tools', 'vietnamguide-premium'); ?>">
                <a href="<?php echo esc_url(home_url('/plan/vietnam-travel-cost/')); ?>" class="vg-dock-tool-link">
                    <span class="vg-dock-tool-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="11" x2="10" y2="11"/><line x1="14" y1="11" x2="16" y2="11"/><line x1="8" y1="16" x2="10" y2="16"/><line x1="14" y1="16" x2="16" y2="16"/></svg></span>
                    <span class="vg-dock-tool-name"><?php esc_html_e('Cost Calculator', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-evisa/')); ?>" class="vg-dock-tool-link">
                    <span class="vg-dock-tool-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg></span>
                    <span class="vg-dock-tool-name"><?php esc_html_e('Visa Checker', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/best-time-to-visit-vietnam/')); ?>" class="vg-dock-tool-link">
                    <span class="vg-dock-tool-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/></svg></span>
                    <span class="vg-dock-tool-name"><?php esc_html_e('Weather Guide', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-airport-arrival-checklist/')); ?>" class="vg-dock-tool-link">
                    <span class="vg-dock-tool-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg></span>
                    <span class="vg-dock-tool-name"><?php esc_html_e('Airport Arrivals', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/itineraries/')); ?>" class="vg-dock-tool-link">
                    <span class="vg-dock-tool-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg></span>
                    <span class="vg-dock-tool-name"><?php esc_html_e('Itinerary Finder', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-first-trip-planning-checklist/')); ?>" class="vg-dock-tool-link">
                    <span class="vg-dock-tool-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg></span>
                    <span class="vg-dock-tool-name"><?php esc_html_e('Packing List', 'vietnamguide-premium'); ?></span>
                </a>
            </nav>
        </div>
    </aside>
</article>
