<?php
if (! defined('ABSPATH')) {
    exit;
}
get_header();
$data = vg_homepage_data();
?>
<main id="main" tabindex="-1">
    <section class="vg-hero">
        <picture class="vg-hero__media">
            <source
                type="image/webp"
                srcset="<?php echo esc_url(get_theme_file_uri('/assets/images/home-hero-640.webp')); ?> 640w, <?php echo esc_url(get_theme_file_uri('/assets/images/home-hero-960.webp')); ?> 960w, <?php echo esc_url(get_theme_file_uri('/assets/images/home-hero.webp')); ?> 1376w"
                sizes="100vw"
            >
            <img
                src="<?php echo esc_url(get_theme_file_uri('/assets/images/home-hero.jpg')); ?>"
                srcset="<?php echo esc_url(get_theme_file_uri('/assets/images/home-hero-640.jpg')); ?> 640w, <?php echo esc_url(get_theme_file_uri('/assets/images/home-hero-960.jpg')); ?> 960w, <?php echo esc_url(get_theme_file_uri('/assets/images/home-hero.jpg')); ?> 1376w"
                sizes="100vw"
                width="1376"
                height="768"
                alt="<?php esc_attr_e('Misty limestone karsts in Ha Long Bay at sunrise', 'vietnamguide-premium'); ?>"
                fetchpriority="high"
            >
        </picture>
        <div class="vg-hero__shade" aria-hidden="true"></div>
        <div class="vg-shell vg-hero__content">
            <h1>Vietnam for travelers who choose well.</h1>
            <p class="vg-hero__copy"><?php esc_html_e('Clear itineraries, current prices, and practical advice for planning your trip.', 'vietnamguide-premium'); ?></p>

            <form class="vg-hero__search-barometer" role="search" method="get" action="<?php echo esc_url(home_url('/')); ?>">
                <div class="vg-hero__search-wrap">
                    <span class="vg-hero__search-icon" aria-hidden="true">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
                    </span>
                    <input
                        type="search"
                        name="s"
                        class="vg-hero__search-field"
                        placeholder="<?php esc_attr_e('Search Hanoi, Hoi An, visa, costs...', 'vietnamguide-premium'); ?>"
                        value="<?php echo esc_attr(get_search_query(false)); ?>"
                        aria-label="<?php esc_attr_e('Search Vietnam travel guides', 'vietnamguide-premium'); ?>"
                        autocomplete="off"
                    />
                    <button type="submit" class="vg-hero__search-button" data-vg-event="hero_search_submit">
                        <span><?php esc_html_e('Search', 'vietnamguide-premium'); ?></span>
                        <span class="vg-hero__search-arrow" aria-hidden="true">&rarr;</span>
                    </button>
                </div>
            </form>

            <div class="vg-hero__quick-chips" aria-label="<?php esc_attr_e('Popular guides', 'vietnamguide-premium'); ?>">
                <span class="vg-hero__quick-chips-title"><?php esc_html_e('Popular:', 'vietnamguide-premium'); ?></span>
                <a href="<?php echo esc_url(vg_home_url('itineraries/10-days-in-vietnam')); ?>" class="vg-hero__chip" data-vg-event="hero_chip_click"><?php esc_html_e('10-day route', 'vietnamguide-premium'); ?></a>
                <a href="<?php echo esc_url(vg_home_url('compare/ha-long-bay-vs-lan-ha-bay')); ?>" class="vg-hero__chip" data-vg-event="hero_chip_click"><?php esc_html_e('Ha Long vs Lan Ha', 'vietnamguide-premium'); ?></a>
                <a href="<?php echo esc_url(vg_home_url('destinations/best-things-to-do-in-hoi-an')); ?>" class="vg-hero__chip" data-vg-event="hero_chip_click"><?php esc_html_e('Hoi An', 'vietnamguide-premium'); ?></a>
                <a href="<?php echo esc_url(vg_home_url('plan/vietnam-evisa')); ?>" class="vg-hero__chip" data-vg-event="hero_chip_click"><?php esc_html_e('Vietnam e-visa', 'vietnamguide-premium'); ?></a>
            </div>
        </div>
    </section>

    <section class="vg-section vg-toolkits-showcase" id="planning-tools" aria-labelledby="vg-decision-engines-title">
        <div class="vg-shell">
            <div class="vg-section-heading">
                <p class="vg-kicker"><?php esc_html_e('Before you go', 'vietnamguide-premium'); ?></p>
                <h2 id="vg-decision-engines-title"><?php esc_html_e('Planning tools', 'vietnamguide-premium'); ?></h2>
                <p class="vg-toolkits-showcase__lead"><?php esc_html_e('Check visa rules, estimate daily costs, and compare weather by month before booking flights.', 'vietnamguide-premium'); ?></p>
            </div>
            <div class="vg-toolkits-showcase-grid">
                <article class="vg-toolkit-card">
                    <div class="vg-toolkit-card__top">
                        <span class="vg-toolkit-card__index"><?php esc_html_e('Entry & visas', 'vietnamguide-premium'); ?></span>
                    </div>
                    <h3 class="vg-toolkit-card__heading"><?php esc_html_e('Visa Checker', 'vietnamguide-premium'); ?></h3>
                    <p class="vg-toolkit-card__text"><?php esc_html_e('See whether your passport gets 45-day visa-free entry or needs a 90-day e-visa ($25 single / $50 multiple across 83 entry ports).', 'vietnamguide-premium'); ?></p>
                    <p class="vg-toolkit-card__meta"><?php esc_html_e('Processing: 3 business days', 'vietnamguide-premium'); ?></p>
                    <div class="vg-toolkit-card__cta-wrap">
                        <a href="<?php echo esc_url(vg_home_url('plan/vietnam-evisa')); ?>" class="vg-toolkit-card__link" data-vg-event="toolkit_visa_click">
                            <span><?php esc_html_e('Check visa rules', 'vietnamguide-premium'); ?></span>
                            <span aria-hidden="true">&rarr;</span>
                        </a>
                    </div>
                </article>

                <article class="vg-toolkit-card">
                    <div class="vg-toolkit-card__top">
                        <span class="vg-toolkit-card__index"><?php esc_html_e('Daily budget', 'vietnamguide-premium'); ?></span>
                    </div>
                    <h3 class="vg-toolkit-card__heading"><?php esc_html_e('Trip Cost Calculator', 'vietnamguide-premium'); ?></h3>
                    <p class="vg-toolkit-card__text"><?php esc_html_e('Estimate daily and total costs for budget, mid-range, or upscale travel in VND, USD, EUR, GBP, or AUD.', 'vietnamguide-premium'); ?></p>
                    <p class="vg-toolkit-card__meta"><?php esc_html_e('Mid-range: ~$65–$95 / day', 'vietnamguide-premium'); ?></p>
                    <div class="vg-toolkit-card__cta-wrap">
                        <a href="<?php echo esc_url(vg_home_url('plan/vietnam-travel-cost')); ?>" class="vg-toolkit-card__link" data-vg-event="toolkit_cost_click">
                            <span><?php esc_html_e('Calculate budget', 'vietnamguide-premium'); ?></span>
                            <span aria-hidden="true">&rarr;</span>
                        </a>
                    </div>
                </article>

                <article class="vg-toolkit-card">
                    <div class="vg-toolkit-card__top">
                        <span class="vg-toolkit-card__index"><?php esc_html_e('Weather by month', 'vietnamguide-premium'); ?></span>
                    </div>
                    <h3 class="vg-toolkit-card__heading"><?php esc_html_e('Season & Weather Guide', 'vietnamguide-premium'); ?></h3>
                    <p class="vg-toolkit-card__text"><?php esc_html_e('Compare dry and rainy months across North, Central, and South Vietnam to choose the right dates.', 'vietnamguide-premium'); ?></p>
                    <p class="vg-toolkit-card__meta"><?php esc_html_e('Best overall: Nov – Apr', 'vietnamguide-premium'); ?></p>
                    <div class="vg-toolkit-card__cta-wrap">
                        <a href="<?php echo esc_url(vg_home_url('plan/best-time-to-visit-vietnam')); ?>" class="vg-toolkit-card__link" data-vg-event="toolkit_weather_click">
                            <span><?php esc_html_e('Compare months', 'vietnamguide-premium'); ?></span>
                            <span aria-hidden="true">&rarr;</span>
                        </a>
                    </div>
                </article>
            </div>
        </div>
    </section>

    <section class="vg-section vg-field-desk-showcase" id="regions" aria-labelledby="vg-field-desk-heading">
        <div class="vg-shell">
            <div class="vg-section-heading">
                <p class="vg-kicker"><?php esc_html_e('Regions', 'vietnamguide-premium'); ?></p>
                <h2 id="vg-field-desk-heading" class="heading"><?php esc_html_e('Explore Vietnam by region', 'vietnamguide-premium'); ?></h2>
                <p class="vg-toolkits-showcase__lead"><?php esc_html_e('Compare travel times, typical daily costs, weather windows, and current ticket prices across the country.', 'vietnamguide-premium'); ?></p>

                <div class="vg-field-desk-switcher" role="tablist" aria-label="<?php esc_attr_e('Regional view switcher', 'vietnamguide-premium'); ?>">
                    <button
                        type="button"
                        class="vg-field-desk-switch-btn is-active"
                        role="tab"
                        aria-selected="true"
                        aria-controls="vg-field-view-cartography"
                        id="vg-field-tab-cartography"
                        data-vg-field-switch="cartography"
                    >
                        <span><?php esc_html_e('Map & regions', 'vietnamguide-premium'); ?></span>
                    </button>
                    <button
                        type="button"
                        class="vg-field-desk-switch-btn"
                        role="tab"
                        aria-selected="false"
                        aria-controls="vg-field-view-dispatches"
                        id="vg-field-tab-dispatches"
                        data-vg-field-switch="dispatches"
                    >
                        <span><?php esc_html_e('Photos & ticket prices', 'vietnamguide-premium'); ?></span>
                    </button>
                </div>
            </div>

            <div
                class="vg-field-desk-panel is-active"
                id="vg-field-view-cartography"
                role="tabpanel"
                aria-labelledby="vg-field-tab-cartography"
                data-vg-field-panel="cartography"
            >
                <?php echo do_shortcode('[vg_interactive_map]'); ?>
            </div>

            <div
                class="vg-field-desk-panel"
                id="vg-field-view-dispatches"
                role="tabpanel"
                aria-labelledby="vg-field-tab-dispatches"
                data-vg-field-panel="dispatches"
                hidden
            >
                <?php echo do_shortcode('[vg_photo_dispatch layout="standard"]'); ?>
            </div>
        </div>
    </section>

    <section class="vg-section vg-planning-paths" aria-labelledby="vg-planning-title">
        <div class="vg-shell">
            <div class="vg-section-heading">
                <p class="vg-kicker"><?php esc_html_e('Start here', 'vietnamguide-premium'); ?></p>
                <h2 id="vg-planning-title"><?php esc_html_e('Pick your trip length or focus.', 'vietnamguide-premium'); ?></h2>
            </div>
            <div class="vg-planning-grid">
                <div>
                    <h3><?php esc_html_e('By trip length', 'vietnamguide-premium'); ?></h3>
                    <ul class="vg-link-list">
                        <?php foreach ($data['trip_lengths'] as $item) : ?>
                            <li><a href="<?php echo esc_url($item['url']); ?>" data-vg-event="route_selector_click"><?php echo esc_html($item['label']); ?><span aria-hidden="true">&rarr;</span></a></li>
                        <?php endforeach; ?>
                    </ul>
                </div>
                <div>
                    <h3><?php esc_html_e('By travel style', 'vietnamguide-premium'); ?></h3>
                    <ul class="vg-link-list">
                        <?php foreach ($data['travel_styles'] as $item) : ?>
                            <li><a href="<?php echo esc_url($item['url']); ?>" data-vg-event="route_selector_click"><?php echo esc_html($item['label']); ?><span aria-hidden="true">&rarr;</span></a></li>
                        <?php endforeach; ?>
                    </ul>
                </div>
            </div>
        </div>
    </section>

    <section id="itineraries" class="vg-section vg-itineraries" aria-labelledby="vg-itineraries-title">
        <div class="vg-shell">
            <div class="vg-section-heading">
                <p class="vg-kicker"><?php esc_html_e('Itineraries', 'vietnamguide-premium'); ?></p>
                <h2 id="vg-itineraries-title"><?php esc_html_e('Popular Vietnam routes.', 'vietnamguide-premium'); ?></h2>
            </div>
            <ol class="vg-editorial-rows">
                <?php foreach ($data['itineraries'] as $index => $item) : ?>
                    <li>
                        <a href="<?php echo esc_url($item['url']); ?>" data-vg-event="itinerary_click">
                            <span class="vg-editorial-rows__number" aria-hidden="true"><?php echo esc_html(sprintf('%02d', $index + 1)); ?></span>
                            <span><small><?php echo esc_html($item['eyebrow']); ?></small><strong><?php echo esc_html($item['title']); ?></strong></span>
                            <span><?php echo esc_html($item['fit']); ?></span>
                            <span aria-hidden="true">&rarr;</span>
                        </a>
                    </li>
                <?php endforeach; ?>
            </ol>
        </div>
    </section>

    <section class="vg-section vg-destinations" aria-labelledby="vg-destinations-title">
        <div class="vg-shell vg-destinations__layout">
            <picture class="vg-destinations__media">
                <source
                    type="image/webp"
                    srcset="<?php echo esc_url(get_theme_file_uri('/assets/images/home-editorial-720.webp')); ?> 720w, <?php echo esc_url(get_theme_file_uri('/assets/images/home-editorial.webp')); ?> 1408w"
                    sizes="(max-width: 760px) calc(100vw - 64px), (max-width: 960px) calc(100vw - 96px), min(48vw, 656px)"
                >
                <img
                    src="<?php echo esc_url(get_theme_file_uri('/assets/images/home-editorial.jpg')); ?>"
                    srcset="<?php echo esc_url(get_theme_file_uri('/assets/images/home-editorial-720.jpg')); ?> 720w, <?php echo esc_url(get_theme_file_uri('/assets/images/home-editorial.jpg')); ?> 1408w"
                    sizes="(max-width: 760px) calc(100vw - 64px), (max-width: 960px) calc(100vw - 96px), min(48vw, 656px)"
                    width="1408"
                    height="768"
                    alt="<?php esc_attr_e('Lanterns reflected on the river in Hoi An at night', 'vietnamguide-premium'); ?>"
                    loading="lazy"
                >
            </picture>
            <div>
                <p class="vg-kicker"><?php esc_html_e('Destinations', 'vietnamguide-premium'); ?></p>
                <h2 id="vg-destinations-title"><?php esc_html_e('Where to stay and what to skip.', 'vietnamguide-premium'); ?></h2>
                <ul class="vg-destination-list">
                    <?php foreach ($data['destinations'] as $item) : ?>
                        <li>
                            <a href="<?php echo esc_url($item['url']); ?>">
                                <strong><?php echo esc_html($item['title']); ?></strong>
                                <span><b><?php esc_html_e('Best for:', 'vietnamguide-premium'); ?></b> <?php echo esc_html($item['best_for']); ?></span>
                                <span><b><?php esc_html_e('Skip if:', 'vietnamguide-premium'); ?></b> <?php echo esc_html($item['skip_if']); ?></span>
                            </a>
                        </li>
                    <?php endforeach; ?>
                </ul>
            </div>
        </div>
    </section>

    <section class="vg-section vg-comparisons" aria-labelledby="vg-comparisons-title">
        <div class="vg-shell">
            <div class="vg-section-heading">
                <p class="vg-kicker"><?php esc_html_e('Comparisons', 'vietnamguide-premium'); ?></p>
                <h2 id="vg-comparisons-title"><?php esc_html_e('Side-by-side choices.', 'vietnamguide-premium'); ?></h2>
            </div>
            <ul class="vg-comparison-list">
                <?php foreach ($data['comparisons'] as $item) : ?>
                    <li><a href="<?php echo esc_url($item['url']); ?>" data-vg-event="decision_guide_click"><strong><?php echo esc_html($item['title']); ?></strong><span><?php echo esc_html($item['verdict']); ?></span><span aria-hidden="true">&rarr;</span></a></li>
                <?php endforeach; ?>
            </ul>
        </div>
    </section>

    <section class="vg-section vg-essentials" aria-labelledby="vg-essentials-title">
        <div class="vg-shell">
            <div class="vg-section-heading">
                <p class="vg-kicker"><?php esc_html_e('Practical guides', 'vietnamguide-premium'); ?></p>
                <h2 id="vg-essentials-title"><?php esc_html_e('Arrivals, money, transport, and safety.', 'vietnamguide-premium'); ?></h2>
            </div>
            <ul class="vg-essential-grid">
                <?php foreach ($data['essentials'] as $item) : ?>
                    <li><a href="<?php echo esc_url($item['url']); ?>"><strong><?php echo esc_html($item['title']); ?></strong><span><?php echo esc_html($item['meta']); ?></span><span aria-hidden="true">&rarr;</span></a></li>
                <?php endforeach; ?>
            </ul>
        </div>
    </section>

    <section class="vg-section vg-newsletter" aria-labelledby="vg-newsletter-title">
        <div class="vg-shell vg-newsletter__inner">
            <div>
                <p class="vg-kicker"><?php esc_html_e('Trip checklist', 'vietnamguide-premium'); ?></p>
                <h2 id="vg-newsletter-title"><?php esc_html_e('Prepare for your first trip to Vietnam.', 'vietnamguide-premium'); ?></h2>
            </div>
            <p><?php esc_html_e('A 24-item checklist for documents, electronics, clothes, money, and local transport — saved in your browser.', 'vietnamguide-premium'); ?></p>
            <a class="vg-button" href="<?php echo esc_url(vg_home_url('plan/vietnam-first-trip-planning-checklist')); ?>" data-vg-event="checklist_cta_click"><?php esc_html_e('Open packing checklist', 'vietnamguide-premium'); ?></a>
        </div>
    </section>
</main>
<?php get_footer(); ?>
