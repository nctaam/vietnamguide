<?php
if (! defined('ABSPATH')) {
    exit;
}

get_header();
?>
<main id="main" tabindex="-1">
    <section class="vg-section">
        <div class="vg-shell">
            <div class="vg-empty-state vg-404-container">
                <header class="vg-section-heading">
                    <p class="vg-kicker"><?php esc_html_e('Error 404', 'vietnamguide-premium'); ?></p>
                    <h1><?php esc_html_e('We could not find that page.', 'vietnamguide-premium'); ?></h1>
                </header>
                <p class="vg-404-lead">
                    <?php esc_html_e('This guide may have moved or the link may be out of date. Search below or go straight to a main section.', 'vietnamguide-premium'); ?>
                </p>

                <div class="vg-404-search-wrap">
                    <?php get_search_form(); ?>
                </div>

                <div class="vg-404-recovery-grid">
                    <a href="<?php echo esc_url(home_url('/destinations/')); ?>" class="vg-404-card">
                        <span class="vg-404-card__badge"><?php esc_html_e('Destinations', 'vietnamguide-premium'); ?></span>
                        <h2 class="vg-404-card__title"><?php esc_html_e('Cities & regions', 'vietnamguide-premium'); ?></h2>
                        <p class="vg-404-card__desc"><?php esc_html_e('Guides to Hanoi, Hoi An, Ninh Binh, Ho Chi Minh City, islands, and northern mountains.', 'vietnamguide-premium'); ?></p>
                        <span class="vg-404-card__cta"><?php esc_html_e('View destinations', 'vietnamguide-premium'); ?> &rarr;</span>
                    </a>
                    <a href="<?php echo esc_url(home_url('/itineraries/')); ?>" class="vg-404-card">
                        <span class="vg-404-card__badge"><?php esc_html_e('Itineraries', 'vietnamguide-premium'); ?></span>
                        <h2 class="vg-404-card__title"><?php esc_html_e('Trip routes', 'vietnamguide-premium'); ?></h2>
                        <p class="vg-404-card__desc"><?php esc_html_e('Day-by-day 7, 10, 14, and 21-day itineraries with realistic travel times.', 'vietnamguide-premium'); ?></p>
                        <span class="vg-404-card__cta"><?php esc_html_e('View itineraries', 'vietnamguide-premium'); ?> &rarr;</span>
                    </a>
                    <a href="<?php echo esc_url(home_url('/compare/')); ?>" class="vg-404-card">
                        <span class="vg-404-card__badge"><?php esc_html_e('Comparisons', 'vietnamguide-premium'); ?></span>
                        <h2 class="vg-404-card__title"><?php esc_html_e('Side-by-side guides', 'vietnamguide-premium'); ?></h2>
                        <p class="vg-404-card__desc"><?php esc_html_e('Compare Da Nang vs Hoi An, Ha Long vs Lan Ha Bay, and Sa Pa vs Ha Giang.', 'vietnamguide-premium'); ?></p>
                        <span class="vg-404-card__cta"><?php esc_html_e('Compare places', 'vietnamguide-premium'); ?> &rarr;</span>
                    </a>
                    <a href="<?php echo esc_url(home_url('/plan/')); ?>" class="vg-404-card">
                        <span class="vg-404-card__badge"><?php esc_html_e('Planning', 'vietnamguide-premium'); ?></span>
                        <h2 class="vg-404-card__title"><?php esc_html_e('Tools & basics', 'vietnamguide-premium'); ?></h2>
                        <p class="vg-404-card__desc"><?php esc_html_e('Visa checker, daily cost calculator, monthly weather guide, and airport arrival tips.', 'vietnamguide-premium'); ?></p>
                        <span class="vg-404-card__cta"><?php esc_html_e('Open planning guides', 'vietnamguide-premium'); ?> &rarr;</span>
                    </a>
                </div>

                <div class="vg-empty-state__actions">
                    <a href="<?php echo esc_url(home_url('/')); ?>" class="vg-button">
                        <?php esc_html_e('Back to home', 'vietnamguide-premium'); ?>
                    </a>
                </div>
            </div>
        </div>
    </section>
</main>
<?php get_footer(); ?>
