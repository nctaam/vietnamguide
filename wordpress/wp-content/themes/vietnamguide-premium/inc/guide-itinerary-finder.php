<?php
/**
 * VietnamGuide Interactive Itinerary Finder Component
 *
 * Provides an interactive, zero-dependency client-side filterable route catalog
 * for travelers choosing Vietnam itineraries by duration, travel style, and gateway.
 *
 * @package VietnamGuide
 * @since 1.0.0
 */

if (! defined('ABSPATH')) {
    exit;
}

/**
 * Returns the curated catalog of Vietnam itineraries.
 *
 * @return array<int, array<string, mixed>>
 */
function vg_get_itinerary_finder_catalog(): array
{
    return [
        [
            'id'              => 'classic-10d',
            'title'           => '10-Day Classic Vietnam',
            'duration_label'  => '10 Days',
            'duration_bucket' => '10d',
            'style_labels'    => ['Classic', 'First-Time'],
            'style_values'    => ['classic', 'food'],
            'gateway_label'   => 'Hanoi or HCMC',
            'gateway_value'   => 'both',
            'route_summary'   => 'Hanoi &rarr; Ha Long Bay &rarr; Hoi An &rarr; Ho Chi Minh City',
            'description'     => 'The classic 3-region route connecting Hanoi and Ha Long Bay (2.5h via CT04 expressway), Hoi An Old Town, and Ho Chi Minh City via two 80-minute domestic flights (HAN–DAD and DAD–SGN).',
            'highlights'      => [
                'Overnight 2D1N karst cruise on Ha Long or Lan Ha Bay ($135–$185 USD)',
                'Walking tour and 48-hour custom tailoring in Hoi An Ancient Town (120,000 VND heritage ticket)',
                'District 1 historic landmarks, Metro Line 1, and Ben Tre Mekong canals from Ho Chi Minh City',
            ],
            'url'             => '/itineraries/10-days-in-vietnam/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-nov',
            'cta_label'       => 'View 10-Day Itinerary',
        ],
        [
            'id'              => 'slow-14d',
            'title'           => '14-Day Slow & Balanced Route',
            'duration_label'  => '14 Days',
            'duration_bucket' => '14d',
            'style_labels'    => ['Slow Travel', 'Culture'],
            'style_values'    => ['slow', 'culture', 'food'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Ninh Binh &rarr; Ha Long &rarr; Hue &rarr; Hoi An &rarr; HCMC',
            'description'     => 'Designed for travelers who prioritize cultural depth over rushed transits. Adds Ninh Binh karst river valleys (2h from Hanoi), direct 3.5h transfers to Ha Long Bay, and the scenic HĐ1/HĐ2 Hai Van Pass train between Hue and Da Nang.',
            'highlights'      => [
                '2.5-hour sampan paddle through limestone caves in Trang An (300,000 VND) or Tam Coc (250,000 VND standard / 350,000 VND with electric buggy)',
                'Hue Imperial Citadel and Royal Tombs (420,000 VND 3-site combo pass)',
                'Cycling through Tra Que vegetable village and Hoi An paddies to An Bang Beach (4.5 km)',
            ],
            'url'             => '/itineraries/14-days-in-vietnam/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-feb',
            'cta_label'       => 'View 14-Day Itinerary',
        ],
        [
            'id'              => 'highlights-7d',
            'title'           => '7-Day Northern Highlights',
            'duration_label'  => '7 Days',
            'duration_bucket' => '7d',
            'style_labels'    => ['Highlights', 'Classic'],
            'style_values'    => ['classic'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Ninh Binh &rarr; Ha Long Bay &rarr; Hanoi',
            'description'     => 'A compact, zero-domestic-flight Northern Triangle circuit linking Hanoi (Noi Bai Express Bus 86, 45,000 VND), Ninh Binh (95 km south), and Ha Long / Lan Ha Bay via 2-to-3.5-hour expressway limousine hops.',
            'highlights'      => [
                'Old Quarter 36 Guilds street food walk and Temple of Literature (70,000 VND) in Hanoi',
                '486-step Hang Mua viewpoint (150,000 VND) and Trang An cave sampan (300,000 VND) in Ninh Binh',
                'Sunrise kayaking and cave excursions across Ha Long or Lan Ha Bay',
            ],
            'url'             => '/itineraries/7-days-in-vietnam/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-oct',
            'cta_label'       => 'View 7-Day Itinerary',
        ],
        [
            'id'              => 'grand-21d',
            'title'           => '21-Day Grand Vietnam Journey',
            'duration_label'  => '21 Days',
            'duration_bucket' => '21d',
            'style_labels'    => ['Grand Explorer', 'In-Depth'],
            'style_values'    => ['slow'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Sa Pa &rarr; Ha Long &rarr; Central Coast &rarr; Highlands &rarr; Mekong',
            'description'     => 'A full 3-week route spanning 1,726 km from northern mountain terraces (Sapa SP3/SP4 sleeper or Ha Giang Loop) and Phong Nha caves down to Central Heritage cities and Mekong Delta waterways.',
            'highlights'      => [
                'Trekking 12–15 km through Muong Hoa Valley and ethnic homestays in Sapa',
                'Hai Van Pass coastal railway (HĐ1/HĐ2, 207,000–234,000 VND) between Hue and Da Nang',
                '5:30 AM Cai Rang Floating Market sampan (350,000–500,000 VND) in Can Tho, Mekong Delta',
            ],
            'url'             => '/itineraries/21-days-in-vietnam/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-mar',
            'cta_label'       => 'View 21-Day Itinerary',
        ],
        [
            'id'              => 'city-break-2d',
            'title'           => '2-3 Days Hanoi City Break',
            'duration_label'  => '2-3 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['City Break', 'Culture'],
            'style_values'    => ['classic', 'culture', 'food'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi Old Quarter &rarr; French Quarter &rarr; West Lake &rarr; Street Food',
            'description'     => 'A focused 48-to-72-hour urban route covering Hoan Kiem Lake, Ba Dinh imperial landmarks, French Quarter tree-lined boulevards, and Old Quarter culinary alleys (30 km from HAN via Bus 86).',
            'highlights'      => [
                'Traditional egg coffee (ca phe trung, 35,000–45,000 VND) overlooking Hoan Kiem Lake',
                'Morning walk through the Temple of Literature (70,000 VND), Hoa Lo Prison (50,000 VND), and Opera House',
                'Evening pho bo and charcoal bun cha trail (50,000–70,000 VND) in Hoan Kiem District',
            ],
            'url'             => '/itineraries/hanoi-in-2-days/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-oct',
            'cta_label'       => 'View Hanoi 2-Day Guide',
        ],
        [
            'id'              => 'ha-giang-loop',
            'title'           => '3-5 Days Ha Giang Loop Adventure',
            'duration_label'  => '3-5 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Adventure', 'Motorbike'],
            'style_values'    => ['adventure'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Ha Giang &rarr; Dong Van &rarr; Ma Pi Leng Pass &rarr; Du Gia',
            'description'     => "Vietnam's 350 km northernmost karst circuit across Quan Ba, Yen Minh, Dong Van, and Meo Vac (reached by 6-hour VIP cabin bus from Hanoi; requires the \$10 USD / ~250,000–260,000 VND border permit and 1968 IDP or local Easy Rider).",
            'highlights'      => [
                'Riding Ma Pi Leng Pass (1,500m) and boating Tu San Canyon on the Nho Que River (150,000 VND incl. shuttle)',
                'Exploring Dong Van UNESCO Global Karst Plateau Geopark and Hmong King Palace (30,000 VND)',
                'Overnight Tay and Dao stilt-house homestays and Du Gia mountain waterfall swim',
            ],
            'url'             => '/destinations/ha-giang-loop-planning-guide/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-oct',
            'cta_label'       => 'View Ha Giang Loop Guide',
        ],
        [
            'id'              => 'sapa-trekking',
            'title'           => '3-4 Days Sa Pa Mountain & Terraces',
            'duration_label'  => '3-4 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Trekking', 'Nature'],
            'style_values'    => ['adventure', 'nature'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Sa Pa Town &rarr; Muong Hoa Valley &rarr; Ta Van Village',
            'description'     => "Tiered rice terraces carved into Mount Fansipan's foothills at 1,500m–3,143m elevation, reached in 5.5 hours by CT05 Noi Bai – Lao Cai expressway cabin bus or overnight sleeper train SP3/SP4.",
            'highlights'      => [
                'Guided 12–15 km valley trek through Y Linh Ho, Lao Chai, and Ta Van villages',
                'Red Dao herbal bath and Black Hmong / Giay homestays overlooking Muong Hoa stream',
                'Ascending Mount Fansipan (3,143m) via the 3-wire cable car (850,000 VND round-trip)',
            ],
            'url'             => '/itineraries/sapa-3-day-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-sep',
            'cta_label'       => 'View Sa Pa 3-Day Itinerary',
        ],
        [
            'id'              => 'coastal-island',
            'title'           => '4-7 Days Con Dao Coastal & Island Finish',
            'duration_label'  => '4-7 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Beach', 'Island Finish'],
            'style_values'    => ['beach'],
            'gateway_label'   => 'Ho Chi Minh City',
            'gateway_value'   => 'hcmc',
            'route_summary'   => 'Ho Chi Minh City &rarr; Con Dao Island (or Phu Quoc)',
            'description'     => 'An unhurried southern island extension reached via a 45-minute flight from Ho Chi Minh City (SGN to VCS/PQC) or 2.5-hour high-speed catamaran (360,000–450,000 VND from Tran De to Con Dao, or 315,000–340,000 VND Rach Gia to Phu Quoc), featuring marine national parks and quiet bays.',
            'highlights'      => [
                'Secluded golden-sand coves at Dam Trau Beach and sunset views along Bai Nhat',
                'Con Dao National Park coral reef snorkeling and Bay Canh sea turtle nesting (May–Oct)',
                'Historic Con Son heritage sites and Tiger Cages (60,000 VND combined museum & prison ticket, effective Oct 1, 2026)',
            ],
            'url'             => '/destinations/con-dao-travel-guide/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-dec',
            'cta_label'       => 'View Con Dao Island Guide',
        ],
        [
            'id'              => 'central-vietnam-7d',
            'title'           => '7-Day Central Vietnam Coast & Heritage',
            'duration_label'  => '7 Days',
            'duration_bucket' => '7d',
            'style_labels'    => ['Heritage', 'Beach'],
            'style_values'    => ['classic', 'slow', 'beach', 'food'],
            'gateway_label'   => 'Hanoi or HCMC',
            'gateway_value'   => 'both',
            'route_summary'   => 'Hue &rarr; Hai Van Pass &rarr; Da Nang &rarr; Hoi An',
            'description'     => 'A focused 1-week central route connecting Hue Imperial City, the 3-hour HĐ1/HĐ2 coastal heritage train over Hai Van Pass (207,000–234,000 VND), Da Nang beaches, and Hoi An Ancient Town.',
            'highlights'      => [
                'Hue Imperial Citadel and Royal Tombs combo ticket (420,000 VND for 3 sites)',
                'Scenic coastal railway ride between Hue and Da Nang across Lang Co Bay',
                'Hoi An walking lanes (120,000 VND 5-site pass) and morning swim at An Bang Beach',
            ],
            'url'             => '/itineraries/central-vietnam-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-apr',
            'cta_label'       => 'View Central Vietnam Guide',
        ],
        [
            'id'              => 'southern-vietnam-7d',
            'title'           => '7-Day Southern Vietnam & Mekong Delta',
            'duration_label'  => '7 Days',
            'duration_bucket' => '7d',
            'style_labels'    => ['Food', 'River & Island'],
            'style_values'    => ['classic', 'food', 'beach'],
            'gateway_label'   => 'Ho Chi Minh City',
            'gateway_value'   => 'hcmc',
            'route_summary'   => 'Ho Chi Minh City &rarr; Ben Tre &rarr; Can Tho &rarr; Phu Quoc',
            'description'     => 'A dry-season southern circuit pairing Saigon urban dining and Cu Chi Tunnels with Mekong Delta river towns and a 55-minute island flight or ferry hop to Phu Quoc.',
            'highlights'      => [
                'District 1 landmarks, Metro Line 1 (6,000–20,000 VND), and evening street food in District 3',
                'Early morning Cai Rang Floating Market boat loop in Can Tho (350,000–500,000 VND)',
                'Direct short hop to Phu Quoc beaches or Con Dao National Park',
            ],
            'url'             => '/itineraries/southern-vietnam-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-jan',
            'cta_label'       => 'View Southern Vietnam Guide',
        ],
        [
            'id'              => 'hcmc-city-break-2d',
            'title'           => '2-3 Days Ho Chi Minh City Break',
            'duration_label'  => '2-3 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['City Break', 'Food'],
            'style_values'    => ['classic', 'food'],
            'gateway_label'   => 'Ho Chi Minh City',
            'gateway_value'   => 'hcmc',
            'route_summary'   => 'District 1 &rarr; War Remnants &rarr; Cho Lon &rarr; Metro Line 1',
            'description'     => 'A compact 48-hour Saigon itinerary covering historic central avenues, War Remnants Museum (60,000 VND, effective Oct 1, 2026), Independence Palace (40,000 VND), and southern culinary alleys.',
            'highlights'      => [
                'Tan Son Nhat Airport arrival via Bus 109 (15,000 VND) or metered taxi to District 1',
                'Morning walk through Independence Palace, Central Post Office, and War Remnants Museum',
                'Evening broken rice (com tam) and banh xeo trail across District 1 and District 3',
            ],
            'url'             => '/itineraries/ho-chi-minh-city-in-2-days/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-dec',
            'cta_label'       => 'View HCMC 2-Day Guide',
        ],
        [
            'id'              => 'northeast-loop-7d',
            'title'           => '7-Day Northeast Frontier (Ha Giang & Cao Bang)',
            'duration_label'  => '7 Days',
            'duration_bucket' => '7d',
            'style_labels'    => ['Adventure', 'Mountains'],
            'style_values'    => ['adventure', 'slow'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Ha Giang &rarr; Bao Lac &rarr; Cao Bang &rarr; Ba Be Lake',
            'description'     => 'An overland mountain circuit linking the Dong Van Karst Plateau with Ban Gioc Waterfall (40,000 VND entry, effective July 4, 2026) and Ba Be National Park boat crossings in northern Vietnam.',
            'highlights'      => [
                'Ma Pi Leng Pass ridge viewpoints and Nho Que River boat ride through Tu San Canyon',
                'Border waterfalls at Ban Gioc and limestone chambers at Nguom Ngao Cave in Cao Bang',
                'Calm freshwater lake homestays and wooden boat crossings at Ba Be National Park',
            ],
            'url'             => '/itineraries/northeast-vietnam-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-oct',
            'cta_label'       => 'View Northeast Itinerary',
        ],
        [
            'id'              => 'northwest-loop-7d',
            'title'           => '7-Day Northwest Passes (Mu Cang Chai & Sa Pa)',
            'duration_label'  => '7 Days',
            'duration_bucket' => '7d',
            'style_labels'    => ['Trekking', 'Scenic Passes'],
            'style_values'    => ['adventure', 'slow'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Mai Chau &rarr; Mu Cang Chai &rarr; Sa Pa &rarr; Bac Ha',
            'description'     => 'A mountain loop built for September–October golden rice harvest, crossing Khau Pha and O Quy Ho passes between quiet valley stilt houses and high-altitude terraces.',
            'highlights'      => [
                'Cycling flat Thai minority valley lanes in Mai Chau (140 km southwest of Hanoi)',
                'Steep terraced amphitheaters at La Pan Tan and Che Cu Nha in Mu Cang Chai',
                'Sunday highland market in Bac Ha and Muong Hoa valley treks around Sa Pa',
            ],
            'url'             => '/itineraries/northwest-vietnam-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-sep',
            'cta_label'       => 'View Northwest Itinerary',
        ],
        [
            'id'              => 'central-highlands-7d',
            'title'           => '7-Day Central Highlands & Coffee Plateau',
            'duration_label'  => '7 Days',
            'duration_bucket' => '7d',
            'style_labels'    => ['Cool Climate', 'Slow Travel'],
            'style_values'    => ['slow', 'adventure', 'food'],
            'gateway_label'   => 'Ho Chi Minh City',
            'gateway_value'   => 'hcmc',
            'route_summary'   => 'Da Lat &rarr; Buon Ma Thuot &rarr; Pleiku &rarr; Mang Den',
            'description'     => 'A cooler upland route at 800m–1,500m elevation linking Da Lat pine hills, Dak Lak Robusta coffee estates, volcanic crater lakes near Pleiku, and quiet forest stays in Mang Den.',
            'highlights'      => [
                'Cool 15–24 deg C mountain weather, specialty Arabica cafes, and waterfall trails in Da Lat',
                'Dray Nur Waterfall and coffee farm visits around Buon Ma Thuot',
                'Uncrowded pine forest walks and Kon Tum wooden church stopovers along QL14',
            ],
            'url'             => '/itineraries/central-highlands-vietnam-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-feb',
            'cta_label'       => 'View Highlands Itinerary',
        ],
        [
            'id'              => 'short-5d',
            'title'           => '5 Days in Vietnam (Single-Region Plan)',
            'duration_label'  => '5 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Short Trip', 'Zero Flights'],
            'style_values'    => ['classic', 'food'],
            'gateway_label'   => 'Hanoi or HCMC',
            'gateway_value'   => 'both',
            'route_summary'   => 'Choose 1 Region: North Karsts, Central Coast, or South & Delta',
            'description'     => 'Three focused zero-flight 5-day plans tailored by season so short-holiday visitors spend daylight exploring rather than waiting inside domestic airport terminals.',
            'highlights'      => [
                'North (Oct–May): Hanoi (2N) -> Ninh Binh (1N) -> Ha Long/Lan Ha Cruise (1N)',
                'Central (Feb–Aug): Hoi An (3N) + My Son + Hai Van Pass train + Hue (1N)',
                'South (Dec–Apr): Ho Chi Minh City (2N) + Ben Duoc Cu Chi + Can Tho floating market',
            ],
            'url'             => '/itineraries/5-days-in-vietnam/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-nov',
            'cta_label'       => 'View 5-Day Itinerary',
        ],
        [
            'id'              => 'grand-30d',
            'title'           => '30 Days in Vietnam (1-Month Grand Loop)',
            'duration_label'  => '30 Days',
            'duration_bucket' => '21d',
            'style_labels'    => ['1 Month', 'Slow Travel'],
            'style_values'    => ['slow', 'adventure', 'culture'],
            'gateway_label'   => 'Hanoi or HCMC',
            'gateway_value'   => 'both',
            'route_summary'   => 'Hanoi &rarr; Ha Giang &rarr; Sa Pa &rarr; Bay &rarr; Phong Nha &rarr; Coast &rarr; Da Lat &rarr; Delta &rarr; Islands',
            'description'     => 'Complete 1-month north-to-south overland circuit fitting comfortably inside the 45-day visa waiver or $25 USD 90-day e-Visa with built-in slow-travel pauses.',
            'highlights'      => [
                '4D3N Ha Giang Loop + Sa Pa terraces + 3D2N Lan Ha Bay & Ninh Binh karsts',
                'Phong Nha caves, Quang Tri DMZ, Hue Citadel, Hoi An, and Da Lat pine highlands',
                'Saigon Metro Line 1, Mekong Delta canals, and a Phu Quoc or Con Dao island finale',
            ],
            'url'             => '/itineraries/30-days-in-vietnam/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/#month-mar',
            'cta_label'       => 'View 30-Day Itinerary',
        ],
        [
            'id'              => 'northern-vietnam-10d',
            'title'           => '7-10 Days Northern Vietnam Loop',
            'duration_label'  => '7-10 Days',
            'duration_bucket' => '10d',
            'style_labels'    => ['Karsts & Alps', 'Zero Flights'],
            'style_values'    => ['classic', 'adventure'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Sa Pa or Ha Giang &rarr; Lan Ha Bay &rarr; Ninh Binh',
            'description'     => 'Zero-flight northern overland route combining Hanoi heritage, one alpine frontier (Sa Pa or Ha Giang Loop), an overnight sea cruise, and direct QL10 transfer to Ninh Binh.',
            'highlights'      => [
                'Direct 190 km Ha Long to Ninh Binh limousine bypasses backtracking through Hanoi',
                'Choose Sa Pa guided treks (7-8 days) or 4D3N Ha Giang Loop (9-10 days)',
                'Includes all verified 2026-2027 expressway vans, sleeper trains, and statutory permits',
            ],
            'url'             => '/itineraries/northern-vietnam-itinerary/',
            'season_url'      => '/plan/best-time-for-northern-vietnam/',
            'cta_label'       => 'View Northern Itinerary',
        ],
        [
            'id'              => 'halong-lanha-3d',
            'title'           => '3-Day Ha Long & Lan Ha Bay (3D2N)',
            'duration_label'  => '3 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Cruise', 'Kayaking'],
            'style_values'    => ['beach', 'slow'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Tuan Chau / Dong Bai &rarr; Lan Ha Lagoons &rarr; Viet Hai Village &rarr; Cat Ba',
            'description'     => 'Deep-bay 3D2N itinerary unlocking an uninterrupted middle day cycling Viet Hai Village, kayaking empty Ba Trai Dao coves, or pairing 1 night on Cat Ba Island.',
            'highlights'      => [
                'Covers statutory 600,000 VND 3D2N Lan Ha & 610,000 VND Ha Long permits',
                'Compares all-inclusive 3D2N luxury balcony ship vs budget Cat Ba hybrid plan',
                'Direct Day 3 exit to Hanoi, Cat Bi Airport (HPH), or Ninh Binh via QL10',
            ],
            'url'             => '/itineraries/ha-long-lan-ha-bay-3-day-itinerary/',
            'season_url'      => '/plan/best-time-for-northern-vietnam/',
            'cta_label'       => 'View 3-Day Bay Plan',
        ],
        [
            'id'              => 'ninh-binh-2d',
            'title'           => '2-Day Ninh Binh Karst & Cycling Plan',
            'duration_label'  => '2 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Nature', 'Cycling'],
            'style_values'    => ['classic', 'slow'],
            'gateway_label'   => 'Hanoi',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Tam Coc &rarr; Hoa Lu &rarr; Bich Dong &rarr; Hang Mua &rarr; Trang An Route 3',
            'description'     => 'An overnight Tam Coc / Trang An schedule that beats Hanoi day-tripper coach waves with 06:00 Hang Mua sunrise views and 07:30 Trang An Route 3 sampans.',
            'highlights'      => [
                'Trang An Route 3 (300,000 VND) through 1,000m Hang Dot cave + Vu Lam Palace',
                '486-step Hang Mua viewpoint (150,000 VND), Hoa Lu (20,000 VND), and Bich Dong cycling',
                'Direct evening SE3/SE19 rail south or morning limousine east to Ha Long Bay',
            ],
            'url'             => '/itineraries/ninh-binh-2-day-itinerary/',
            'season_url'      => '/plan/best-time-for-northern-vietnam/',
            'cta_label'       => 'View Ninh Binh 2-Day Plan',
        ],
        [
            'id'              => 'phong-nha-dmz-3d',
            'title'           => '3-Day Phong Nha Caves & Quang Tri DMZ',
            'duration_label'  => '3 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Caves', 'History'],
            'style_values'    => ['adventure', 'culture'],
            'gateway_label'   => 'Hanoi or HCMC',
            'gateway_value'   => 'both',
            'route_summary'   => 'Dong Hoi &rarr; Paradise &amp; Phong Nha Caves &rarr; Vinh Moc DMZ &rarr; Hue',
            'description'     => 'Built for Quang Tri National Tourism Year 2027: links cathedral-sized UNESCO caves in Phong Nha with a one-way historical DMZ road trip straight into Hue.',
            'highlights'      => [
                'Paradise Cave (270,000 VND incl. buggy), Phong Nha boat (700k charter), & Dark Cave',
                'One-way Day 3 drive via Hien Luong Bridge (50k) & Vinh Moc Tunnels (50k) to Hue',
                'Arrives cleanly via overnight SE3/SE19 train to Ga Dong Hoi (05:00-05:30)',
            ],
            'url'             => '/itineraries/phong-nha-dmz-3-day-itinerary/',
            'season_url'      => '/plan/best-time-for-central-vietnam/',
            'cta_label'       => 'View Phong Nha & DMZ Plan',
        ],
        [
            'id'              => 'mekong-delta-3d',
            'title'           => '2-4 Days Mekong Delta Waterways',
            'duration_label'  => '2-4 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Waterways', 'Food'],
            'style_values'    => ['food', 'slow', 'culture'],
            'gateway_label'   => 'Ho Chi Minh City',
            'gateway_value'   => 'hcmc',
            'route_summary'   => 'Saigon &rarr; Ben Tre &rarr; Can Tho Floating Market &rarr; Tra Su &rarr; Phu Quoc',
            'description'     => 'Escape touristy day buses with 3-hour CT01 expressway access to Ben Tre coconut canals, 05:30 Cai Rang Floating Market boats, Tra Su Forest, and Ha Tien island ferries.',
            'highlights'      => [
                '05:30 private wooden sampan at Cai Rang Floating Market (350k-500k VND)',
                'Tra Su Cajuput Forest (200,000 VND entry + motorboat) & Chau Doc Cham villages',
                'Zero-backtrack onward ferries to Phu Quoc (215k-250k) or Phnom Penh speedboat',
            ],
            'url'             => '/itineraries/mekong-delta-itinerary/',
            'season_url'      => '/plan/best-time-for-southern-vietnam/',
            'cta_label'       => 'View Mekong Itinerary',
        ],
        [
            'id'              => 'phu-quoc-5d',
            'title'           => '4-5 Days Phu Quoc Island Escape',
            'duration_label'  => '4-5 Days',
            'duration_bucket' => 'short',
            'style_labels'    => ['Beach', 'Islands'],
            'style_values'    => ['beach', 'slow', 'family'],
            'gateway_label'   => 'Phu Quoc (PQC)',
            'gateway_value'   => 'hcmc',
            'route_summary'   => 'Duong Dong &rarr; Hon Thom Cable Car &rarr; Khem &amp; Sao Beach &rarr; North Island',
            'description'     => 'A zone-grouped island plan combining the 7,899.9m Hon Thom marine cable car (850,000 VND), Khem and Sao beaches, paid 2026 VinBus 17/19 routes (20k-50k VND), and 30-day visa-free PQC rules.',
            'highlights'      => [
                'Hon Thom Cable Car (850,000 VND) and Sunset Town Kiss Bridge in the south',
                'Sheltered east-coast swims at Khem Beach and fresh bun quay in Duong Dong',
                'Optional Vinpearl Safari (950k) & VinWonders (1,050k; 1,500k combo) or National Park loop',
            ],
            'url'             => '/itineraries/phu-quoc-itinerary/',
            'season_url'      => '/plan/best-time-for-southern-vietnam/',
            'cta_label'       => 'View Phu Quoc Itinerary',
        ],
        [
            'id'              => 'vietnam-luxury-14d',
            'title'           => '10-14 Days Vietnam Five-Star Luxury Route',
            'duration_label'  => '10-14 Days',
            'duration_bucket' => '14d',
            'style_labels'    => ['Luxury', '5-Star Villas'],
            'style_values'    => ['classic', 'beach', 'slow', 'food'],
            'gateway_label'   => 'Hanoi &rarr; HCMC',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi Metropole &rarr; Lan Ha Suite &rarr; Hue &rarr; Hoi An Villas &rarr; The Vietage &rarr; Saigon',
            'description'     => 'Unhurried 2 to 3-night stays at Vietnam\'s finest heritage hotels, boutique Lan Ha Bay suites, central beachfront pool villas, The Vietage coastal rail ($420-$490), and Michelin dining.',
            'highlights'      => [
                'VIP airport fast-track, French Quarter suites, and 1-star Michelin Hanoi & Saigon tasting menus',
                'Boutique 10-to-24-suite Lan Ha Bay vessel and private chauffeur over Hai Van Pass',
                'The Vietage by Anantara rail to Quy Nhon, Ninh Van Bay, or Vinh Hy cliffside pool villas',
            ],
            'url'             => '/itineraries/vietnam-luxury-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/',
            'cta_label'       => 'View Luxury Itinerary',
        ],
        [
            'id'              => 'slow-travel-24d',
            'title'           => '21-28 Days Slow Travel Vietnam Route',
            'duration_label'  => '21-28 Days',
            'duration_bucket' => '21d',
            'style_labels'    => ['Slow Travel', 'Rail'],
            'style_values'    => ['slow', 'classic', 'food'],
            'gateway_label'   => 'Hanoi &rarr; HCMC',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi (4N) &rarr; Ninh Binh (3N) &rarr; Hue (3N) &rarr; Hoi An (5N) &rarr; Da Lat (4N) &rarr; South Island (5N)',
            'description'     => 'Unhurried 3-to-5-night stays per base linked by overnight SE1/SE3 sleeper trains and the 207k-234k VND HD1/HD3 coastal heritage train, keeping 25% of your calendar unscheduled.',
            'highlights'      => [
                '4-to-5-night multi-day bases cutting daily transit spend by 35% with zero rush',
                '07:30 Trang An boat (300k VND), Hue royal combo (420k VND), and Da Lat pine hills',
                'Fits cleanly inside 45-day unilateral visa exemption or $25 USD 90-day e-Visa',
            ],
            'url'             => '/itineraries/slow-travel-vietnam-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/',
            'cta_label'       => 'View Slow Travel Plan',
        ],
        [
            'id'              => 'vietnam-honeymoon-14d',
            'title'           => '10-14 Days Vietnam Romantic Honeymoon',
            'duration_label'  => '10-14 Days',
            'duration_bucket' => '14d',
            'style_labels'    => ['Honeymoon', 'Couples'],
            'style_values'    => ['beach', 'slow', 'classic'],
            'gateway_label'   => 'Hanoi &rarr; HCMC',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi French Quarter &rarr; Lan Ha Suite &rarr; Hoi An &rarr; Season-Matched Beach Villa',
            'description'     => 'A couple-first romantic cadence pairing Hanoi heritage hotels, private-balcony Lan Ha Bay cruises, lantern-lit Hoi An villas, and 4-5 barefoot beach-sanctuary nights matched to your travel month.',
            'highlights'      => [
                'Winter Nov-Apr finale: Regent Phu Quoc or Six Senses Con Dao dry ocean coves',
                'Summer May-Aug finale: The Vietage luxury rail to Bai San Ho, Ninh Van Bay, or Vinh Hy',
                'Private VIP arrival fast-track, Michelin Hanoi dining, and honeymoon resort perks',
            ],
            'url'             => '/itineraries/vietnam-honeymoon-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/',
            'cta_label'       => 'View Honeymoon Plan',
        ],
        [
            'id'              => 'vietnam-food-12d',
            'title'           => '10-14 Days Vietnam Culinary & Street Food',
            'duration_label'  => '10-14 Days',
            'duration_bucket' => '14d',
            'style_labels'    => ['Food', 'Culture'],
            'style_values'    => ['food', 'classic', 'slow'],
            'gateway_label'   => 'Hanoi &rarr; HCMC',
            'gateway_value'   => 'hanoi',
            'route_summary'   => 'Hanoi &rarr; Hue &rarr; Hoi An &amp; Da Nang &rarr; Saigon Alleys &rarr; Can Tho Floating Market',
            'description'     => 'Follow Vietnam\'s regional flavor shift from northern bun cha and egg coffee to spicy Hue royal bowls, Hoi An cao lau cooking schools, and Saigon District 4 night alleys.',
            'highlights'      => [
                '40k-75k VND single-dish sidewalk specialists paired with Gia, Tam Vi & Anan Saigon',
                'Regional coffee trail: Hanoi egg coffee, Hue salt coffee, and Saigon vot brews',
                'Hands-on Tra Que market cooking class in Hoi An and 05:30 Cai Rang noodle boat',
            ],
            'url'             => '/itineraries/vietnam-food-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/',
            'cta_label'       => 'View Food Itinerary',
        ],
        [
            'id'              => 'vietnam-beach-island-12d',
            'title'           => '10-14 Days Vietnam Beaches & Islands',
            'duration_label'  => '10-14 Days',
            'duration_bucket' => '14d',
            'style_labels'    => ['Beach', 'Islands'],
            'style_values'    => ['beach', 'slow', 'adventure'],
            'gateway_label'   => 'HCMC or Da Nang',
            'gateway_value'   => 'both',
            'route_summary'   => 'Winter: Con Dao + Phu Quoc + Phu Quy | Summer: Da Nang + Quy Nhon + Nha Trang',
            'description'     => 'Two season-locked coastal circuits matching Vietnam\'s split monsoons so you swim calm turquoise bays year-round with verified 2026-2027 ferry and island flight links.',
            'highlights'      => [
                'Track A (Nov-Apr): Con Dao reefs, Phu Quoc Hon Thom (850k VND), and Phu Quy cliffs',
                'Track B (May-Aug): An Bang & Cham Islands (100k fee), Ky Co bays, and Vinh Hy coast',
                'Verified 2026-2027 catamaran fares (216k-450k VND) and monsoon buffer planning',
            ],
            'url'             => '/itineraries/vietnam-beach-island-itinerary/',
            'season_url'      => '/plan/best-time-to-visit-vietnam/',
            'cta_label'       => 'View Beach & Island Plan',
        ],
    ];
}

/**
 * Renders the Interactive Itinerary Finder HTML markup.
 *
 * @return string
 */
function vg_render_itinerary_finder_html(): string
{
    $catalog = vg_get_itinerary_finder_catalog();
    $totalCount = count($catalog);

    ob_start();
    ?>
    <section class="vg-itinerary-finder" id="itinerary-finder" data-vg-qr-title="<?php echo esc_attr__('Vietnam Route Itinerary', 'vietnamguide-premium'); ?>" aria-label="<?php esc_attr_e('Interactive Vietnam Itinerary Finder', 'vietnamguide-premium'); ?>">
        <div class="vg-finder-intro">
            <span class="vg-finder-kicker"><?php esc_html_e('Route Finder', 'vietnamguide-premium'); ?></span>
            <div class="vg-finder-title" role="heading" aria-level="3"><?php esc_html_e('Find a Vietnam Itinerary', 'vietnamguide-premium'); ?></div>
            <p class="vg-finder-subtitle"><?php esc_html_e('Filter day-by-day itineraries by trip length, travel style, and starting city.', 'vietnamguide-premium'); ?></p>
        </div>

        <noscript>
            <div class="vg-itinerary-noscript-card">
                <p>2026 Recommended Classic Vietnam Routes (No-JavaScript Reference):</p>
                <p>Interactive itinerary finder requires JavaScript. Core route benchmarks for first-timers:</p>
                <ul>
                    <li><strong>7-Day Northern Highlights:</strong> Hanoi (3d) &rarr; Ninh Binh (2d) &rarr; Ha Long Bay Cruise (2d).</li>
                    <li><strong>10-Day Classic Route:</strong> Hanoi (2d) &rarr; Ha Long (2d) &rarr; Da Nang/Hoi An (3d) &rarr; HCMC &amp; Mekong Delta (3d).</li>
                    <li><strong>14-Day Complete Cross-Country:</strong> Hanoi (2d) &rarr; Ninh Binh (2d) &rarr; Ha Long (2d) &rarr; Hue (2d) &rarr; Hoi An (3d) &rarr; HCMC &amp; Mekong (3d).</li>
                    <li><strong>21-Day In-Depth Northern Loop &amp; Islands:</strong> Adds Ha Giang Loop (4d) and Phu Quoc island beaches (3d).</li>
                </ul>
            </div>
        </noscript>

        <div class="vg-finder-controls">
            <div class="vg-finder-group" role="group" aria-labelledby="vg-filter-duration-label">
                <span class="vg-finder-label" id="vg-filter-duration-label"><?php esc_html_e('Trip Length', 'vietnamguide-premium'); ?></span>
                <div class="vg-finder-pills">
                    <button type="button" class="vg-finder-pill is-active" data-group="duration" data-value="all" aria-pressed="true"><?php esc_html_e('All Lengths', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="duration" data-value="short" aria-pressed="false"><?php esc_html_e('1–5 Days', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="duration" data-value="7d" aria-pressed="false"><?php esc_html_e('7 Days', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="duration" data-value="10d" aria-pressed="false"><?php esc_html_e('10 Days', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="duration" data-value="14d" aria-pressed="false"><?php esc_html_e('14 Days', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="duration" data-value="21d" aria-pressed="false"><?php esc_html_e('21 Days', 'vietnamguide-premium'); ?></button>
                </div>
            </div>

            <div class="vg-finder-group" role="group" aria-labelledby="vg-filter-style-label">
                <span class="vg-finder-label" id="vg-filter-style-label"><?php esc_html_e('Travel Style', 'vietnamguide-premium'); ?></span>
                <div class="vg-finder-pills">
                    <button type="button" class="vg-finder-pill is-active" data-group="style" data-value="all" aria-pressed="true"><?php esc_html_e('All Styles', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="style" data-value="classic" aria-pressed="false"><?php esc_html_e('Classic & Highlights', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="style" data-value="slow" aria-pressed="false"><?php esc_html_e('Slow & Culture', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="style" data-value="adventure" aria-pressed="false"><?php esc_html_e('Adventure & Nature', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="style" data-value="beach" aria-pressed="false"><?php esc_html_e('Beach & Islands', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="style" data-filter="style" data-value="food" aria-pressed="false"><?php esc_html_e('Food & Culture', 'vietnamguide-premium'); ?></button>
                </div>
            </div>

            <div class="vg-finder-group" role="group" aria-labelledby="vg-filter-gateway-label">
                <span class="vg-finder-label" id="vg-filter-gateway-label"><?php esc_html_e('Starting Airport', 'vietnamguide-premium'); ?></span>
                <div class="vg-finder-pills">
                    <button type="button" class="vg-finder-pill is-active" data-group="gateway" data-value="all" aria-pressed="true"><?php esc_html_e('Any Gateway', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="gateway" data-value="hanoi" aria-pressed="false"><?php esc_html_e('Hanoi (North)', 'vietnamguide-premium'); ?></button>
                    <button type="button" class="vg-finder-pill" data-group="gateway" data-value="hcmc" aria-pressed="false"><?php esc_html_e('HCMC (South)', 'vietnamguide-premium'); ?></button>
                </div>
            </div>
        </div>

        <div class="vg-finder-status-bar">
            <p class="vg-finder-count-text">
                <?php
                /* translators: %d: number of itineraries matching */
                printf(
                    esc_html__('Showing %s itineraries', 'vietnamguide-premium'),
                    '<strong class="vg-finder-count">' . (int) $totalCount . '</strong>'
                );
                ?>
            </p>
            <button type="button" class="vg-finder-reset-btn" hidden aria-label="<?php esc_attr_e('Reset all itinerary filters', 'vietnamguide-premium'); ?>">
                <?php esc_html_e('Reset filters', 'vietnamguide-premium'); ?> &times;
            </button>
        </div>

        <div class="vg-finder-grid">
            <?php foreach ($catalog as $item) : ?>
                <article class="vg-finder-card"
                         data-duration="<?php echo esc_attr($item['duration_bucket']); ?>"
                         data-styles="<?php echo esc_attr(implode(',', $item['style_values'])); ?>"
                         data-gateway="<?php echo esc_attr($item['gateway_value']); ?>">
                    <div class="vg-finder-card-header">
                        <span class="vg-finder-duration"><?php echo esc_html($item['duration_label']); ?></span>
                        <div class="vg-finder-badges">
                            <?php foreach ($item['style_labels'] as $badge) : ?>
                                <span class="vg-finder-badge"><?php echo esc_html($badge); ?></span>
                            <?php endforeach; ?>
                        </div>
                    </div>
                    <div class="vg-finder-card-title" role="heading" aria-level="3">
                        <a href="<?php echo esc_url($item['url']); ?>">
                            <?php echo esc_html($item['title']); ?>
                        </a>
                    </div>
                    <div class="vg-finder-route">
                        <span class="vg-finder-route-icon" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg></span>
                        <span><?php echo wp_kses($item['route_summary'], []); ?></span>
                    </div>
                    <p class="vg-finder-card-desc"><?php echo esc_html($item['description']); ?></p>
                    <ul class="vg-finder-highlights">
                        <?php foreach ($item['highlights'] as $highlight) : ?>
                            <li><?php echo esc_html($highlight); ?></li>
                        <?php endforeach; ?>
                    </ul>
                    <div class="vg-finder-card-footer">
                        <span class="vg-finder-gateway-note">
                            <span aria-hidden="true">&rarr;</span> <?php echo esc_html($item['gateway_label']); ?>
                        </span>
                        <div class="vg-finder-card-links">
                            <a href="<?php echo esc_url(home_url($item['season_url'] ?? '/plan/best-time-to-visit-vietnam/')); ?>" class="vg-finder-weather-link vg-synergy-bridge" title="<?php esc_attr_e('Check best month and weather for this route', 'vietnamguide-premium'); ?>">
                                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/></svg> <?php esc_html_e('Weather', 'vietnamguide-premium'); ?>
                            </a>
                            <a href="<?php echo esc_url($item['url']); ?>" class="vg-finder-cta">
                                <?php echo esc_html($item['cta_label']); ?> <span aria-hidden="true">&rarr;</span>
                            </a>
                        </div>
                    </div>
                </article>
            <?php endforeach; ?>
        </div>

        <div class="vg-finder-empty" hidden>
            <div class="vg-finder-empty-inner">
                <span class="vg-finder-empty-icon" aria-hidden="true">&mdash;</span>
                <div class="vg-finder-empty-title" role="heading" aria-level="3"><?php esc_html_e('No itineraries match all selected filters', 'vietnamguide-premium'); ?></div>
                <p class="vg-finder-empty-desc"><?php esc_html_e('Try choosing a different trip length or selecting "All Styles" to see more routes.', 'vietnamguide-premium'); ?></p>
                <button type="button" class="vg-finder-empty-reset">
                    <?php esc_html_e('Reset All Filters', 'vietnamguide-premium'); ?>
                </button>
            </div>
        </div>

        <!-- 2025–2026 Verified Vietnam Railways (dsvn.vn) & Domestic Aviation Reference Ledger -->
        <details class="vg-finder-rail-air-ledger" id="vg-finder-rail-air-ledger">
            <summary>
                <span><?php esc_html_e('2025–2026 Train (dsvn.vn) & Domestic Flight Schedules', 'vietnamguide-premium'); ?></span>
                <span><?php esc_html_e('2025–2026 Schedules & Fares', 'vietnamguide-premium'); ?></span>
            </summary>
            <div class="vg-finder-ledger-body">
                <div class="vg-finder-ledger-card">
                    <div role="heading" aria-level="3"><?php esc_html_e('Central Heritage Train (HĐ1/HĐ2/HĐ3/HĐ4: Hue ↔ Da Nang)', 'vietnamguide-premium'); ?></div>
                    <p><strong><?php esc_html_e('Official DSVN Schedule:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('From Hue: HĐ1 departs 07:45 (arrives Da Nang 10:35) & HĐ3 departs 14:25 (arrives 17:40). From Da Nang: HĐ2 departs 07:50 (arrives Hue 11:05) & HĐ4 departs 15:00 (arrives 17:45).', 'vietnamguide-premium'); ?></p>
                    <p><strong><?php esc_html_e('Fare & Stopover:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('Includes a 10-minute scenic stop at Lang Co Station and a live Ca Hue music carriage over Hai Van Pass. Official dsvn.vn ticket: 207,000–234,000 VND (~$8–$9 USD) standard AC soft seat; 395,000–407,000 VND VIP heritage carriage.', 'vietnamguide-premium'); ?></p>
                </div>
                <div class="vg-finder-ledger-card">
                    <div role="heading" aria-level="3"><?php esc_html_e('Reunification Express Overnight (SE1/SE2 & SE3/SE4)', 'vietnamguide-premium'); ?></div>
                    <p><strong><?php esc_html_e('Hanoi ↔ Hue / Da Nang:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('SE3 departs Hanoi 19:20 (arrives Hue 08:48, Da Nang 11:36); SE1 departs Hanoi 22:20 (arrives Hue 10:25); SE19 departs Hanoi 19:40. 4-berth AC soft sleeper (Khoang 4 điều hòa): 950,000–1,350,000 VND ($37–$52 USD); private VIP 2-berth/Lotus cabin: 1,650,000–2,450,000 VND ($63–$94 USD).', 'vietnamguide-premium'); ?></p>
                    <p><strong><?php esc_html_e('Full Hanoi ↔ Saigon (1,726 km):', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('SE2 departs Saigon 20:35 / SE4 departs 19:25 (32–34 hours total). Standard 4-berth AC soft sleeper: 1,350,000–1,950,000 VND ($52–$75 USD), rising to 2,300,000–2,750,000 VND ($88–$106 USD) during peak season or in upgraded tourist cabins. Book directly at dsvn.vn.', 'vietnamguide-premium'); ?></p>
                </div>
                <div class="vg-finder-ledger-card">
                    <div role="heading" aria-level="3"><?php esc_html_e('Northern Highlands Sleeper (SP3/SP4: Hanoi ↔ Lao Cai / Sa Pa)', 'vietnamguide-premium'); ?></div>
                    <p><strong><?php esc_html_e('Overnight Rail Schedule:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('SP3 departs Hanoi Station (Tran Quy Cap Gate B) at 22:00 → arrives Lao Cai Station at 05:55 (7h 55m). Return SP4 departs Lao Cai at 21:30 → arrives Hanoi at 05:25.', 'vietnamguide-premium'); ?></p>
                    <p><strong><?php esc_html_e('Cabin Fares & Mountain Transfer:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('DSVN 4-berth sleeper: 450,000–750,000 VND ($17–$29 USD); private wood-paneled tourist cabin (Chapa / Sapaly / Laman Express): 1,450,000–1,950,000 VND ($56–$75 USD). From Lao Cai Station to Sa Pa (35 km, 50 mins): Public Bus #01 costs 26,000 VND ($1 USD), shared minivan/limousine costs 90,000–200,000 VND/person ($3.50–$8 USD), or private taxi costs 350,000+ VND ($13.50+ USD).', 'vietnamguide-premium'); ?></p>
                </div>
                <div class="vg-finder-ledger-card">
                    <div role="heading" aria-level="3"><?php esc_html_e('Domestic Aviation Baggage & Check-in Rules (VN vs VJ)', 'vietnamguide-premium'); ?></div>
                    <p><strong><?php esc_html_e('Vietnam Airlines (VN):', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('Carry-on allows 10kg main bag + 2kg personal item (12kg total Economy / 18kg Business). Economy Classic & Flex include 1 × 23kg checked bag (<= 158 cm); Economy Lite promotional fares exclude free checked baggage on domestic routes.', 'vietnamguide-premium'); ?></p>
                    <p><strong><?php esc_html_e('Vietjet Air (VJ) & Check-in Cutoff:', 'vietnamguide-premium'); ?></strong> <?php esc_html_e('Strict 7kg total carry-on limit; pre-book 15–30kg checked baggage online >= 3 hours before departure (160,000–350,000 VND) to avoid 450,000–700,000 VND gate penalties. Domestic check-in counters close strictly 40–50 minutes before scheduled departure; lithium power banks (<= 100Wh) must stay in carry-on.', 'vietnamguide-premium'); ?></p>
                </div>
            </div>
        </details>

        <!-- Viral Social & Deep-Link Sharing Bar -->
        <div class="vg-tool-share-bar">
            <span class="vg-share-label"><?php esc_html_e('Share Route:', 'vietnamguide-premium'); ?></span>
            <button type="button" class="vg-btn-share" id="vg-finder-share-link">
                <span><?php esc_html_e('Copy Route Link', 'vietnamguide-premium'); ?></span>
            </button>
            <a href="#" class="vg-btn-share vg-btn-share--wa" id="vg-finder-share-wa" target="_blank" rel="noopener noreferrer">
                <span>WhatsApp</span>
            </a>
            <a href="#" class="vg-btn-share vg-btn-share--tg" id="vg-finder-share-tg" target="_blank" rel="noopener noreferrer">
                <span>Telegram</span>
            </a>
            <button type="button" class="vg-btn-share vg-btn-share--qr" id="vg-finder-share-qr" aria-label="<?php esc_attr_e('Show QR code for mobile', 'vietnamguide-premium'); ?>">
                <span><?php esc_html_e('QR to Phone', 'vietnamguide-premium'); ?></span>
            </button>
        </div>

        <div class="vg-finder-toolkit vg-tool-synergy-bar">
            <div class="vg-finder-tk-title"><?php esc_html_e('More Planning Tools', 'vietnamguide-premium'); ?></div>
            <div class="vg-finder-tk-grid">
                <a href="<?php echo esc_url(home_url('/plan/vietnam-travel-cost/')); ?>" class="vg-finder-tk-card vg-synergy-bridge">
                    <span class="vg-finder-tk-badge"><?php esc_html_e('Budget', 'vietnamguide-premium'); ?></span>
                    <strong><?php esc_html_e('Travel Cost Calculator', 'vietnamguide-premium'); ?></strong>
                    <span><?php esc_html_e('Estimate 3–30 day spending by travel style', 'vietnamguide-premium'); ?> <span aria-hidden="true">&rarr;</span></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-evisa/')); ?>" class="vg-finder-tk-card vg-synergy-bridge">
                    <span class="vg-finder-tk-badge"><?php esc_html_e('Visa', 'vietnamguide-premium'); ?></span>
                    <strong><?php esc_html_e('Visa & E-Visa Checker', 'vietnamguide-premium'); ?></strong>
                    <span><?php esc_html_e('Verify 45-day exemption (24 countries) vs $25/$50 90-day E-Visa across 83 checkpoints', 'vietnamguide-premium'); ?> <span aria-hidden="true">&rarr;</span></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-airport-arrival-checklist/')); ?>" class="vg-finder-tk-card vg-synergy-bridge">
                    <span class="vg-finder-tk-badge"><?php esc_html_e('Transit', 'vietnamguide-premium'); ?></span>
                    <strong><?php esc_html_e('Airport Arrivals Guide', 'vietnamguide-premium'); ?></strong>
                    <span><?php esc_html_e('Grab pick-up zones, bus routes, and taxi fares across 9 gateway airports (HAN, SGN, DAD, CXR, PQC, HUI, DLI, VDH, HPH)', 'vietnamguide-premium'); ?> <span aria-hidden="true">&rarr;</span></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/best-time-to-visit-vietnam/')); ?>" class="vg-finder-tk-card vg-synergy-bridge">
                    <span class="vg-finder-tk-badge"><?php esc_html_e('Climate', 'vietnamguide-premium'); ?></span>
                    <strong><?php esc_html_e('Weather & Best Time to Visit', 'vietnamguide-premium'); ?></strong>
                    <span><?php esc_html_e('12-month regional weather & rainfall guide', 'vietnamguide-premium'); ?> <span aria-hidden="true">&rarr;</span></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-first-trip-planning-checklist/')); ?>" class="vg-finder-tk-card vg-synergy-bridge">
                    <span class="vg-finder-tk-badge"><?php esc_html_e('Packing', 'vietnamguide-premium'); ?></span>
                    <strong><?php esc_html_e('Packing Checklist', 'vietnamguide-premium'); ?></strong>
                    <span><?php esc_html_e('Interactive 24-item packing checklist saved in your browser', 'vietnamguide-premium'); ?> <span aria-hidden="true">&rarr;</span></span>
                </a>
            </div>
        </div>

        <div id="vg-finder-aria-status" class="screen-reader-text" role="status" aria-live="polite" aria-atomic="true"></div>
    </section>

    <?php
    return (string) ob_get_clean();
}

function vg_get_itinerary_finder_slugs(): array
{
    return [
        'itineraries',
        'best-vietnam-routes-first-time-visitors',
        'best-vietnam-cities-for-first-time-visitors',
        'how-many-days-in-vietnam',
        '5-days-in-vietnam',
        '30-days-in-vietnam',
        '3-weeks-in-vietnam-route',
        'north-to-south-vietnam-route',
        'north-to-south-vietnam-itinerary',
        'south-to-north-vietnam-route',
        'south-to-north-vietnam-itinerary',
        'northern-vietnam-itinerary',
        'vietnam-train-travel',
        'vietnam-train-travel-guide',
        'reunification-express-train-guide',
        'hanoi-to-hue-night-train-guide',
        'hue-to-da-nang-train-guide',
        'vietnam-night-train-safety-tips',
        'sleeper-buses-in-vietnam',
        'vietnam-sleeper-bus-guide',
        'vietnam-sleeper-bus-survival-guide',
        'phu-quoc-itinerary',
        'vietnam-luxury-itinerary',
    ];
}

/**
 * Shortcode handler for [vg_itinerary_finder].
 *
 * @return string
 */
function vg_itinerary_finder_shortcode(): string
{
    if (function_exists('vg_enqueue_toolkit_style')) {
        vg_enqueue_toolkit_style('itinerary-finder');
    }
    return vg_render_itinerary_finder_html();
}
add_shortcode('vg_itinerary_finder', 'vg_itinerary_finder_shortcode');

/**
 * Injects the Itinerary Finder component on the /itineraries/ hub page right after the lede hero.
 *
 * @param string $content Post content.
 * @return string
 */
function vg_inject_itinerary_finder_on_hub(string $content): string
{
    if (is_admin()) {
        return $content;
    }

    // Never inject into hero block
    if (strpos($content, 'vg-guide-hero') !== false) {
        return $content;
    }

    static $injectedPosts = [];
    $postId = get_the_ID();
    if ($postId && isset($injectedPosts[$postId])) {
        return $content;
    }

    $currentSlug = (string) get_post_field('post_name');
    $itinerarySlugs = vg_get_itinerary_finder_slugs();

    $isTargetPage = in_array($currentSlug, $itinerarySlugs, true)
        || is_page('itineraries')
        || (is_singular('page') && get_post_field('post_name') === 'itineraries')
        || is_page('best-vietnam-routes-first-time-visitors')
        || (is_singular('page') && get_post_field('post_name') === 'best-vietnam-routes-first-time-visitors');

    if (! $isTargetPage) {
        return $content;
    }

    if (has_shortcode($content, 'vg_itinerary_finder') || strpos($content, 'vg-itinerary-finder') !== false) {
        return $content;
    }

    if ($postId) {
        $injectedPosts[$postId] = true;
    }

    $finderHtml = vg_render_itinerary_finder_html();
    $heroClose = '<!-- /wp:group -->';
    $pos = strpos($content, $heroClose);

    if ($pos !== false) {
        $insertAt = $pos + strlen($heroClose);
        return substr($content, 0, $insertAt) . "\n\n" . $finderHtml . "\n\n" . substr($content, $insertAt);
    }

    return $finderHtml . "\n\n" . $content;
}
add_filter('the_content', 'vg_inject_itinerary_finder_on_hub', 20);
