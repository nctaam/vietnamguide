<?php
/**
 * VietnamGuide Interactive Budget & Travel Cost Calculator Component
 *
 * Provides an interactive, zero-dependency client-side travel cost estimator
 * for travelers planning trips to Vietnam across duration, travel tiers, party size, and flights.
 *
 * @package VietnamGuide
 * @since 1.0.0
 */

if (! defined('ABSPATH')) {
    exit;
}

/**
 * Renders the interactive Vietnam travel cost calculator HTML markup and client script.
 *
 * @return string
 */
function vg_render_cost_calculator_html(): string
{
    ob_start();
    ?>
    <?php
    $calcConfig = wp_json_encode([
        'haGiang'   => esc_url(home_url('/destinations/ha-giang-loop-planning-guide/')),
        'central'   => esc_url(home_url('/itineraries/central-vietnam-itinerary/')),
        'northeast' => esc_url(home_url('/itineraries/northeast-vietnam-itinerary/')),
        'itin7'     => esc_url(home_url('/itineraries/7-days-in-vietnam/')),
        'itin10'    => esc_url(home_url('/itineraries/10-days-in-vietnam/')),
        'itin14'    => esc_url(home_url('/itineraries/14-days-in-vietnam/')),
        'itin21'    => esc_url(home_url('/itineraries/21-days-in-vietnam/')),
        'qrTitle'   => __('Vietnam Travel Budget Plan', 'vietnamguide-premium'),
    ], JSON_HEX_TAG | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    ?>
    <section class="vg-cost-calculator" id="vg-cost-calculator" data-vg-config="<?php echo esc_attr((string) $calcConfig); ?>" aria-label="<?php echo esc_attr__('Vietnam Travel Cost Calculator', 'vietnamguide-premium'); ?>">
        <div class="vg-calc-header">
            <div class="vg-calc-heading-group">
                <span class="vg-calc-badge"><?php esc_html_e('Budget Estimator', 'vietnamguide-premium'); ?></span>
                <div class="vg-calc-title" role="heading" aria-level="3"><?php esc_html_e('Vietnam Travel Cost Calculator', 'vietnamguide-premium'); ?></div>
                <p class="vg-calc-subtitle"><?php esc_html_e('Estimate daily and total spending in Vietnam by trip length, travel style, group size, and domestic flights.', 'vietnamguide-premium'); ?></p>
            </div>
            <div class="vg-calc-currency-toggle" role="group" aria-label="<?php echo esc_attr__('Currency Selection', 'vietnamguide-premium'); ?>">
                <button type="button" class="vg-calc-currency-btn is-active" data-currency="USD" aria-pressed="true">USD ($)</button>
                <button type="button" class="vg-calc-currency-btn" data-currency="VND" aria-pressed="false">VND (₫)</button>
                <button type="button" class="vg-calc-currency-btn" data-currency="EUR" aria-pressed="false">EUR (€)</button>
                <button type="button" class="vg-calc-currency-btn" data-currency="GBP" aria-pressed="false">GBP (£)</button>
                <button type="button" class="vg-calc-currency-btn" data-currency="AUD" aria-pressed="false">AUD (A$)</button>
            </div>
        </div>

        <noscript>
            <div class="vg-calc-noscript-card">
                <p>2026 Vietnam Travel Daily Budget Benchmarks (No-JavaScript Reference):</p>
                <p>Interactive calculator features require JavaScript. Typical daily costs by travel style:</p>
                <ul>
                    <li><strong>Backpacker / Budget:</strong> $32/day ($35 USD solo / ~910,000 VND / €32 / £27 / A$54) / person / day (hostel dorm or shared homestay, street food, bus transit).</li>
                    <li><strong>Mid-Range Comfort:</strong> $78/day ($80 USD solo / ~2,080,000 VND / €74 / £62 / A$122) / person / day (3-star boutique hotel, casual restaurants, Grab rides).</li>
                    <li><strong>Boutique &amp; Heritage (Luxury):</strong> $195/day (~5,070,000 VND / €179 / £150 / A$298) / person / day (5-star heritage resorts, private cruise cabins, fine dining &amp; private chauffeured AC cars).</li>
                </ul>
            </div>
        </noscript>

        <div class="vg-calc-grid">
            <!-- Left Column: Controls -->
            <div class="vg-calc-controls">
                <!-- Popular Route Presets -->
                <div class="vg-calc-field vg-calc-route-presets-field">
                    <div class="vg-calc-field-header">
                        <span class="vg-calc-field-label"><strong><?php esc_html_e('Popular Route Presets:', 'vietnamguide-premium'); ?></strong></span>
                        <span class="vg-calc-route-hint" id="vg-calc-route-active-hint"><?php esc_html_e('Choose a preset to fill in typical days', 'vietnamguide-premium'); ?></span>
                    </div>
                    <div class="vg-calc-route-chips" role="group" aria-label="<?php echo esc_attr__('Popular route presets', 'vietnamguide-premium'); ?>">
                        <button type="button" class="vg-calc-route-chip" data-route="ha-giang" title="<?php echo esc_attr__('Ha Giang Loop 4 Days', 'vietnamguide-premium'); ?>" aria-pressed="false">Ha Giang Loop (4d)</button>
                        <button type="button" class="vg-calc-route-chip" data-route="da-nang-hoi-an" title="<?php echo esc_attr__('Da Nang & Hoi An 5 Days', 'vietnamguide-premium'); ?>" aria-pressed="false">Da Nang &amp; Hoi An (5d)</button>
                        <button type="button" class="vg-calc-route-chip" data-route="hanoi-ninh-binh-halong" title="<?php echo esc_attr__('Hanoi, Ninh Binh & Ha Long 4 Days', 'vietnamguide-premium'); ?>" aria-pressed="false">Hanoi - Bay (4d)</button>
                        <button type="button" class="vg-calc-route-chip" data-route="classic-10d" title="<?php echo esc_attr__('Classic North-to-South 10 Days', 'vietnamguide-premium'); ?>" aria-pressed="false">North-to-South (10d)</button>
                    </div>
                </div>

                <!-- Duration Slider -->
                <div class="vg-calc-field">
                    <div class="vg-calc-field-header">
                        <label for="vg-calc-days-slider" class="vg-calc-field-label">
                            <strong><?php esc_html_e('Trip Duration:', 'vietnamguide-premium'); ?></strong>
                            <span class="vg-calc-field-value" id="vg-calc-days-display">10 <?php esc_html_e('Days', 'vietnamguide-premium'); ?></span>
                        </label>
                    </div>
                    <div class="vg-calc-slider-wrapper">
                        <input type="range" id="vg-calc-days-slider" class="vg-calc-slider" min="3" max="30" value="10" step="1" aria-valuemin="3" aria-valuemax="30" aria-valuenow="10" aria-describedby="vg-calc-presets-group" />
                    </div>
                    <div class="vg-calc-presets" id="vg-calc-presets-group" role="group" aria-label="<?php echo esc_attr__('Quick duration presets', 'vietnamguide-premium'); ?>">
                        <button type="button" class="vg-calc-preset-chip" data-days="7" aria-pressed="false">7d (Highlights)</button>
                        <button type="button" class="vg-calc-preset-chip is-active" data-days="10" aria-pressed="true">10d (Classic)</button>
                        <button type="button" class="vg-calc-preset-chip" data-days="14" aria-pressed="false">14d (Balanced)</button>
                        <button type="button" class="vg-calc-preset-chip" data-days="21" aria-pressed="false">21d (In-Depth)</button>
                    </div>
                </div>

                <!-- Travel Style / Tier -->
                <div class="vg-calc-field">
                    <span class="vg-calc-field-label"><strong><?php esc_html_e('Travel Style:', 'vietnamguide-premium'); ?></strong></span>
                    <div class="vg-calc-style-options" role="radiogroup" aria-label="<?php echo esc_attr__('Travel comfort tier', 'vietnamguide-premium'); ?>">
                        <label class="vg-calc-style-card">
                            <input type="radio" name="vg_travel_style" value="backpacker" class="vg-calc-radio" />
                            <div class="vg-calc-style-body">
                                <div class="vg-calc-style-top">
                                    <span class="vg-calc-style-name"><?php esc_html_e('Backpacker / Budget', 'vietnamguide-premium'); ?></span>
                                    <span class="vg-calc-style-rate">~$35 / day</span>
                                </div>
                                <span class="vg-calc-style-desc"><?php esc_html_e('Hostels & homestays, authentic street food stalls, trains & sleeper buses, self-guided visits.', 'vietnamguide-premium'); ?></span>
                            </div>
                        </label>

                        <label class="vg-calc-style-card is-selected">
                            <input type="radio" name="vg_travel_style" value="midrange" class="vg-calc-radio" checked />
                            <div class="vg-calc-style-body">
                                <div class="vg-calc-style-top">
                                    <span class="vg-calc-style-name"><?php esc_html_e('Mid-Range Comfort', 'vietnamguide-premium'); ?> <span class="vg-calc-tag-rec"><?php esc_html_e('Popular', 'vietnamguide-premium'); ?></span></span>
                                    <span class="vg-calc-style-rate">~$80 / day</span>
                                </div>
                                <span class="vg-calc-style-desc"><?php esc_html_e('3–4 star boutique hotels, local restaurants and street food, Grab rides, and small-group day tours.', 'vietnamguide-premium'); ?></span>
                            </div>
                        </label>

                        <label class="vg-calc-style-card">
                            <input type="radio" name="vg_travel_style" value="luxury" class="vg-calc-radio" />
                            <div class="vg-calc-style-body">
                                <div class="vg-calc-style-top">
                                    <span class="vg-calc-style-name"><?php esc_html_e('Boutique & Heritage', 'vietnamguide-premium'); ?></span>
                                    <span class="vg-calc-style-rate">~$195 / day</span>
                                </div>
                                <span class="vg-calc-style-desc"><?php esc_html_e('5 Star heritage resorts, private cruise cabins, fine dining & rooftop lounges, private chauffeured AC cars.', 'vietnamguide-premium'); ?></span>
                            </div>
                        </label>
                    </div>
                </div>

                <!-- Party Size & Domestic Flights in 2 Sub-columns -->
                <div class="vg-calc-dual-fields">
                    <!-- Party Size -->
                    <div class="vg-calc-field">
                        <span class="vg-calc-field-label"><strong><?php esc_html_e('Party Size:', 'vietnamguide-premium'); ?></strong></span>
                        <div class="vg-calc-pill-group" role="group" aria-label="<?php echo esc_attr__('Party size', 'vietnamguide-premium'); ?>">
                            <button type="button" class="vg-calc-pill-btn" data-party="1" aria-pressed="false">1 (Solo)</button>
                            <button type="button" class="vg-calc-pill-btn is-active" data-party="2" aria-pressed="true">2 (Couple)</button>
                            <button type="button" class="vg-calc-pill-btn" data-party="3" aria-pressed="false">3 (Group)</button>
                            <button type="button" class="vg-calc-pill-btn" data-party="4" aria-pressed="false">4 (Family)</button>
                        </div>
                    </div>

                    <!-- Domestic Flights -->
                    <div class="vg-calc-field">
                        <span class="vg-calc-field-label"><strong><?php esc_html_e('Domestic Flights:', 'vietnamguide-premium'); ?></strong></span>
                        <div class="vg-calc-pill-group" role="group" aria-label="<?php echo esc_attr__('Domestic flights count', 'vietnamguide-premium'); ?>">
                            <button type="button" class="vg-calc-pill-btn" data-flights="0" aria-pressed="false">0 (Overland)</button>
                            <button type="button" class="vg-calc-pill-btn" data-flights="1" aria-pressed="false">1 Flight</button>
                            <button type="button" class="vg-calc-pill-btn is-active" data-flights="2" aria-pressed="true">2 Flights</button>
                            <button type="button" class="vg-calc-pill-btn" data-flights="3" aria-pressed="false">3 Flights</button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Right Column: Live Results & Visual Breakdown -->
            <div class="vg-calc-results">
                <div class="vg-calc-summary-card">
                    <div class="vg-calc-summary-header">
                        <span class="vg-calc-summary-badge"><?php esc_html_e('Estimated Budget', 'vietnamguide-premium'); ?></span>
                        <span class="vg-calc-daily-rate" id="vg-calc-daily-display">~$78 / person / day</span>
                    </div>

                    <div class="vg-calc-total-wrap">
                        <div class="vg-calc-total-main" id="vg-calc-total-display">$1,563</div>
                        <div class="vg-calc-total-converted" id="vg-calc-total-converted-display">≈ 40,600,000 VND</div>
                    </div>

                    <div class="vg-calc-parties-note" id="vg-calc-parties-display"><?php esc_html_e('Total for 2 travelers (10 days with shared accommodation)', 'vietnamguide-premium'); ?></div>

                    <!-- Visual Proportion Bar -->
                    <div class="vg-calc-bar-wrapper">
                        <div class="vg-calc-bar-labels">
                            <span class="vg-bar-label-item"><span class="vg-bar-dot vg-dot-stay"></span> <?php esc_html_e('Stay', 'vietnamguide-premium'); ?></span>
                            <span class="vg-bar-label-item"><span class="vg-bar-dot vg-dot-food"></span> <?php esc_html_e('Food', 'vietnamguide-premium'); ?></span>
                            <span class="vg-bar-label-item"><span class="vg-bar-dot vg-dot-transit"></span> <?php esc_html_e('Transit', 'vietnamguide-premium'); ?></span>
                            <span class="vg-bar-label-item"><span class="vg-bar-dot vg-dot-tours"></span> <?php esc_html_e('Activities', 'vietnamguide-premium'); ?></span>
                        </div>
                        <div class="vg-calc-bar" role="img" aria-label="<?php echo esc_attr__('Cost breakdown by category', 'vietnamguide-premium'); ?>">
                            <div class="vg-bar-segment vg-seg-stay" id="vg-bar-stay" style="width: 30%;"></div>
                            <div class="vg-bar-segment vg-seg-food" id="vg-bar-food" style="width: 31%;"></div>
                            <div class="vg-bar-segment vg-seg-transit" id="vg-bar-transit" style="width: 25%;"></div>
                            <div class="vg-bar-segment vg-seg-tours" id="vg-bar-tours" style="width: 14%;"></div>
                        </div>
                    </div>

                    <!-- Line items list -->
                    <ul class="vg-calc-breakdown-list">
                        <li class="vg-calc-item">
                            <div class="vg-calc-item-left">
                                <span class="vg-bar-dot vg-dot-stay"></span>
                                <span class="vg-calc-item-name"><?php esc_html_e('Accommodation (Hotels / Homestays)', 'vietnamguide-premium'); ?></span>
                            </div>
                            <div class="vg-calc-item-right">
                                <span class="vg-calc-item-amount" id="vg-amt-stay">$473</span>
                                <span class="vg-calc-item-pct" id="vg-pct-stay">(30%)</span>
                            </div>
                        </li>
                        <li class="vg-calc-item">
                            <div class="vg-calc-item-left">
                                <span class="vg-bar-dot vg-dot-food"></span>
                                <span class="vg-calc-item-name"><?php esc_html_e('Food, Street Snacks & Drinks', 'vietnamguide-premium'); ?></span>
                            </div>
                            <div class="vg-calc-item-right">
                                <span class="vg-calc-item-amount" id="vg-amt-food">$480</span>
                                <span class="vg-calc-item-pct" id="vg-pct-food">(31%)</span>
                            </div>
                        </li>
                        <li class="vg-calc-item">
                            <div class="vg-calc-item-left">
                                <span class="vg-bar-dot vg-dot-transit"></span>
                                <span class="vg-calc-item-name"><?php esc_html_e('Local Transport & Domestic Flights', 'vietnamguide-premium'); ?></span>
                            </div>
                            <div class="vg-calc-item-right">
                                <span class="vg-calc-item-amount" id="vg-amt-transit">$390</span>
                                <span class="vg-calc-item-pct" id="vg-pct-transit">(25%)</span>
                            </div>
                        </li>
                        <li class="vg-calc-item">
                            <div class="vg-calc-item-left">
                                <span class="vg-bar-dot vg-dot-tours"></span>
                                <span class="vg-calc-item-name"><?php esc_html_e('Sightseeing, Passes & Activities', 'vietnamguide-premium'); ?></span>
                            </div>
                            <div class="vg-calc-item-right">
                                <span class="vg-calc-item-amount" id="vg-amt-tours">$220</span>
                                <span class="vg-calc-item-pct" id="vg-pct-tours">(14%)</span>
                            </div>
                        </li>
                    </ul>

                    <!-- Route Profile Verified Cost Card -->
                    <div class="vg-calc-route-profile" id="vg-calc-route-profile" aria-live="polite">
                        <div class="vg-calc-rp-header">
                            <span class="vg-calc-rp-badge" id="vg-calc-rp-badge"><?php esc_html_e('Route Breakdown', 'vietnamguide-premium'); ?></span>
                            <div class="vg-calc-rp-title" id="vg-calc-rp-title"><?php esc_html_e('Verified Local Route Costs', 'vietnamguide-premium'); ?></div>
                        </div>
                        <ul class="vg-calc-rp-items" id="vg-calc-rp-items"></ul>
                        <a href="#" class="vg-calc-rp-link" id="vg-calc-rp-link">
                            <span id="vg-calc-rp-link-text"><?php esc_html_e('View Detailed Route Budget Guide', 'vietnamguide-premium'); ?></span> &rarr;
                        </a>
                    </div>

                    <p class="vg-calc-disclaimer"><?php esc_html_e('*Estimates reflect real-world on-the-ground spending in Vietnam including entrance fees, tips, Grab rides, and cafe stops. Excludes international return flights.', 'vietnamguide-premium'); ?></p>

                    <div class="vg-calc-actions">
                        <button type="button" class="vg-calc-btn-copy" id="vg-calc-copy-btn">
                            <svg class="vg-calc-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
                            <span><?php esc_html_e('Copy Budget Summary', 'vietnamguide-premium'); ?></span>
                        </button>
                        <button type="button" class="vg-calc-btn-reset" id="vg-calc-reset-btn"><?php esc_html_e('Reset', 'vietnamguide-premium'); ?></button>
                    </div>

                    <div class="vg-tool-share-bar">
                        <span class="vg-share-label"><?php esc_html_e('Share Plan:', 'vietnamguide-premium'); ?></span>
                        <button type="button" class="vg-btn-share" id="vg-calc-share-link">
                            <span><?php esc_html_e('Copy Link', 'vietnamguide-premium'); ?></span>
                        </button>
                        <a href="#" class="vg-btn-share vg-btn-share--wa" id="vg-calc-share-wa" target="_blank" rel="noopener noreferrer">
                            <span>WhatsApp</span>
                        </a>
                        <a href="#" class="vg-btn-share vg-btn-share--tg" id="vg-calc-share-tg" target="_blank" rel="noopener noreferrer">
                            <span>Telegram</span>
                        </a>
                        <button type="button" class="vg-btn-share vg-btn-share--qr" id="vg-calc-share-qr" aria-label="<?php esc_attr_e('Show QR code for mobile', 'vietnamguide-premium'); ?>">
                            <span><?php esc_html_e('QR to Phone', 'vietnamguide-premium'); ?></span>
                        </button>
                    </div>

                    <details class="vg-calc-official-tariffs">
                        <summary class="vg-calc-tariffs-summary">
                            <span><?php esc_html_e('2025–2026 Entrance Tickets, Ferries & Cable Car Prices', 'vietnamguide-premium'); ?></span>
                            <span class="vg-calc-tariffs-badge"><?php esc_html_e('2025–2026 Rates', 'vietnamguide-premium'); ?></span>
                        </summary>
                        <div class="vg-calc-tariffs-table-wrap">
                            <table class="vg-calc-tariffs-table">
                                <caption><?php esc_html_e('Official 2025–2026 entrance fees, boat charters, cable cars, and island ferry prices across Vietnam (in VND)', 'vietnamguide-premium'); ?></caption>
                                <thead>
                                    <tr>
                                        <th scope="col"><?php esc_html_e('Region', 'vietnamguide-premium'); ?></th>
                                        <th scope="col"><?php esc_html_e('Site or Transport', 'vietnamguide-premium'); ?></th>
                                        <th scope="col"><?php esc_html_e('Adult Price (VND)', 'vietnamguide-premium'); ?></th>
                                        <th scope="col"><?php esc_html_e('Ticket Notes', 'vietnamguide-premium'); ?></th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Hue Imperial Capital', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Imperial Citadel / Royal Tombs (Minh Mang, Tu Duc, Khai Dinh)', 'vietnamguide-premium'); ?></td>
                                        <td>200,000 / 150,000 VND</td>
                                        <td><?php esc_html_e('3-Site Combo (Citadel + 2 Tombs): 420,000 VND; 4-Site Combo: 530,000 VND (valid 2 days)', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Hoi An & My Son', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Hoi An Ancient Town Coupon / My Son Cham Sanctuary', 'vietnamguide-premium'); ?></td>
                                        <td>120,000 / 150,000 VND</td>
                                        <td><?php esc_html_e('Hoi An coupon covers 5 heritage sites + pedestrian zone (international pass); My Son includes electric buggy shuttle', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Ninh Binh Karst', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Trang An Boat Circuit / Tam Coc Sampan / Mua Cave Peak', 'vietnamguide-premium'); ?></td>
                                        <td>300,000 / 250,000 / 150,000 VND</td>
                                        <td><?php esc_html_e('Rowing boat seat included (4 adults/boat at Trang An; 2 foreign adults/boat at Tam Coc); Trang An 300,000 VND (effective Jan 1, 2026); Tam Coc 250,000 VND standard or 350,000 VND with electric buggy; Hang Mua 150,000 VND', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Ha Long Bay', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Day Sightseeing Routes 1 & 2 / Overnight Conservation Pass', 'vietnamguide-premium'); ?></td>
                                        <td>310,000 / 610,000–810,000 VND</td>
                                        <td><?php esc_html_e('Includes bay sightseeing/overnight permit (250,000 day; 550,000 1-night; 750,000 2-night) + 60,000 VND Tuan Chau / Halong port passenger fee', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Phong Nha-Ke Bang', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Phong Nha Cave / Paradise Cave / Dark Cave Zipline', 'vietnamguide-premium'); ?></td>
                                        <td>150,000 / 270,000 / 450,000 VND</td>
                                        <td><?php esc_html_e('Phong Nha requires 700,000 VND dragon boat charter along Son River (shared up to 12 passengers)', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Hanoi Capital', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Temple of Literature / Thang Long Citadel / Hoa Lo Prison', 'vietnamguide-premium'); ?></td>
                                        <td>70,000 / 100,000 / 50,000 VND</td>
                                        <td><?php esc_html_e('50% concession discount for students and seniors aged 60+ with valid identification', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Ho Chi Minh City', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('War Remnants Museum / Independence Palace / Cu Chi Tunnels (Ben Dinh & Ben Duoc)', 'vietnamguide-premium'); ?></td>
                                        <td>60,000 / 40,000–80,000 / 135,000 VND</td>
                                        <td><?php esc_html_e('War Remnants Museum is 60,000 VND (effective Oct 1, 2026 under HCMC Res 29/2026/NQ-HDND); Independence Palace is 40,000 VND main hall or 80,000 VND with Exhibit Building; Cu Chi foreign visitor fee is 135,000 VND at both Ben Dinh & Ben Duoc (35k entry + 100k mandatory guide/service, effective Feb 1, 2026)', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Alpine Cable Cars', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Fansipan Legend (Sa Pa) / Ba Na Hills / Hon Thom (Phu Quoc)', 'vietnamguide-premium'); ?></td>
                                        <td>850,000 / 1,000,000 / 850,000 VND</td>
                                        <td><?php esc_html_e('Round-trip adult cabin pass; Ba Na Hills 1,000,000 VND pass is valid for 3 consecutive days (72h) in 2026; Hon Thom includes Aquatopia Water Park; Fansipan summit funicular billed separately (170,000 VND upward / 150,000 VND downward)', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Island Catamarans', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Ha Tien–Phu Quoc / Rach Gia–Phu Quoc / Tran De–Con Dao Ferry', 'vietnamguide-premium'); ?></td>
                                        <td>230,000 / 340,000 / 390,000 VND</td>
                                        <td><?php esc_html_e('One-way Economy seat on Superdong or Phu Quoc Express catamaran (1.25–2.5 hrs transit; VIP cabin 350,000–590,000 VND)', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('ATM & Cash Exchange', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('VPBank vs Vietcombank / BIDV Foreign Card Access Fees', 'vietnamguide-premium'); ?></td>
                                        <td>0 VND vs 50,000–66,000 VND</td>
                                        <td><?php esc_html_e('VPBank charges 0 VND ATM fee with up to 10M VND limit; Vietcombank charges 50,000–66,000 VND fee; Ha Trung gold shops exchange crisp 100 USD bills', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                    <tr>
                                        <th scope="row"><?php esc_html_e('Far North Frontier', 'vietnamguide-premium'); ?></th>
                                        <td><?php esc_html_e('Ban Gioc Waterfall (Cao Bang) / Nho Que River Boat (Tu San)', 'vietnamguide-premium'); ?></td>
                                        <td>40,000 / 150,000 VND</td>
                                        <td><?php esc_html_e('Quay Son bamboo raft optional (50,000 VND); Nho Que 150,000 VND adult ticket (80,000 VND child <=1.2m) includes round-trip shuttle to dock', 'vietnamguide-premium'); ?></td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </details>

                    <div class="vg-calc-next-steps vg-tool-synergy-bar">
                        <div class="vg-calc-ns-title"><?php esc_html_e('More Planning Tools', 'vietnamguide-premium'); ?></div>
                        <div class="vg-calc-ns-grid">
                            <a href="<?php echo esc_url(home_url('/itineraries/')); ?>" class="vg-calc-ns-card vg-synergy-bridge" id="vg-calc-ns-itin-card">
                                <span class="vg-calc-ns-badge"><?php esc_html_e('Matched Route', 'vietnamguide-premium'); ?></span>
                                <strong id="vg-calc-ns-itin-label"><?php esc_html_e('Explore 10-Day Classic Route', 'vietnamguide-premium'); ?></strong>
                                <span class="vg-calc-ns-sub"><?php esc_html_e('Day-by-day stops matching your budget', 'vietnamguide-premium'); ?> &rarr;</span>
                            </a>
                            <a href="<?php echo esc_url(home_url('/plan/vietnam-evisa/')); ?>" class="vg-calc-ns-card vg-synergy-bridge">
                                <span class="vg-calc-ns-badge"><?php esc_html_e('Entry & Visa', 'vietnamguide-premium'); ?></span>
                                <strong><?php esc_html_e('Check Visa Exemption Rules', 'vietnamguide-premium'); ?></strong>
                                <span class="vg-calc-ns-sub"><?php esc_html_e('45-day exemption (24 countries) vs $25/$50 e-visa', 'vietnamguide-premium'); ?> &rarr;</span>
                            </a>
                            <a href="<?php echo esc_url(home_url('/plan/vietnam-airport-arrival-checklist/')); ?>" class="vg-calc-ns-card vg-synergy-bridge">
                                <span class="vg-calc-ns-badge"><?php esc_html_e('Airport Transit', 'vietnamguide-premium'); ?></span>
                                <strong><?php esc_html_e('Airport Arrivals & Fares', 'vietnamguide-premium'); ?></strong>
                                <span class="vg-calc-ns-sub"><?php esc_html_e('Grab bays & fares for 9 airports (HAN, SGN, DAD...)', 'vietnamguide-premium'); ?> &rarr;</span>
                            </a>
                            <a href="<?php echo esc_url(home_url('/plan/best-time-to-visit-vietnam/')); ?>" class="vg-calc-ns-card vg-synergy-bridge">
                                <span class="vg-calc-ns-badge"><?php esc_html_e('Weather & Seasons', 'vietnamguide-premium'); ?></span>
                                <strong><?php esc_html_e('Weather & Best Time to Visit', 'vietnamguide-premium'); ?></strong>
                                <span class="vg-calc-ns-sub"><?php esc_html_e('Monthly rainfall & regional temperatures', 'vietnamguide-premium'); ?> &rarr;</span>
                            </a>
                            <a href="<?php echo esc_url(home_url('/plan/vietnam-first-trip-planning-checklist/')); ?>" class="vg-calc-ns-card vg-synergy-bridge">
                                <span class="vg-calc-ns-badge"><?php esc_html_e('Packing & Gear', 'vietnamguide-premium'); ?></span>
                                <strong><?php esc_html_e('Packing Checklist', 'vietnamguide-premium'); ?></strong>
                                <span class="vg-calc-ns-sub"><?php esc_html_e('24-item trip prep checklist saved in your browser', 'vietnamguide-premium'); ?> &rarr;</span>
                            </a>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div id="vg-calc-aria-status" class="screen-reader-text" role="status" aria-live="polite" aria-atomic="true"></div>
    </section>

    <?php
    return (string) ob_get_clean();
}

/**
 * Shortcode handler for [vg_cost_calculator].
 *
 * @return string
 */
function vg_cost_calculator_shortcode(): string
{
    if (function_exists('vg_enqueue_toolkit_style')) {
        vg_enqueue_toolkit_style('cost-calculator');
    }
    return vg_render_cost_calculator_html();
}
add_shortcode('vg_cost_calculator', 'vg_cost_calculator_shortcode');

/**
 * Renders an interactive, embeddable route budget widget for a specific itinerary route.
 *
 * @param array $args Widget configuration arguments.
 * @return string HTML markup and client script.
 */
function vg_render_route_budget_widget(array $args = []): string
{
    static $widget_count = 0;
    $widget_count++;
    $uid = 'vg-rb-' . $widget_count . '-' . substr(md5(uniqid('', true)), 0, 6);

    $route = isset($args['route']) ? sanitize_key($args['route']) : 'ha-giang';
    if (! in_array($route, ['ha-giang', 'da-nang-hoi-an', 'hanoi-ninh-binh-halong', 'classic-10d'], true)) {
        $route = 'ha-giang';
    }
    $customDays  = isset($args['days']) ? max(0, (int) $args['days']) : 0;
    $initialTier = isset($args['tier']) ? sanitize_key($args['tier']) : '';

    $configs = [
        'ha-giang' => [
            'name'       => __('Ha Giang Loop 4D3N Budget', 'vietnamguide-premium'),
            'badge'      => __('Mountain Motorbike Route', 'vietnamguide-premium'),
            'days'       => 4,
            'guide_url'  => home_url('/destinations/ha-giang-loop-planning-guide/'),
            'modes'      => [
                'mode_a' => [
                    'key'        => 'self_drive',
                    'label'      => __('Self-Drive Motorbike', 'vietnamguide-premium'),
                    'tag'        => __('Budget Option', 'vietnamguide-premium'),
                    'total_usd'  => 162,
                    'total_vnd'  => 4212000,
                    'stay_usd'   => 36,
                    'food_usd'   => 38,
                    'trans_usd'  => 72,
                    'act_usd'    => 16,
                    'calc_tier'  => 'backpacker',
                    'items'      => [
                        ['name' => __('Round-trip VIP Cabin Bus (Hanoi - Ha Giang)', 'vietnamguide-premium'), 'usd' => 28, 'vnd' => 728000],
                        ['name' => __('Semi-Automatic Motorbike Rental (4 days)', 'vietnamguide-premium'), 'usd' => 36, 'vnd' => 936000],
                        ['name' => __('Petrol for 380km Mountain Passes', 'vietnamguide-premium'), 'usd' => 8, 'vnd' => 208000],
                        ['name' => __('Authentic Homestays (Du Gia, Dong Van, Meo Vac - 3N)', 'vietnamguide-premium'), 'usd' => 36, 'vnd' => 936000],
                        ['name' => __('Family Dinners & Local Market Eats', 'vietnamguide-premium'), 'usd' => 38, 'vnd' => 988000],
                        ['name' => __('Dong Van Karst Plateau Permit & Nho Que Boat', 'vietnamguide-premium'), 'usd' => 16, 'vnd' => 416000],
                    ],
                ],
                'mode_b' => [
                    'key'        => 'easy_rider',
                    'label'      => __('Easy Rider (Local Driver-Guide)', 'vietnamguide-premium'),
                    'tag'        => __('Recommended for Safety', 'vietnamguide-premium'),
                    'total_usd'  => 240,
                    'total_vnd'  => 6240000,
                    'stay_usd'   => 45,
                    'food_usd'   => 45,
                    'trans_usd'  => 132,
                    'act_usd'    => 18,
                    'calc_tier'  => 'midrange',
                    'items'      => [
                        ['name' => __('Round-trip VIP Cabin Bus (Hanoi - Ha Giang)', 'vietnamguide-premium'), 'usd' => 28, 'vnd' => 728000],
                        ['name' => __('Licensed Easy Rider Driver-Guide + Fuel & Helmet', 'vietnamguide-premium'), 'usd' => 104, 'vnd' => 2704000],
                        ['name' => __('Private Room Homestay Upgrades (3 nights)', 'vietnamguide-premium'), 'usd' => 45, 'vnd' => 1170000],
                        ['name' => __('All Communal Family Dinners & Breakfasts', 'vietnamguide-premium'), 'usd' => 45, 'vnd' => 1170000],
                        ['name' => __('Border Permit, Tu San Boat & Viewpoint Passes', 'vietnamguide-premium'), 'usd' => 18, 'vnd' => 468000],
                    ],
                ],
            ],
        ],
        'da-nang-hoi-an' => [
            'name'       => __('Da Nang & Hoi An 5D4N Budget', 'vietnamguide-premium'),
            'badge'      => __('Heritage & Coastal Route', 'vietnamguide-premium'),
            'days'       => 5,
            'guide_url'  => home_url('/itineraries/central-vietnam-itinerary/'),
            'modes'      => [
                'mode_a' => [
                    'key'        => 'backpacker',
                    'label'      => __('Backpacker / Hostels', 'vietnamguide-premium'),
                    'tag'        => __('Budget Solo', 'vietnamguide-premium'),
                    'total_usd'  => 175,
                    'total_vnd'  => 4550000,
                    'stay_usd'   => 48,
                    'food_usd'   => 50,
                    'trans_usd'  => 45,
                    'act_usd'    => 32,
                    'calc_tier'  => 'backpacker',
                    'items'      => [
                        ['name' => __('DAD Airport Bus & GrabBike Rides', 'vietnamguide-premium'), 'usd' => 27, 'vnd' => 702000],
                        ['name' => __('Shared Shuttle to Hoi An Ancient Town', 'vietnamguide-premium'), 'usd' => 18, 'vnd' => 468000],
                        ['name' => __('Social Hostel Dorms / Homestays (4 nights)', 'vietnamguide-premium'), 'usd' => 48, 'vnd' => 1248000],
                        ['name' => __('Street Food (Mi Quang, Cao Lau, Banh Mi Phuong)', 'vietnamguide-premium'), 'usd' => 50, 'vnd' => 1300000],
                        ['name' => __('Hoi An 5-Attraction Pass (120,000 VND) & Marble Mountains', 'vietnamguide-premium'), 'usd' => 10, 'vnd' => 260000],
                        ['name' => __('Cham Islands / Basket Boat & An Bang Beach Bicycle', 'vietnamguide-premium'), 'usd' => 22, 'vnd' => 572000],
                    ],
                ],
                'mode_b' => [
                    'key'        => 'midrange',
                    'label'      => __('Mid-Range Comfort', 'vietnamguide-premium'),
                    'tag'        => __('Most Popular', 'vietnamguide-premium'),
                    'total_usd'  => 410,
                    'total_vnd'  => 10660000,
                    'stay_usd'   => 160,
                    'food_usd'   => 115,
                    'trans_usd'  => 70,
                    'act_usd'    => 65,
                    'calc_tier'  => 'midrange',
                    'items'      => [
                        ['name' => __('Private Car Transfers (DAD Airport & Hai Van Pass)', 'vietnamguide-premium'), 'usd' => 70, 'vnd' => 1820000],
                        ['name' => __('Boutique Riverside & Beach Hotels with Pool (4N)', 'vietnamguide-premium'), 'usd' => 160, 'vnd' => 4160000],
                        ['name' => __('Mix of Local Cafes, Bistros & Seafood Dinners', 'vietnamguide-premium'), 'usd' => 115, 'vnd' => 2990000],
                        ['name' => __('Hoi An Ticket + Ba Na Hills / Golden Bridge', 'vietnamguide-premium'), 'usd' => 45, 'vnd' => 1170000],
                        ['name' => __('Cocktails & An Bang Beach Loungers', 'vietnamguide-premium'), 'usd' => 20, 'vnd' => 520000],
                    ],
                ],
            ],
        ],
        'hanoi-ninh-binh-halong' => [
            'name'       => __('Hanoi, Ninh Binh & Ha Long 4D3N Budget', 'vietnamguide-premium'),
            'badge'      => __('Northern Landscapes & Cruise', 'vietnamguide-premium'),
            'days'       => 4,
            'guide_url'  => home_url('/itineraries/northeast-vietnam-itinerary/'),
            'modes'      => [
                'mode_a' => [
                    'key'        => 'day_cruise',
                    'label'      => __('Day Cruise + Countryside', 'vietnamguide-premium'),
                    'tag'        => __('Lower Cost', 'vietnamguide-premium'),
                    'total_usd'  => 210,
                    'total_vnd'  => 5460000,
                    'stay_usd'   => 68,
                    'food_usd'   => 58,
                    'trans_usd'  => 46,
                    'act_usd'    => 38,
                    'calc_tier'  => 'backpacker',
                    'items'      => [
                        ['name' => __('Luxury Limousine Vans (Hanoi - Ninh Binh - Bay)', 'vietnamguide-premium'), 'usd' => 46, 'vnd' => 1196000],
                        ['name' => __('Trang An Eco Boat Tour & Hang Mua Peak', 'vietnamguide-premium'), 'usd' => 26, 'vnd' => 676000],
                        ['name' => __('Ninh Binh Karst Bungalow (1 night)', 'vietnamguide-premium'), 'usd' => 30, 'vnd' => 780000],
                        ['name' => __('Full-Day Ha Long Bay Cruise (6 hours with lunch)', 'vietnamguide-premium'), 'usd' => 48, 'vnd' => 1248000],
                        ['name' => __('Hanoi Old Quarter Boutique Hotel (2 nights)', 'vietnamguide-premium'), 'usd' => 60, 'vnd' => 1560000],
                    ],
                ],
                'mode_b' => [
                    'key'        => 'overnight_cruise',
                    'label'      => __('2D1N Boutique Overnight Cruise', 'vietnamguide-premium'),
                    'tag'        => __('Overnight Cruise', 'vietnamguide-premium'),
                    'total_usd'  => 395,
                    'total_vnd'  => 10270000,
                    'stay_usd'   => 195,
                    'food_usd'   => 75,
                    'trans_usd'  => 55,
                    'act_usd'    => 70,
                    'calc_tier'  => 'midrange',
                    'items'      => [
                        ['name' => __('Door-to-Door Limousine Transfers', 'vietnamguide-premium'), 'usd' => 55, 'vnd' => 1430000],
                        ['name' => __('Trang An Boat Pass & Local Guide in Ninh Binh', 'vietnamguide-premium'), 'usd' => 40, 'vnd' => 1040000],
                        ['name' => __('Ninh Binh Riverside Eco-Resort (1 night)', 'vietnamguide-premium'), 'usd' => 55, 'vnd' => 1430000],
                        ['name' => __('4-Star Boutique Cruise Cabin (All meals, kayaking, cave)', 'vietnamguide-premium'), 'usd' => 180, 'vnd' => 4680000],
                        ['name' => __('Hanoi French Quarter / Old Quarter Stay (1 night)', 'vietnamguide-premium'), 'usd' => 65, 'vnd' => 1690000],
                    ],
                ],
            ],
        ],
        'classic-10d' => [
            'name'       => __('Classic 10-Day North-to-South Budget', 'vietnamguide-premium'),
            'badge'      => __('Hanoi, Ha Long, Hoi An & HCMC', 'vietnamguide-premium'),
            'days'       => 10,
            'guide_url'  => home_url('/itineraries/10-days-in-vietnam/'),
            'modes'      => [
                'mode_a' => [
                    'key'        => 'backpacker',
                    'label'      => __('Backpacker / Sleeper Train & Hostels', 'vietnamguide-premium'),
                    'tag'        => __('Budget Option', 'vietnamguide-premium'),
                    'total_usd'  => 420,
                    'total_vnd'  => 10920000,
                    'stay_usd'   => 125,
                    'food_usd'   => 110,
                    'trans_usd'  => 105,
                    'act_usd'    => 80,
                    'calc_tier'  => 'backpacker',
                    'items'      => [
                        ['name' => __('Domestic Flight (DAD to SGN) + Sleeper Train (HAN to DAD)', 'vietnamguide-premium'), 'usd' => 85, 'vnd' => 2210000],
                        ['name' => __('Social Hostels & Homestays (9 nights)', 'vietnamguide-premium'), 'usd' => 125, 'vnd' => 3250000],
                        ['name' => __('Daily Street Food, Egg Coffee & Market Meals', 'vietnamguide-premium'), 'usd' => 110, 'vnd' => 2860000],
                        ['name' => __('Ha Long Day Cruise, Hoi An Pass & Cu Chi Tunnels', 'vietnamguide-premium'), 'usd' => 80, 'vnd' => 2080000],
                        ['name' => __('Airport Buses (86/109) & GrabBike Rides', 'vietnamguide-premium'), 'usd' => 20, 'vnd' => 520000],
                    ],
                ],
                'mode_b' => [
                    'key'        => 'midrange',
                    'label'      => __('Mid-Range Comfort / Boutique & 2 Flights', 'vietnamguide-premium'),
                    'tag'        => __('Most Popular', 'vietnamguide-premium'),
                    'total_usd'  => 940,
                    'total_vnd'  => 24440000,
                    'stay_usd'   => 380,
                    'food_usd'   => 210,
                    'trans_usd'  => 175,
                    'act_usd'    => 175,
                    'calc_tier'  => 'midrange',
                    'items'      => [
                        ['name' => __('2 Domestic Flights (HAN to DAD & DAD to SGN with 20kg bag)', 'vietnamguide-premium'), 'usd' => 135, 'vnd' => 3510000],
                        ['name' => __('Boutique Hotels in Hanoi, Hoi An & District 1 (8 nights)', 'vietnamguide-premium'), 'usd' => 380, 'vnd' => 9880000],
                        ['name' => __('2D1N Ha Long / Lan Ha Bay Boutique Overnight Cruise', 'vietnamguide-premium'), 'usd' => 145, 'vnd' => 3770000],
                        ['name' => __('Bistros, Specialty Cafes & Guided Street Food Walks', 'vietnamguide-premium'), 'usd' => 210, 'vnd' => 5460000],
                        ['name' => __('Private Airport Transfers & Heritage Passes', 'vietnamguide-premium'), 'usd' => 70, 'vnd' => 1820000],
                    ],
                ],
            ],
        ],
    ];

    $cfg = $configs[$route];
    if ($customDays > 0) {
        $cfg['days'] = $customDays;
    }
    $initialMode = 'mode_a';
    if ($initialTier !== '') {
        if ($initialTier === ($cfg['modes']['mode_b']['key'] ?? '') || $initialTier === ($cfg['modes']['mode_b']['calc_tier'] ?? '') || $initialTier === 'mode_b') {
            $initialMode = 'mode_b';
        }
    }
    $activeModeData = $cfg['modes'][$initialMode];
    $initTotalUsd   = (int) ($activeModeData['total_usd'] ?? 0);
    $initTotalVnd   = (int) ($activeModeData['total_vnd'] ?? ($initTotalUsd * 26000));
    $initDailyUsd   = (int) round($initTotalUsd / max(1, (int) $cfg['days']));
    $initStayPct    = (int) round((($activeModeData['stay_usd'] ?? 0) / max(1, $initTotalUsd)) * 100);
    $initFoodPct    = (int) round((($activeModeData['food_usd'] ?? 0) / max(1, $initTotalUsd)) * 100);
    $initTransPct   = (int) round((($activeModeData['trans_usd'] ?? 0) / max(1, $initTotalUsd)) * 100);
    $initActPct     = max(0, 100 - $initStayPct - $initFoodPct - $initTransPct);
    ob_start();
    ?>
    <?php
    $rbConfig = wp_json_encode([
        'uid'         => $uid,
        'cfg'         => $cfg,
        'initialMode' => $initialMode,
        'route'       => $route,
        'costUrl'     => esc_url(home_url('/plan/vietnam-travel-cost/')),
    ], JSON_HEX_TAG | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    ?>
    <section class="vg-route-budget-widget" id="<?php echo esc_attr($uid); ?>" data-vg-rb-config="<?php echo esc_attr((string) $rbConfig); ?>" aria-label="<?php echo esc_attr($cfg['name']); ?>">
        <div class="vg-rb-header">
            <div class="vg-rb-title-wrap">
                <span class="vg-rb-badge"><?php echo esc_html($cfg['badge']); ?></span>
                <div class="vg-rb-title" role="heading" aria-level="3"><?php echo esc_html($cfg['name']); ?></div>
            </div>
            <div class="vg-rb-currency-toggle" role="group" aria-label="<?php echo esc_attr__('Currency Selection', 'vietnamguide-premium'); ?>">
                <button type="button" class="vg-rb-cur-btn is-active" data-cur="USD" aria-pressed="true">USD ($)</button>
                <button type="button" class="vg-rb-cur-btn" data-cur="VND" aria-pressed="false">VND (₫)</button>
                <button type="button" class="vg-rb-cur-btn" data-cur="EUR" aria-pressed="false">EUR (€)</button>
                <button type="button" class="vg-rb-cur-btn" data-cur="GBP" aria-pressed="false">GBP (£)</button>
                <button type="button" class="vg-rb-cur-btn" data-cur="AUD" aria-pressed="false">AUD (A$)</button>
            </div>
        </div>

        <div class="vg-rb-mode-toggle" role="group" aria-label="<?php echo esc_attr__('Route budget style', 'vietnamguide-premium'); ?>">
            <button type="button" class="vg-rb-mode-btn<?php echo $initialMode === 'mode_a' ? ' is-active' : ''; ?>" data-mode="mode_a" aria-pressed="<?php echo $initialMode === 'mode_a' ? 'true' : 'false'; ?>">
                <span class="vg-rb-mode-name"><?php echo esc_html($cfg['modes']['mode_a']['label']); ?></span>
                <span class="vg-rb-mode-tag"><?php echo esc_html($cfg['modes']['mode_a']['tag']); ?></span>
            </button>
            <button type="button" class="vg-rb-mode-btn<?php echo $initialMode === 'mode_b' ? ' is-active' : ''; ?>" data-mode="mode_b" aria-pressed="<?php echo $initialMode === 'mode_b' ? 'true' : 'false'; ?>">
                <span class="vg-rb-mode-name"><?php echo esc_html($cfg['modes']['mode_b']['label']); ?></span>
                <span class="vg-rb-mode-tag"><?php echo esc_html($cfg['modes']['mode_b']['tag']); ?></span>
            </button>
        </div>

        <div class="vg-rb-summary">
            <div class="vg-rb-total-card">
                <div class="vg-rb-total-top">
                    <span class="vg-rb-total-label"><?php esc_html_e('Estimated Total Land Cost', 'vietnamguide-premium'); ?></span>
                    <span class="vg-rb-daily-rate" id="<?php echo esc_attr($uid); ?>-daily-display">~$<?php echo esc_html(number_format_i18n($initDailyUsd)); ?> / day</span>
                </div>
                <div class="vg-rb-total-amount" id="<?php echo esc_attr($uid); ?>-total-display">$<?php echo esc_html(number_format_i18n($initTotalUsd)); ?></div>
                <div class="vg-rb-converted-amount" id="<?php echo esc_attr($uid); ?>-converted-display">≈ <?php echo esc_html(number_format_i18n($initTotalVnd)); ?> VND</div>
                <div class="vg-rb-scope-note"><?php printf(esc_html__('Complete on-the-ground estimate for %d days (excludes international return flights)', 'vietnamguide-premium'), (int) $cfg['days']); ?></div>
            </div>

            <div class="vg-rb-breakdown-card">
                <div class="vg-rb-bar-wrap">
                    <div class="vg-rb-bar-labels">
                        <span class="vg-bar-label-item"><span class="vg-bar-dot vg-dot-stay"></span> <?php esc_html_e('Stay', 'vietnamguide-premium'); ?></span>
                        <span class="vg-bar-label-item"><span class="vg-bar-dot vg-dot-food"></span> <?php esc_html_e('Food', 'vietnamguide-premium'); ?></span>
                        <span class="vg-bar-label-item"><span class="vg-bar-dot vg-dot-transit"></span> <?php esc_html_e('Transit', 'vietnamguide-premium'); ?></span>
                        <span class="vg-bar-label-item"><span class="vg-bar-dot vg-dot-tours"></span> <?php esc_html_e('Passes', 'vietnamguide-premium'); ?></span>
                    </div>
                    <div class="vg-rb-bar" role="img" aria-label="<?php echo esc_attr__('Route cost distribution', 'vietnamguide-premium'); ?>">
                        <div class="vg-bar-segment vg-seg-stay" id="<?php echo esc_attr($uid); ?>-bar-stay" style="width: <?php echo esc_attr((string) $initStayPct); ?>%;"></div>
                        <div class="vg-bar-segment vg-seg-food" id="<?php echo esc_attr($uid); ?>-bar-food" style="width: <?php echo esc_attr((string) $initFoodPct); ?>%;"></div>
                        <div class="vg-bar-segment vg-seg-transit" id="<?php echo esc_attr($uid); ?>-bar-transit" style="width: <?php echo esc_attr((string) $initTransPct); ?>%;"></div>
                        <div class="vg-bar-segment vg-seg-tours" id="<?php echo esc_attr($uid); ?>-bar-tours" style="width: <?php echo esc_attr((string) $initActPct); ?>%;"></div>
                    </div>
                </div>

                <ul class="vg-rb-items-list" id="<?php echo esc_attr($uid); ?>-items-list">
                    <?php foreach (($initMode['items'] ?? []) as $item) : ?>
                        <li class="vg-rb-item">
                            <span class="vg-rb-item-name"><?php echo esc_html((string) ($item['name'] ?? '')); ?></span>
                            <span class="vg-rb-item-amount">$<?php echo esc_html(number_format_i18n((int) round((float) ($item['usd'] ?? 0)))); ?></span>
                        </li>
                    <?php endforeach; ?>
                </ul>
            </div>
        </div>

        <div class="vg-rb-footer">
            <a href="<?php echo esc_url(home_url('/plan/vietnam-travel-cost/?route=' . $route)); ?>" class="vg-rb-btn-cta" id="<?php echo esc_attr($uid); ?>-cta-btn">
                <span><?php esc_html_e('Customize Pacing in Full Budget Calculator', 'vietnamguide-premium'); ?> &rarr;</span>
            </a>
            <a href="<?php echo esc_url($cfg['guide_url']); ?>" class="vg-rb-btn-guide">
                <span><?php esc_html_e('Read Full Route Budget Guide', 'vietnamguide-premium'); ?></span>
            </a>
        </div>

        <div id="<?php echo esc_attr($uid); ?>-aria-status" class="screen-reader-text" role="status" aria-live="polite" aria-atomic="true"></div>
    </section>

    <?php
    return (string) ob_get_clean();
}

/**
 * Shortcode handler for [vg_route_budget].
 *
 * @param array $atts Shortcode attributes.
 * @return string
 */
function vg_route_budget_shortcode(array $atts = []): string
{
    $parsed = shortcode_atts([
        'route' => 'ha-giang',
        'days'  => 0,
        'tier'  => 'midrange',
    ], $atts, 'vg_route_budget');

    if (function_exists('vg_enqueue_toolkit_style')) {
        vg_enqueue_toolkit_style('route-budget');
    }
    return vg_render_route_budget_widget($parsed);
}
add_shortcode('vg_route_budget', 'vg_route_budget_shortcode');

function vg_get_cost_calculator_slugs(): array
{
    return [
        'vietnam-travel-cost',
        'costs',
        'where-to-stay-in-vietnam-base-decisions',
        'money-cash-cards-atms',
        'atm-fees-and-limits-vietnam',
        'currency-exchange-vietnam',
        'using-credit-cards-in-vietnam',
        'how-much-cash-to-carry-in-vietnam',
        'bargaining-in-vietnam',
        'tipping-in-vietnam',
        'tipping-in-vietnam-etiquette',
        'vietnam-budget-travel-guide',
        'how-much-does-vietnam-cost',
        'vietnam-train-vs-flight',
        'ha-long-bay-cruise-questions-before-booking',
    ];
}

function vg_get_route_budget_preset_map(): array
{
    return [
        'ha-giang-loop-planning-guide'            => 'ha-giang',
        'ha-giang-easy-rider-vs-self-drive'       => 'ha-giang',
        'where-to-stay-in-ha-giang'               => 'ha-giang',
        'hanoi-to-ha-giang-transport'             => 'ha-giang',
        'ha-giang-to-dong-van-transport'          => 'ha-giang',
        'sapa-vs-ha-giang'                        => 'ha-giang',
        'northeast-vietnam-itinerary'             => 'ha-giang',
        'northwest-vietnam-itinerary'             => 'ha-giang',
        'da-nang-vs-hoi-an'                       => 'da-nang-hoi-an',
        'da-nang-travel-guide'                    => 'da-nang-hoi-an',
        'hoi-an-ancient-town-guide'               => 'da-nang-hoi-an',
        'where-to-stay-in-da-nang'                => 'da-nang-hoi-an',
        'where-to-stay-in-hoi-an'                 => 'da-nang-hoi-an',
        'best-things-to-do-in-da-nang'            => 'da-nang-hoi-an',
        'best-things-to-do-in-hoi-an'             => 'da-nang-hoi-an',
        'central-vietnam-itinerary'               => 'da-nang-hoi-an',
        'central-highlands-vietnam-itinerary'     => 'da-nang-hoi-an',
        'da-nang-to-hue-train-vs-car'             => 'da-nang-hoi-an',
        'ninh-binh-travel-guide'                  => 'hanoi-ninh-binh-halong',
        'ha-long-bay-travel-guide'                => 'hanoi-ninh-binh-halong',
        'ninh-binh-to-ha-long-bay-transfer'       => 'hanoi-ninh-binh-halong',
        'ha-long-to-ninh-binh-transport'          => 'hanoi-ninh-binh-halong',
        'ha-long-bay-day-trip-vs-overnight-cruise' => 'hanoi-ninh-binh-halong',
        'ha-long-bay-vs-lan-ha-bay'               => 'hanoi-ninh-binh-halong',
        'ninh-binh-day-trip-vs-overnight'         => 'hanoi-ninh-binh-halong',
        'where-to-stay-in-ninh-binh'              => 'hanoi-ninh-binh-halong',
        'where-to-stay-in-ha-long-bay'            => 'hanoi-ninh-binh-halong',
        'hanoi-in-2-days'                         => 'hanoi-ninh-binh-halong',
        '7-days-in-vietnam'                       => 'hanoi-ninh-binh-halong',
        '10-days-in-vietnam'                      => 'classic-10d',
        '14-days-in-vietnam'                      => 'classic-10d',
        '21-days-in-vietnam'                      => 'classic-10d',
        'ho-chi-minh-city-in-2-days'              => 'classic-10d',
        'southern-vietnam-itinerary'              => 'classic-10d',
        'vietnam-family-travel-guide'             => 'classic-10d',
    ];
}

/**
 * Injects the Cost Calculator component on /costs/vietnam-travel-cost/ and /costs/ hub pages.
 *
 * @param string $content Post content.
 * @return string
 */
function vg_inject_cost_calculator_on_page(string $content): string
{
    if (is_admin()) {
        return $content;
    }

    if (strpos($content, 'vg-guide-hero') !== false && strpos($content, 'vg-concierge-verdict') === false) {
        return $content;
    }

    global $post;
    $currentPost = $post instanceof WP_Post ? $post : get_post();
    $postSlug = $currentPost ? (string) $currentPost->post_name : '';
    $pageUri = $currentPost ? trim((string) get_page_uri($currentPost), '/') : '';

    $costSlugs = vg_get_cost_calculator_slugs();
    $routeBudgetPresetMap = vg_get_route_budget_preset_map();

    $isCostGuide = in_array($postSlug, $costSlugs, true)
        || in_array($pageUri, ['costs/vietnam-travel-cost', 'costs', 'plan/where-to-stay-in-vietnam-base-decisions', 'plan/money-cash-cards-atms', 'plan/tipping-in-vietnam'], true)
        || is_page('costs/vietnam-travel-cost')
        || is_page('vietnam-travel-cost')
        || is_page('costs')
        || (is_singular('page') && $postSlug === 'vietnam-travel-cost');

    $matchedRoutePreset = $routeBudgetPresetMap[$postSlug] ?? null;

    if (! $isCostGuide && $matchedRoutePreset === null) {
        return $content;
    }

    if (has_shortcode($content, 'vg_cost_calculator') || has_shortcode($content, 'vg_route_budget') || strpos($content, 'vg-cost-calculator') !== false || strpos($content, 'vg-route-budget-widget') !== false) {
        return $content;
    }

    static $injectedPosts = [];
    $postId = $currentPost ? $currentPost->ID : 0;
    if ($postId && isset($injectedPosts[$postId])) {
        return $content;
    }
    if ($postId) {
        $injectedPosts[$postId] = true;
    }

    if (! $isCostGuide && $matchedRoutePreset !== null && function_exists('vg_render_route_budget_widget')) {
        $routeWidgetHtml = vg_render_route_budget_widget(['route' => $matchedRoutePreset]);
        return $content . "\n\n" . $routeWidgetHtml;
    }

    $calculatorHtml = vg_render_cost_calculator_html();

    if (strpos($content, 'vg-guide-hero') !== false) {
        $verdictPos = strpos($content, 'vg-concierge-verdict');
        if ($verdictPos !== false) {
            $beforeVerdict = substr($content, 0, $verdictPos);
            $insertAt = strrpos($beforeVerdict, '<!-- wp:group');
            if ($insertAt === false) {
                $insertAt = strrpos($beforeVerdict, '<');
            }
            if ($insertAt !== false) {
                return substr($content, 0, $insertAt) . "\n\n" . $calculatorHtml . "\n\n" . substr($content, $insertAt);
            }
        }
    }

    return $calculatorHtml . "\n\n" . $content;
}
add_filter('the_content', 'vg_inject_cost_calculator_on_page', 20);
