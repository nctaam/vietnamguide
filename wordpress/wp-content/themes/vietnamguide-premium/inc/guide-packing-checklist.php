<?php
/**
 * VietnamGuide Interactive Route Packing & Preparation Checklist Component
 *
 * Provides an interactive, zero-dependency client-side packing checklist with
 * localStorage persistence, category filtering, and progress tracking.
 *
 * @package VietnamGuide
 * @since 1.0.0
 */

if (! defined('ABSPATH')) {
    exit;
}

/**
 * Returns the curated catalog of ground-verified packing items for Vietnam.
 *
 * @return array<int, array<string, mixed>>
 */
function vg_get_packing_checklist_catalog(): array
{
    return [
        // Category 1: Documents & Money
        [
            'id'       => 'doc-passport',
            'category' => 'documents',
            'category_label' => __('Documents & Money', 'vietnamguide-premium'),
            'item'     => __('Passport with at least 6 months validity', 'vietnamguide-premium'),
            'context'  => __('Vietnamese immigration strictly enforces 6 months remaining validity from your entry date plus at least 2 blank visa pages.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands', 'cities'],
        ],
        [
            'id'       => 'doc-evisa',
            'category' => 'documents',
            'category_label' => __('Documents & Money', 'vietnamguide-premium'),
            'item'     => __('Printed official Vietnam E-Visa approval letter', 'vietnamguide-premium'),
            'context'  => __('Print 2 physical A4 copies from evisa.gov.vn or thithucdientu.gov.vn ($25 single / $50 multiple-entry, 90 days across 83 gates under Resolutions 127/NQ-CP & 389/NQ-CP; 24 countries enjoy 45-day unilateral exemption under Resolutions 44/NQ-CP & 229/NQ-CP).', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands', 'cities'],
        ],
        [
            'id'       => 'doc-photos',
            'category' => 'documents',
            'category_label' => __('Documents & Money', 'vietnamguide-premium'),
            'item'     => __('Two passport-size photos (4x6 cm, white background)', 'vietnamguide-premium'),
            'context'  => __('Required for the $10 USD (~250,000–260,000 VND) Ha Giang border area permit, Cambodia river border crossings (Vinh Xuong / Chau Doc), and backup visa paperwork.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang'],
        ],
        [
            'id'       => 'doc-cash',
            'category' => 'documents',
            'category_label' => __('Documents & Money', 'vietnamguide-premium'),
            'item'     => __('Crisp, uncreased USD or EUR cash ($200 - $300)', 'vietnamguide-premium'),
            'context'  => __('Gold shops (Ha Trung Street in Hanoi, Ben Thanh in HCMC) and bank counters reject torn, stamped, or creased $100 bills.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands'],
        ],
        [
            'id'       => 'doc-cards',
            'category' => 'documents',
            'category_label' => __('Documents & Money', 'vietnamguide-premium'),
            'item'     => __('Two bank cards (Visa / Mastercard) with travel notice set', 'vietnamguide-premium'),
            'context'  => __('Use VPBank ATMs (0 VND local fee, up to 10M VND limit) or ACB as backup (note TPBank now levies ~3.3% / 50,000–55,000 VND on foreign cards) and link one card to the Grab and Xanh SM ride-hailing apps.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'cities'],
        ],
        [
            'id'       => 'doc-insurance',
            'category' => 'documents',
            'category_label' => __('Documents & Money', 'vietnamguide-premium'),
            'item'     => __('Travel medical insurance policy with emergency evacuation', 'vietnamguide-premium'),
            'context'  => __('Ensure coverage reaches at least $50,000 USD and includes medical evacuation to international hospitals (FV Hospital HCMC, Vinmec, or Franco-Vietnamese clinics).', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands'],
        ],

        // Category 2: Electronics & Navigation
        [
            'id'       => 'elec-phone',
            'category' => 'electronics',
            'category_label' => __('Electronics & Navigation', 'vietnamguide-premium'),
            'item'     => __('Unlocked smartphone supporting Vietnamese 4G/5G bands', 'vietnamguide-premium'),
            'context'  => __('Required for Viettel or Vinaphone eSIM/SIM activation; physical SIM registration at carrier stores requires scanning your original passport.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands', 'cities'],
        ],
        [
            'id'       => 'elec-adapter',
            'category' => 'electronics',
            'category_label' => __('Electronics & Navigation', 'vietnamguide-premium'),
            'item'     => __('Universal plug adapter (Type A, C, and G compatible)', 'vietnamguide-premium'),
            'context'  => __('Vietnam runs on 220V/50Hz; hybrid wall sockets accept Type A flat pins and Type C/F round Europlug pins, while UK Type G 3-pin plugs need an adapter.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'cities'],
        ],
        [
            'id'       => 'elec-powerbank',
            'category' => 'electronics',
            'category_label' => __('Electronics & Navigation', 'vietnamguide-premium'),
            'item'     => __('10,000 - 20,000 mAh power bank (carry-on compliant)', 'vietnamguide-premium'),
            'context'  => __('CAAV regulations allow lithium power banks up to 100Wh (~27,000mAh) strictly in cabin carry-on bags only—never in checked luggage.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands'],
        ],
        [
            'id'       => 'elec-offline-maps',
            'category' => 'electronics',
            'category_label' => __('Electronics & Navigation', 'vietnamguide-premium'),
            'item'     => __('Pre-downloaded offline maps (Google Maps / Maps.me)', 'vietnamguide-premium'),
            'context'  => __('Download northern highland regions before departure; cellular coverage drops in deep limestone valleys.', 'vietnamguide-premium'),
            'tags'     => ['all', 'hagiang', 'islands'],
        ],
        [
            'id'       => 'elec-drybag-phone',
            'category' => 'electronics',
            'category_label' => __('Electronics & Navigation', 'vietnamguide-premium'),
            'item'     => __('Waterproof phone pouch with neck lanyard', 'vietnamguide-premium'),
            'context'  => __('Essential for boat excursions in Ha Long Bay, Trang An sampan tours, and sudden monsoon showers.', 'vietnamguide-premium'),
            'tags'     => ['all', 'islands', 'cities'],
        ],

        // Category 3: Clothing & Modesty
        [
            'id'       => 'cloth-breathable',
            'category' => 'clothing',
            'category_label' => __('Clothing & Modesty', 'vietnamguide-premium'),
            'item'     => __('Lightweight, breathable linen or merino shirts', 'vietnamguide-premium'),
            'context'  => __('Synthetic fabrics trap heat in Vietnam\'s high humidity. Loose, breathable natural fibers dry faster.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'cities', 'islands'],
        ],
        [
            'id'       => 'cloth-temple',
            'category' => 'clothing',
            'category_label' => __('Clothing & Modesty', 'vietnamguide-premium'),
            'item'     => __('Temple modesty scarf or trousers covering knees and shoulders', 'vietnamguide-premium'),
            'context'  => __('Strictly enforced at Hanoi Temple of Literature (70,000 VND), Tran Quoc Pagoda (Chùa Trấn Quốc), Ho Chi Minh Mausoleum, and Hue Imperial Citadel (200,000 VND).', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'cities'],
        ],
        [
            'id'       => 'cloth-shoes',
            'category' => 'clothing',
            'category_label' => __('Clothing & Modesty', 'vietnamguide-premium'),
            'item'     => __('Slip-on walking shoes or supportive sandals', 'vietnamguide-premium'),
            'context'  => __('Visitors must remove footwear before stepping into Buddhist temples, traditional pagodas, and local homes.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'cities', 'islands'],
        ],
        [
            'id'       => 'cloth-rain',
            'category' => 'clothing',
            'category_label' => __('Clothing & Modesty', 'vietnamguide-premium'),
            'item'     => __('Packable lightweight rain jacket or poncho', 'vietnamguide-premium'),
            'context'  => __('Afternoon tropical convection showers can hit suddenly between May and October across northern and southern Vietnam, and from September to December across central Vietnam.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands'],
        ],
        [
            'id'       => 'cloth-sun',
            'category' => 'clothing',
            'category_label' => __('Clothing & Modesty', 'vietnamguide-premium'),
            'item'     => __('Polarized sunglasses and wide-brim sun protection hat', 'vietnamguide-premium'),
            'context'  => __('High UV index across Da Nang, Phu Quoc, and Con Dao demands reliable daytime eye and skin shade.', 'vietnamguide-premium'),
            'tags'     => ['all', 'islands', 'cities'],
        ],

        // Category 4: Health & Medical Kit
        [
            'id'       => 'med-repellent',
            'category' => 'medical',
            'category_label' => __('Health & Medical Kit', 'vietnamguide-premium'),
            'item'     => __('DEET 15% - 30% insect and mosquito repellent', 'vietnamguide-premium'),
            'context'  => __('Dengue fever is present in tropical urban and rural pockets. Apply especially at dawn and dusk.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands'],
        ],
        [
            'id'       => 'med-hydration',
            'category' => 'medical',
            'category_label' => __('Health & Medical Kit', 'vietnamguide-premium'),
            'item'     => __('Oral rehydration electrolyte powder packets', 'vietnamguide-premium'),
            'context'  => __('Rapid sweating in tropical heat causes salt depletion and fatigue. Add one packet to bottled water daily.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'hagiang', 'islands'],
        ],
        [
            'id'       => 'med-digestive',
            'category' => 'medical',
            'category_label' => __('Health & Medical Kit', 'vietnamguide-premium'),
            'item'     => __('Digestive medication (Loperamide and charcoal tablets)', 'vietnamguide-premium'),
            'context'  => __('Helps manage brief digestive adjustments to regional street food spices and herb varieties.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'cities'],
        ],
        [
            'id'       => 'med-sunscreen',
            'category' => 'medical',
            'category_label' => __('Health & Medical Kit', 'vietnamguide-premium'),
            'item'     => __('Broad-spectrum water-resistant sunscreen (SPF 50+)', 'vietnamguide-premium'),
            'context'  => __('Imported sunscreen is heavily marked up at beach resort convenience stores in Phu Quoc and Da Nang.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time', 'islands'],
        ],
        [
            'id'       => 'med-prescriptions',
            'category' => 'medical',
            'category_label' => __('Health & Medical Kit', 'vietnamguide-premium'),
            'item'     => __('Prescription medications in original labeled pharmacy boxes', 'vietnamguide-premium'),
            'context'  => __('Keep in carry-on baggage with a printed copy of your doctor prescription for international customs.', 'vietnamguide-premium'),
            'tags'     => ['all', 'first-time'],
        ],

        // Category 5: Mountain & Easy Rider Adventure
        [
            'id'       => 'adv-idp',
            'category' => 'adventure',
            'category_label' => __('Mountain & Easy Rider Gear', 'vietnamguide-premium'),
            'item'     => __('1968 Vienna Convention International Driving Permit (IDP)', 'vietnamguide-premium'),
            'context'  => __('Vietnam recognizes only the 1968 convention with motorcycle class. 1949 permits are invalid in police checkpoints.', 'vietnamguide-premium'),
            'tags'     => ['hagiang'],
        ],
        [
            'id'       => 'adv-helmet',
            'category' => 'adventure',
            'category_label' => __('Mountain & Easy Rider Gear', 'vietnamguide-premium'),
            'item'     => __('Certified 3/4 or full-face helmet with clean visor', 'vietnamguide-premium'),
            'context'  => __('Avoid decorative half-caps sold at street stalls. Reliable tour operators provide DOT-certified protection.', 'vietnamguide-premium'),
            'tags'     => ['hagiang'],
        ],
        [
            'id'       => 'adv-drybag',
            'category' => 'adventure',
            'category_label' => __('Mountain & Easy Rider Gear', 'vietnamguide-premium'),
            'item'     => __('Heavy-duty 20L - 30L waterproof dry bag with bungee straps', 'vietnamguide-premium'),
            'context'  => __('Protects clothing and electronics from road dust and mountain rainfall strapped to motorbike rear racks.', 'vietnamguide-premium'),
            'tags'     => ['hagiang', 'islands'],
        ],
    ];
}

/**
 * Renders the interactive packing checklist HTML widget.
 *
 * @param array<string, mixed> $attributes Shortcode attributes.
 * @return string HTML output.
 */
function vg_render_packing_checklist($attributes = []): string
{
    $atts = shortcode_atts([
        'category' => 'all',
    ], is_array($attributes) ? $attributes : [], 'vg_packing_checklist');

    $catalog = vg_get_packing_checklist_catalog();
    $totalCount = count($catalog);

    $categories = [
        'all'        => __('All Essentials', 'vietnamguide-premium'),
        'documents'  => __('Documents & Money', 'vietnamguide-premium'),
        'electronics'=> __('Electronics', 'vietnamguide-premium'),
        'clothing'   => __('Clothing & Modesty', 'vietnamguide-premium'),
        'medical'    => __('Health & Medical', 'vietnamguide-premium'),
        'adventure'  => __('Motorbike & Mountains', 'vietnamguide-premium'),
    ];

    $defaultCategory = sanitize_key((string) $atts['category']);
    if (! isset($categories[$defaultCategory])) {
        $defaultCategory = 'all';
    }

    ob_start();
    ?>
    <section class="vg-checklist-widget" id="vg-packing-checklist" data-vg-checklist data-default-category="<?php echo esc_attr($defaultCategory); ?>" data-vg-qr-title="<?php echo esc_attr__('Vietnam Route Packing Checklist', 'vietnamguide-premium'); ?>" aria-label="<?php esc_attr_e('Interactive Vietnam Travel Packing Checklist', 'vietnamguide-premium'); ?>">
        <div class="vg-checklist-header">
            <div class="vg-checklist-title-row">
                <span class="vg-checklist-badge"><?php esc_html_e('Planning Toolkit', 'vietnamguide-premium'); ?></span>
                <div class="vg-checklist-title" role="heading" aria-level="2">
                    <span class="vg-checklist-icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3.5 8.5 6.5 11.5 12.5 4.5"></polyline></svg></span>
                    <?php esc_html_e('Vietnam Travel Packing & Preparation Checklist', 'vietnamguide-premium'); ?>
                </div>
            </div>
            <p class="vg-checklist-subhead">
                <?php esc_html_e('Check off items as you pack. Your progress is saved automatically in your browser so you can return anytime during your trip preparation.', 'vietnamguide-premium'); ?>
            </p>

            <div class="vg-checklist-progress-bar-wrap">
                <div class="vg-checklist-progress-bar" data-vg-checklist-bar role="progressbar" aria-label="<?php esc_attr_e('Packing checklist completion progress', 'vietnamguide-premium'); ?>" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" style="width: 0%;"></div>
            </div>
            <div class="vg-checklist-status-row">
                <span class="vg-checklist-counter" data-vg-checklist-counter>
                    <?php printf(esc_html__('0 of %d items packed (0%%)', 'vietnamguide-premium'), $totalCount); ?>
                </span>
                <div class="vg-checklist-actions">
                    <button type="button" class="vg-checklist-btn-text" id="vg-checklist-reset" data-vg-checklist-reset aria-label="<?php esc_attr_e('Reset all packed checkboxes', 'vietnamguide-premium'); ?>">
                        <?php esc_html_e('Reset Checklist', 'vietnamguide-premium'); ?>
                    </button>
                    <button type="button" class="vg-checklist-btn-print" data-vg-print aria-label="<?php esc_attr_e('Print this packing checklist', 'vietnamguide-premium'); ?>">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg> <?php esc_html_e('Print Checklist', 'vietnamguide-premium'); ?>
                    </button>
                </div>
            </div>
            <div class="vg-checklist-live-announcer" id="vg-cl-aria-status" role="status" aria-live="polite" aria-atomic="true">
                <?php esc_html_e('Packing checklist loaded with 24 items.', 'vietnamguide-premium'); ?>
            </div>
        </div>

        <noscript>
            <div class="vg-checklist-noscript">
                <p class="vg-checklist-noscript__title">
                    <?php esc_html_e('2026 Vietnam Travel Essentials Checklist (No-JavaScript Reference):', 'vietnamguide-premium'); ?>
                </p>
                <p class="vg-checklist-noscript__desc">
                    <?php esc_html_e('For full interactive progress saving, enable JavaScript. Key gear priorities across Vietnam:', 'vietnamguide-premium'); ?>
                </p>
                <ul class="vg-checklist-noscript__list">
                    <li><strong><?php esc_html_e('Documents:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('Valid passport (6+ months), printed physical E-Visa copies, uncreased USD/EUR notes, travel medical insurance.', 'vietnamguide-premium'); ?></li>
                    <li><strong><?php esc_html_e('Electronics:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('Unlocked phone for eSIM/SIM, universal power adapter, 10,000+ mAh power bank, pre-downloaded offline maps.', 'vietnamguide-premium'); ?></li>
                    <li><strong><?php esc_html_e('Clothing & Modesty:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('Linen/breathable fabrics, temple shoulder/knee cover, slip-on footwear, packable monsoon rain layer.', 'vietnamguide-premium'); ?></li>
                    <li><strong><?php esc_html_e('Health & Medical:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('DEET mosquito repellent (dengue defense), oral hydration salts, digestive medication, SPF 50+ sunscreen.', 'vietnamguide-premium'); ?></li>
                    <li><strong><?php esc_html_e('Motorbike & Mountain:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('1968 Vienna Convention IDP, certified 3/4 helmet, 20L-30L waterproof dry bag for rear rack luggage.', 'vietnamguide-premium'); ?></li>
                </ul>
            </div>
        </noscript>

        <div class="vg-checklist-filters" role="tablist" aria-label="<?php esc_attr_e('Filter checklist items', 'vietnamguide-premium'); ?>">
            <?php foreach ($categories as $catKey => $catLabel) : ?>
                <button
                    type="button"
                    role="tab"
                    class="vg-checklist-tab vg-checklist-filter-btn<?php echo $catKey === $defaultCategory ? ' is-active' : ''; ?>"
                    data-vg-checklist-filter="<?php echo esc_attr($catKey); ?>"
                    aria-selected="<?php echo $catKey === $defaultCategory ? 'true' : 'false'; ?>"
                    aria-controls="vg-checklist-items-panel"
                >
                    <?php echo esc_html($catLabel); ?>
                </button>
            <?php endforeach; ?>
        </div>

        <ul class="vg-checklist-items" id="vg-checklist-items-panel" role="tabpanel" data-vg-checklist-items>
            <?php foreach ($catalog as $item) : ?>
                <li
                    class="vg-checklist-item"
                    data-vg-checklist-id="<?php echo esc_attr($item['id']); ?>"
                    data-vg-checklist-cat="<?php echo esc_attr($item['category']); ?>"
                >
                    <label class="vg-checklist-label" for="vg-item-<?php echo esc_attr($item['id']); ?>">
                        <input
                            type="checkbox"
                            id="vg-item-<?php echo esc_attr($item['id']); ?>"
                            class="vg-checklist-checkbox"
                            data-vg-checklist-box="<?php echo esc_attr($item['id']); ?>"
                        >
                        <span class="vg-checklist-box-custom" aria-hidden="true"></span>
                        <div class="vg-checklist-text-col">
                            <span class="vg-checklist-name"><?php echo esc_html(rtrim($item['item'], '.')) . '.'; ?></span>
                            <span class="vg-checklist-context"><?php echo esc_html($item['context']); ?></span>
                        </div>
                    </label>
                </li>
            <?php endforeach; ?>
        </ul>

        <!-- Viral Social & Deep-Link Sharing Bar -->
        <div class="vg-tool-share-bar">
            <span class="vg-share-label"><?php esc_html_e('Share Checklist:', 'vietnamguide-premium'); ?></span>
            <button type="button" class="vg-btn-share" id="vg-checklist-share-link">
                <span><?php esc_html_e('Copy Checklist Link', 'vietnamguide-premium'); ?></span>
            </button>
            <a href="#" class="vg-btn-share vg-btn-share--wa" id="vg-checklist-share-wa" target="_blank" rel="noopener noreferrer">
                <span>WhatsApp</span>
            </a>
            <a href="#" class="vg-btn-share vg-btn-share--tg" id="vg-checklist-share-tg" target="_blank" rel="noopener noreferrer">
                <span>Telegram</span>
            </a>
            <button type="button" class="vg-btn-share vg-btn-share--qr" id="vg-checklist-share-qr" aria-label="<?php esc_attr_e('Show QR code for mobile', 'vietnamguide-premium'); ?>">
                <span><?php esc_html_e('QR to Phone', 'vietnamguide-premium'); ?></span>
            </button>
        </div>

        <details class="vg-checklist-field-specs vg-ref-ledger" id="vg-checklist-field-specs">
            <summary class="vg-checklist-specs-summary vg-ref-summary">
                <span><?php esc_html_e('2025–2026 Vietnam Electrical Grid (220V/50Hz), Aviation Battery & Pharmacy Reference', 'vietnamguide-premium'); ?></span>
                <span class="vg-checklist-specs-badge"><?php esc_html_e('Verified Technical Specs', 'vietnamguide-premium'); ?></span>
            </summary>
            <div class="vg-checklist-specs-table-wrap vg-ref-body vg-ref-table-wrap">
                <table class="vg-checklist-specs-table vg-ref-table">
                    <caption><?php esc_html_e('Verified electrical socket standards, CAAV cabin battery limits, drone customs rules, and emergency pharmacy contacts in Vietnam', 'vietnamguide-premium'); ?></caption>
                    <thead>
                        <tr>
                            <th scope="col"><?php esc_html_e('Category', 'vietnamguide-premium'); ?></th>
                            <th scope="col"><?php esc_html_e('Standard / Regulation', 'vietnamguide-premium'); ?></th>
                            <th scope="col"><?php esc_html_e('Field Specification & Actionable Rule', 'vietnamguide-premium'); ?></th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <th scope="row"><?php esc_html_e('Electrical Grid & Outlets', 'vietnamguide-premium'); ?></th>
                            <td>220V / 50Hz (Type A, C &amp; F)</td>
                            <td><?php esc_html_e('Hybrid wall sockets accept 2 flat pins (Type A) and 2 round Europlug pins (Type C/F). UK/Singapore 3-pin Type G and Australian Type I plugs require an adapter; check for 100V–240V on hair straighteners.', 'vietnamguide-premium'); ?></td>
                        </tr>
                        <tr>
                            <th scope="row"><?php esc_html_e('Cabin Power Banks (CAAV)', 'vietnamguide-premium'); ?></th>
                            <td>&le; 100Wh (~27,000mAh at 3.7V)</td>
                            <td><?php esc_html_e('Strictly carry-on cabin baggage only (zero power banks permitted in checked hold bags on Vietnam Airlines, Vietjet Air, and all domestic carriers). Capacity markings in Wh or mAh must be legible.', 'vietnamguide-premium'); ?></td>
                        </tr>
                        <tr>
                            <th scope="row"><?php esc_html_e('Drones / UAV Customs', 'vietnamguide-premium'); ?></th>
                            <td><?php esc_html_e('Decree 288/2025/ND-CP (replacing Circular 35/2017/TT-BQP)', 'vietnamguide-premium'); ?></td>
                            <td><?php esc_html_e('Mandatory registration applies to all civilian UAVs (including sub-250g models) under Decree 288/2025/ND-CP; recreational sub-250g flights outside restricted zones are permit-exempt, while heavier or restricted-zone flights require a prior Ministry of National Defence license submitted 7–14 working days ahead. Unlicensed drones are routinely held at Da Nang (DAD) and Phu Quoc (PQC) customs X-ray.', 'vietnamguide-premium'); ?></td>
                        </tr>
                        <tr>
                            <th scope="row"><?php esc_html_e('Pharmacies & Emergency', 'vietnamguide-premium'); ?></th>
                            <td>FPT Long Châu / Pharmacity / 113–115</td>
                            <td><?php esc_html_e('Regulated chains stock Oresol packets (3,000 VND), Loperamide, Paracetamol, and 15%–30% DEET spray over the counter. National Emergency Numbers: 113 (Police), 114 (Fire), 115 (Ambulance).', 'vietnamguide-premium'); ?></td>
                        </tr>
                        <tr>
                            <th scope="row"><?php esc_html_e('SIM & eSIM Registration', 'vietnamguide-premium'); ?></th>
                            <td><?php esc_html_e('Decree 49/2017 &amp; 163/2024', 'vietnamguide-premium'); ?></td>
                            <td><?php esc_html_e('Active subscriber registration under Decree 163/2024/ND-CP requires Viettel, Vinaphone, and Mobifone stores to scan your original physical passport plus a live portrait photo. Street-side Viettel tourist data plans start at 60,000–200,000 VND.', 'vietnamguide-premium'); ?></td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </details>

        <div class="vg-checklist-synergy-wrap vg-tool-synergy-bar">
            <div class="vg-checklist-synergy-title">
                <?php esc_html_e('Related Vietnam Planning Guides:', 'vietnamguide-premium'); ?>
            </div>
            <div class="vg-checklist-synergy-links">
                <a href="<?php echo esc_url(home_url('/plan/vietnam-evisa/')); ?>" class="vg-checklist-synergy-card vg-synergy-bridge">
                    <span class="vg-checklist-synergy-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg></span>
                    <div>
                        <strong><?php esc_html_e('Visa Exemption & E-Visa Checker', 'vietnamguide-premium'); ?></strong>
                        <p><?php esc_html_e('45-day exemption rules (24 countries), 83 port entry gates, and official $25/$50 90-day E-Visa guidelines.', 'vietnamguide-premium'); ?></p>
                    </div>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-travel-cost/')); ?>" class="vg-checklist-synergy-card vg-synergy-bridge">
                    <span class="vg-checklist-synergy-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="11" x2="10" y2="11"/><line x1="14" y1="11" x2="16" y2="11"/><line x1="8" y1="16" x2="10" y2="16"/><line x1="14" y1="16" x2="16" y2="16"/></svg></span>
                    <div>
                        <strong><?php esc_html_e('Vietnam Travel Cost Calculator', 'vietnamguide-premium'); ?></strong>
                        <p><?php esc_html_e('Calculate realistic cash, boutique stays, and daily budgets in 5 currencies.', 'vietnamguide-premium'); ?></p>
                    </div>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/best-time-to-visit-vietnam/')); ?>" class="vg-checklist-synergy-card vg-synergy-bridge">
                    <span class="vg-checklist-synergy-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/></svg></span>
                    <div>
                        <strong><?php esc_html_e('Regional Season & Weather Matrix', 'vietnamguide-premium'); ?></strong>
                        <p><?php esc_html_e('12-month regional climate patterns and rainfall data across North, Central, and South.', 'vietnamguide-premium'); ?></p>
                    </div>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-airport-arrival-checklist/')); ?>" class="vg-checklist-synergy-card vg-synergy-bridge">
                    <span class="vg-checklist-synergy-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg></span>
                    <div>
                        <strong><?php esc_html_e('Airport Transit & Arrival Guide', 'vietnamguide-premium'); ?></strong>
                        <p><?php esc_html_e('Grab pick-up zones, metered taxi fares, and arrival procedures across 9 gateway airports (HAN, SGN, DAD, CXR, PQC, HUI, DLI, VDH, HPH).', 'vietnamguide-premium'); ?></p>
                    </div>
                </a>
                <a href="<?php echo esc_url(home_url('/itineraries/')); ?>" class="vg-checklist-synergy-card vg-synergy-bridge" data-flagship="<?php echo esc_url(home_url('/itineraries/10-days-in-vietnam/')); ?>">
                    <span class="vg-checklist-synergy-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg></span>
                    <div>
                        <strong><?php esc_html_e('Interactive Itinerary Finder', 'vietnamguide-premium'); ?></strong>
                        <p><?php esc_html_e('Compare 7, 10, 14, and 21-day itineraries or review the signature 10-day classic route.', 'vietnamguide-premium'); ?></p>
                    </div>
                </a>
            </div>
        </div>

    </section>
    <?php
    return (string) ob_get_clean();
}

function vg_get_packing_checklist_slugs(): array
{
    return [
        'vietnam-first-trip-planning-checklist',
        'vietnam-airport-arrival-checklist',
        'what-to-pack-for-vietnam-region-season',
        'what-to-pack-vietnam',
        'safety-scams-vietnam',
        'scams-safety-vietnam',
        'health-travel-insurance-vietnam',
        'vaccines-water-food-safety-vietnam',
        'tap-water-in-vietnam',
        'vietnam-food-safety-street-food-etiquette',
        'vietnam-plug-adapter-electricity-guide',
        'solo-female-travel-in-vietnam',
        'vietnam-with-kids',
        'vietnam-family-travel-guide',
        'accessible-travel-vietnam',
        'sim-esim-vietnam',
        'vietnam-sim-card-airport-vs-city',
        'ha-giang-safety-guide',
        'vietnam-motorbike-license-laws',
        'vietnam-scooter-rental-checklist',
        'sapa-trekking-guided-vs-self-guided',
        'sapa-trekking-routes-guide',
        'pu-luong-trekking-routes-guide',
        'phong-nha-cave-treks',
    ];
}

add_shortcode('vg_packing_checklist', static function ($attributes = []): string {
    if (function_exists('vg_enqueue_toolkit_style')) {
        vg_enqueue_toolkit_style('packing-checklist');
    }
    return vg_render_packing_checklist($attributes);
});

/**
 * Injects the Packing Checklist component onto relevant planning checklist pages.
 *
 * @param string $content Post content.
 * @return string
 */
function vg_inject_packing_checklist_on_page(string $content): string
{
    if (is_admin()) {
        return $content;
    }

    if (strpos($content, 'vg-guide-hero') !== false) {
        return $content;
    }

    static $injected = [];
    $postId = get_the_ID();
    if ($postId && isset($injected[$postId])) {
        return $content;
    }

    $currentSlug = (string) get_post_field('post_name');
    $packingSlugs = vg_get_packing_checklist_slugs();

    $isTarget = in_array($currentSlug, $packingSlugs, true)
        || is_page('vietnam-first-trip-planning-checklist')
        || (is_singular('page') && get_post_field('post_name') === 'vietnam-first-trip-planning-checklist')
        || is_page('vietnam-airport-arrival-checklist')
        || (is_singular('page') && get_post_field('post_name') === 'vietnam-airport-arrival-checklist');

    if (! $isTarget) {
        return $content;
    }

    if (has_shortcode($content, 'vg_packing_checklist') || strpos($content, 'vg-checklist-widget') !== false) {
        return $content;
    }

    if ($postId) {
        $injected[$postId] = true;
    }

    $widgetHtml = vg_render_packing_checklist();
    $heroClose = '<!-- /wp:group -->';
    $pos = strpos($content, $heroClose);

    if ($pos !== false) {
        $insertAt = $pos + strlen($heroClose);
        return substr($content, 0, $insertAt) . PHP_EOL . PHP_EOL . $widgetHtml . PHP_EOL . PHP_EOL . substr($content, $insertAt);
    }

    return $widgetHtml . PHP_EOL . PHP_EOL . $content;
}
add_filter('the_content', 'vg_inject_packing_checklist_on_page', 25);

