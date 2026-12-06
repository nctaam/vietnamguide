<?php
if (! defined('ABSPATH')) {
    exit;
}

get_header();
?>
<main id="main" tabindex="-1">
    <?php if (have_posts()) : ?>
        <?php if (is_singular()) : ?>
            <section class="vg-section">
                <div class="vg-shell">
                    <?php while (have_posts()) : ?>
                        <?php the_post(); ?>
                        <article id="post-<?php the_ID(); ?>" <?php post_class(); ?>>
                            <header class="vg-section-heading">
                                <h1><?php echo esc_html(get_the_title()); ?></h1>
                                <?php if (is_single()) : ?>
                                    <div class="vg-post-meta">
                                        <time class="vg-post-date" datetime="<?php echo esc_attr(get_the_date('c')); ?>">
                                            <?php echo esc_html(get_the_date()); ?>
                                        </time>
                                        <span class="vg-meta-separator" aria-hidden="true">•</span>
                                        <span class="vg-author-byline"><?php esc_html_e('VietnamGuide Editorial Desk', 'vietnamguide-premium'); ?></span>
                                    </div>
                                <?php endif; ?>
                            </header>
                            <div class="vg-entry-content">
                                <?php the_content(); ?>
                                <?php
                                wp_link_pages([
                                    'before' => '<nav class="vg-page-links" aria-label="' . esc_attr__('Page navigation', 'vietnamguide-premium') . '">',
                                    'after'  => '</nav>',
                                ]);
                                ?>
                            </div>
                            <?php if (is_single()) : ?>
                                <aside class="vg-editorial-card" aria-label="<?php esc_attr_e('Editorial standards', 'vietnamguide-premium'); ?>">
                                    <div class="vg-editorial-card__badge">
                                        <span class="vg-badge-icon" aria-hidden="true">&#10003;</span>
                                        <?php esc_html_e('Fact-Checked & Ground-Verified', 'vietnamguide-premium'); ?>
                                    </div>
                                    <p class="vg-editorial-card__copy">
                                        <?php esc_html_e('Researched and maintained by the VietnamGuide Editorial Desk. Written without sponsored placement. All recommendations are independently evaluated against local conditions, transit schedules, and official regulations.', 'vietnamguide-premium'); ?>
                                    </p>
                                    <a href="<?php echo esc_url(vg_home_url('source-update-policy')); ?>" class="vg-editorial-card__link">
                                        <?php esc_html_e('Read our source and update policy', 'vietnamguide-premium'); ?> &rarr;
                                    </a>
                                </aside>
                                <div class="vg-share-bar">
                                    <span class="vg-share-label"><?php esc_html_e('Share this guide:', 'vietnamguide-premium'); ?></span>
                                    <button type="button" class="vg-copy-link" data-vg-copy-link aria-label="<?php esc_attr_e('Copy guide link to clipboard', 'vietnamguide-premium'); ?>">
                                        <span class="vg-copy-link__icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg></span>
                                        <span class="vg-copy-link__text"><?php esc_html_e('Copy link', 'vietnamguide-premium'); ?></span>
                                    </button>
                                    <button type="button" class="vg-print-guide" data-vg-print onclick="window.print()" aria-label="<?php esc_attr_e('Print or save field guide as PDF', 'vietnamguide-premium'); ?>">
                                        <span class="vg-print-guide__icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg></span>
                                        <span class="vg-print-guide__text"><?php esc_html_e('Print Field Guide', 'vietnamguide-premium'); ?></span>
                                    </button>
                                </div>
                            <?php endif; ?>
                        </article>
                    <?php endwhile; ?>
                </div>
            </section>
        <?php else : ?>
            <section class="vg-section">
                <div class="vg-shell">
                    <header class="vg-section-heading">
                        <h1>
                            <?php if (is_search()) : ?>
                                <?php
                                printf(
                                    esc_html__('Search results for: %s', 'vietnamguide-premium'),
                                    esc_html(get_search_query(false))
                                );
                                ?>
                            <?php elseif (is_archive()) : ?>
                                <?php echo wp_kses_post(get_the_archive_title()); ?>
                            <?php elseif (is_home() && ! is_front_page() && single_post_title('', false)) : ?>
                                <?php echo esc_html(single_post_title('', false)); ?>
                            <?php else : ?>
                                <?php esc_html_e('Latest articles', 'vietnamguide-premium'); ?>
                            <?php endif; ?>
                        </h1>
                    </header>

                    <div class="vg-post-list">
                        <?php while (have_posts()) : ?>
                            <?php the_post(); ?>
                            <article id="post-<?php the_ID(); ?>" <?php post_class(); ?>>
                                <header>
                                    <time class="vg-post-date" datetime="<?php echo esc_attr(get_the_date('c')); ?>">
                                        <?php echo esc_html(get_the_date()); ?>
                                    </time>
                                    <h2>
                                        <a href="<?php echo esc_url(get_permalink()); ?>">
                                            <?php echo esc_html(get_the_title()); ?>
                                        </a>
                                    </h2>
                                </header>
                                <div class="vg-entry-summary">
                                    <?php the_excerpt(); ?>
                                </div>
                            </article>
                        <?php endwhile; ?>
                    </div>

                    <?php
                    the_posts_pagination([
                        'mid_size'  => 1,
                        'prev_text' => esc_html__('Previous', 'vietnamguide-premium'),
                        'next_text' => esc_html__('Next', 'vietnamguide-premium'),
                    ]);
                    ?>
                </div>
            </section>
        <?php endif; ?>
    <?php else : ?>
        <section class="vg-section">
            <div class="vg-shell">
                <div class="vg-empty-state">
                    <header class="vg-section-heading">
                        <h1>
                            <?php if (is_404()) : ?>
                                <?php esc_html_e('Page not found', 'vietnamguide-premium'); ?>
                            <?php elseif (is_search()) : ?>
                                <?php esc_html_e('No search results', 'vietnamguide-premium'); ?>
                            <?php else : ?>
                                <?php esc_html_e('Nothing found', 'vietnamguide-premium'); ?>
                            <?php endif; ?>
                        </h1>
                    </header>
                    <p>
                        <?php if (is_404()) : ?>
                            <?php esc_html_e('The page you requested may have moved or no longer exists.', 'vietnamguide-premium'); ?>
                        <?php elseif (is_search()) : ?>
                            <?php esc_html_e('Try another search term or explore the latest travel guidance.', 'vietnamguide-premium'); ?>
                        <?php else : ?>
                            <?php esc_html_e('There is no published travel guidance here yet.', 'vietnamguide-premium'); ?>
                        <?php endif; ?>
                    </p>
                    <div class="vg-empty-state__actions">
                        <a href="<?php echo esc_url(home_url('/')); ?>" class="vg-button">
                            <?php esc_html_e('Return to Home', 'vietnamguide-premium'); ?>
                        </a>
                        <a href="<?php echo esc_url(home_url('/#itineraries')); ?>" class="vg-button vg-button--secondary">
                            <?php esc_html_e('Browse Itineraries', 'vietnamguide-premium'); ?>
                        </a>
                    </div>
                    <?php get_search_form(); ?>
                </div>
            </div>
        </section>
    <?php endif; ?>
</main>
<?php get_footer(); ?>
