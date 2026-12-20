<?php
if (! defined('ABSPATH')) {
    exit;
}

$content = get_the_content();
$content = apply_filters('the_content', $content);
$content = str_replace(']]>', ']]&gt;', $content);

$hasContentH1 = false;
if (class_exists('WP_HTML_Tag_Processor')) {
    $processor = new WP_HTML_Tag_Processor($content);
    while ($processor->next_token()) {
        if ($processor->is_tag_closer()) {
            continue;
        }
        if ('H1' === $processor->get_token_name()) {
            $hasContentH1 = true;
            break;
        }
    }
    if ($processor->paused_at_incomplete_token()) {
        $hasContentH1 = false;
    }
}
?>
<section class="vg-section">
    <div class="vg-shell">
        <article id="post-<?php the_ID(); ?>" <?php post_class(); ?>>
            <?php if (! $hasContentH1) : ?>
                <header class="vg-section-heading">
                    <h1><?php echo esc_html(get_the_title()); ?></h1>
                </header>
            <?php endif; ?>
            <div class="vg-entry-content">
                <?php echo $content; ?>
                <?php
                $hubDirectorySlug = strtolower((string) get_post_field('post_name'));
                if (
                    function_exists('vg_render_hub_directory_index')
                    && in_array($hubDirectorySlug, ['plan', 'destinations', 'itineraries', 'compare'], true)
                    && (int) get_post_field('post_parent') === 0
                ) {
                    echo vg_render_hub_directory_index($hubDirectorySlug);
                }
                wp_link_pages([
                    'before' => '<nav class="vg-page-links" aria-label="' . esc_attr__('Page navigation', 'vietnamguide-premium') . '">',
                    'after' => '</nav>',
                ]);
                ?>
            </div>
            <?php
            $currentSlug = strtolower((string) get_post_field('post_name'));
            $utilitySlugs = [
                'about',
                'contact',
                'newsletter',
                'privacy-policy',
                'terms-of-service',
                'affiliate-disclosure',
                'editorial-policy',
                'source-update-policy',
            ];
            if (! in_array($currentSlug, $utilitySlugs, true)) :
            ?>
            <div class="vg-share-bar">
                <span class="vg-share-label"><?php esc_html_e('Share:', 'vietnamguide-premium'); ?></span>
                <button type="button" class="vg-copy-link" data-vg-copy-link aria-label="<?php esc_attr_e('Copy page link to clipboard', 'vietnamguide-premium'); ?>">
                    <span class="vg-copy-link__icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg></span>
                    <span class="vg-copy-link__text"><?php esc_html_e('Copy link', 'vietnamguide-premium'); ?></span>
                </button>
                <button type="button" class="vg-print-guide" data-vg-print aria-label="<?php esc_attr_e('Print or save this page as PDF', 'vietnamguide-premium'); ?>">
                    <span class="vg-print-guide__icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg></span>
                    <span class="vg-print-guide__text"><?php esc_html_e('Print / Save PDF', 'vietnamguide-premium'); ?></span>
                </button>
            </div>
            <?php endif; ?>
        </article>
    </div>
</section>
