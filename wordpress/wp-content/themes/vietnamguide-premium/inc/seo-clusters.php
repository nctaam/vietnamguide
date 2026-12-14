<?php
if (! defined('ABSPATH')) {
    exit;
}

/**
 * ==========================================================================
 * Stage 20: Rich Travel Structured Data & Contextual Destination Hub Linking
 * ==========================================================================
 * Provides rich Schema.org entities (TouristDestination, TouristTrip, TravelAction)
 * complementary to Rank Math's graph, and renders high-converting next-step
 * journey links between connected destination clusters.
 */

/**
 * Authoritative registry of connected destination clusters across Vietnam.
 */
function vg_get_travel_clusters_registry(): array
{
    static $registry = null;
    if ($registry !== null) {
        return $registry;
    }

    $registry = [
        'northern_triangle' => [
            'id'                 => 'northern_triangle',
            'name'               => 'Northern Golden Triangle',
            'hub'                => 'Hanoi',
            'hub_url'            => '/destinations/hanoi-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Hanoi',
                'geo'          => ['latitude' => 21.0285, 'longitude' => 105.8542],
                'name'         => 'Hanoi',
                'description'  => 'Vietnam\'s 1,000-year-old capital city, featuring the historic Old Quarter, French colonial boulevards, dense street-food culture, and direct expressway and rail links to Ha Long Bay and Ninh Binh.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q1858',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Hanoi',
                'tourist_type' => ['Cultural tourism', 'Culinary tourism', 'Urban exploration', 'Historical tourism'],
                'attractions'  => [
                    ['name' => 'Old Quarter', 'wikidata' => 'https://www.wikidata.org/wiki/Q6764555'],
                    ['name' => 'Hoan Kiem Lake', 'wikidata' => 'https://www.wikidata.org/wiki/Q1151254'],
                    ['name' => 'Temple of Literature', 'wikidata' => 'https://www.wikidata.org/wiki/Q1202019'],
                    ['name' => 'French Quarter', 'wikidata' => 'https://www.wikidata.org/wiki/Q1134529'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Hanoi to Ha Long Bay & Ninh Binh Northern Triangle Journey',
                'description'  => 'Northern Vietnam\'s primary travel circuit linking the urban cultural heritage of Hanoi with the maritime limestone karsts of Ha Long Bay and the river valleys of Ninh Binh.',
                'tourist_type' => ['First-time visitors', 'Multi-day travelers', 'Cultural explorers'],
                'stops'        => [
                    ['name' => 'Hanoi', 'url' => '/destinations/hanoi-travel-guide/'],
                    ['name' => 'Ha Long Bay & Lan Ha Bay', 'url' => '/destinations/ha-long-bay-travel-guide/'],
                    ['name' => 'Ninh Binh (Trang An & Tam Coc)', 'url' => '/destinations/ninh-binh-travel-guide/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Hanoi to Ha Long Bay & Ninh Binh Route',
                'method' => 'Expressway & Limousine Transit',
            ],
            'journey_links' => [
                [
                    'name'    => 'Ha Long Bay & Lan Ha Bay',
                    'url'     => '/destinations/ha-long-bay-travel-guide/',
                    'transit' => '2.5 hrs via Expressway',
                    'badge'   => 'Limestone Karst Cruise',
                    'desc'    => 'Overnight bay cruises, sea kayaking among limestone islands, and sheltered coves.',
                ],
                [
                    'name'    => 'Ninh Binh (Trang An & Tam Coc)',
                    'url'     => '/destinations/ninh-binh-travel-guide/',
                    'transit' => '1.5 hrs via Train or Van',
                    'badge'   => 'Terrestrial Karst Valley',
                    'desc'    => 'Paddleboat river grottoes, Bich Dong pagoda, and cycling through tranquil rice paddies.',
                ],
                [
                    'name'    => 'Sa Pa & Tonkinese Alps',
                    'url'     => '/destinations/sapa-travel-guide/',
                    'transit' => '5.5 hrs via Express Highway',
                    'badge'   => 'Highland Rice Terraces',
                    'desc'    => 'Fansipan cable car views, highland ethnic villages, and valley trekking.',
                ],
            ],
        ],

        'ha_long_bay' => [
            'id'                 => 'ha_long_bay',
            'name'               => 'Gulf of Tonkin Karst Archipelago',
            'hub'                => 'Ha Long Bay',
            'hub_url'            => '/destinations/ha-long-bay-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Quang Ninh',
                'geo'          => ['latitude' => 20.9101, 'longitude' => 107.1839],
                'name'         => 'Ha Long Bay & Lan Ha Bay',
                'description'  => 'UNESCO World Heritage limestone seascape comprising 1,969 karst islets, sheltered lagoons, floating aquaculture villages, and navigable emerald channels.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q190128',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/H%E1%BA%A1_Long_Bay',
                'tourist_type' => ['Marine cruise tourism', 'Nature & landscapes', 'Sea kayaking', 'UNESCO heritage'],
                'attractions'  => [
                    ['name' => 'Ha Long Bay', 'wikidata' => 'https://www.wikidata.org/wiki/Q190128'],
                    ['name' => 'Lan Ha Bay', 'wikidata' => 'https://www.wikidata.org/wiki/Q97162236'],
                    ['name' => 'Cat Ba Island', 'wikidata' => 'https://www.wikidata.org/wiki/Q993402'],
                    ['name' => 'Bai Tu Long Bay', 'wikidata' => 'https://www.wikidata.org/wiki/Q10742189'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Ha Long Bay to Ninh Binh & Hanoi Maritime Circuit',
                'description'  => 'Direct connection bridging maritime limestone towers with terrestrial paddleboat valleys and capital culture without backtracking.',
                'tourist_type' => ['Nature lovers', 'Cruise travelers', 'Scenic photographers'],
                'stops'        => [
                    ['name' => 'Ha Long Bay', 'url' => '/destinations/ha-long-bay-travel-guide/'],
                    ['name' => 'Ninh Binh', 'url' => '/destinations/ninh-binh-travel-guide/'],
                    ['name' => 'Hanoi', 'url' => '/destinations/hanoi-travel-guide/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Ha Long Bay to Ninh Binh & Hanoi Route',
                'method' => 'Direct Coastal Highway & Cruise Transfer',
            ],
            'journey_links' => [
                [
                    'name'    => 'Ninh Binh Countryside',
                    'url'     => '/destinations/ninh-binh-travel-guide/',
                    'transit' => '3 hrs direct highway transfer',
                    'badge'   => 'Terrestrial Karsts',
                    'desc'    => 'Connect maritime limestone towers with terrestrial paddleboat grottoes without returning to Hanoi.',
                ],
                [
                    'name'    => 'Hanoi Capital & Old Quarter',
                    'url'     => '/destinations/hanoi-travel-guide/',
                    'transit' => '2.5 hrs via Expressway',
                    'badge'   => 'Capital Cultural Hub',
                    'desc'    => 'Return to the capital for street-food recovery, night markets, and onward air connections.',
                ],
                [
                    'name'    => 'Cat Ba Island & National Park',
                    'url'     => '/destinations/cat-ba-travel-guide/',
                    'transit' => '1 hr ferry from bay port',
                    'badge'   => 'Island Adventure',
                    'desc'    => 'Hiking coastal rainforest trails, rock climbing limestone crags, and Cat Co cliff sunsets.',
                ],
                [
                    'name'    => 'Bai Tu Long Bay',
                    'url'     => '/destinations/bai-tu-long-bay-guide/',
                    'transit' => '1.5 hrs cruise transfer',
                    'badge'   => 'Quieter Bay',
                    'desc'    => 'Uncrowded limestone channels, Thien Canh Son cave, and calm kayaking routes.',
                ],
            ],
        ],

        'ninh_binh' => [
            'id'                 => 'ninh_binh',
            'name'               => 'Ninh Binh Karst Countryside',
            'hub'                => 'Ninh Binh',
            'hub_url'            => '/destinations/ninh-binh-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Ninh Binh',
                'geo'          => ['latitude' => 20.2506, 'longitude' => 105.9745],
                'name'         => 'Ninh Binh (Trang An & Tam Coc)',
                'description'  => 'Known as "Ha Long Bay on land," Ninh Binh pairs sheer limestone karst towers rising from rice paddies with UNESCO river grottoes and 10th-century dynastic temples.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q36900',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Ninh_B%C3%ACnh_province',
                'tourist_type' => ['Ecotourism', 'Rural exploration', 'UNESCO landscape', 'Cycling tourism'],
                'attractions'  => [
                    ['name' => 'Trang An Landscape Complex', 'wikidata' => 'https://www.wikidata.org/wiki/Q10810559'],
                    ['name' => 'Tam Coc', 'wikidata' => 'https://www.wikidata.org/wiki/Q1406000'],
                    ['name' => 'Mua Caves Viewpoint', 'wikidata' => 'https://www.wikidata.org/wiki/Q65172044'],
                    ['name' => 'Bich Dong Pagoda', 'wikidata' => 'https://www.wikidata.org/wiki/Q10748377'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Ninh Binh to Ha Long Bay & Central Vietnam Gateway',
                'description'  => 'A versatile journey linking pastoral river valleys directly with Gulf of Tonkin cruises or overnight trains south toward Phong Nha and Hue.',
                'tourist_type' => ['Slow travelers', 'Adventure seekers', 'Photographers'],
                'stops'        => [
                    ['name' => 'Ninh Binh', 'url' => '/destinations/ninh-binh-travel-guide/'],
                    ['name' => 'Ha Long Bay', 'url' => '/destinations/ha-long-bay-travel-guide/'],
                    ['name' => 'Phong Nha Caves', 'url' => '/destinations/phong-nha-travel-guide/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Ninh Binh Onward Journey',
                'method' => 'Highway Express & Reunification Express Rail',
            ],
            'journey_links' => [
                [
                    'name'    => 'Ha Long Bay Overnight Cruise',
                    'url'     => '/destinations/ha-long-bay-travel-guide/',
                    'transit' => '3 hrs via Highway 10',
                    'badge'   => 'Marine Karsts',
                    'desc'    => 'Direct highway transfer from rice valleys to overnight bay cruises.',
                ],
                [
                    'name'    => 'Phong Nha Cave Kingdom',
                    'url'     => '/destinations/phong-nha-travel-guide/',
                    'transit' => '7 hrs via Sleeper Train',
                    'badge'   => 'Cave Exploration',
                    'desc'    => 'Transition south toward Phong Nha-Ke Bang\'s vast subterranean river and karst cave systems.',
                ],
                [
                    'name'    => 'Hanoi Old Quarter',
                    'url'     => '/destinations/hanoi-travel-guide/',
                    'transit' => '1.5 hrs via Limousine/Train',
                    'badge'   => 'Capital Hub',
                    'desc'    => 'Fast return to Hanoi for international flight departures or northern mountain routes.',
                ],
                [
                    'name'    => 'Pu Luong Nature Reserve',
                    'url'     => '/destinations/pu-luong-travel-guide/',
                    'transit' => '3 hrs via scenic highway',
                    'badge'   => 'Terraced Eco Valley',
                    'desc'    => 'Quiet terraced rice valleys, stilt-house lodges, and bamboo waterwheels.',
                ],
            ],
        ],

        'central_heritage' => [
            'id'                 => 'central_heritage',
            'name'               => 'Central Heritage Coast',
            'hub'                => 'Da Nang',
            'hub_url'            => '/destinations/da-nang-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Da Nang City & Hue City',
                'geo'          => ['latitude' => 15.8801, 'longitude' => 108.338],
                'name'         => 'Da Nang, Hoi An & Hue',
                'description'  => 'Central Vietnam\'s cultural and coastal heartland, spanning the royal palaces of Hue, the lantern-lit UNESCO trading lanes of Hoi An, and the beaches and Marble Mountains of Da Nang.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q25282',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Da_Nang',
                'tourist_type' => ['Heritage tourism', 'Beach resort travel', 'Culinary exploration', 'Cultural travel'],
                'attractions'  => [
                    ['name' => 'Hoi An Ancient Town', 'wikidata' => 'https://www.wikidata.org/wiki/Q5965459'],
                    ['name' => 'Imperial City of Hue', 'wikidata' => 'https://www.wikidata.org/wiki/Q10769129'],
                    ['name' => 'My Khe Beach & Marble Mountains', 'wikidata' => 'https://www.wikidata.org/wiki/Q6755207'],
                    ['name' => 'Hai Van Pass', 'wikidata' => 'https://www.wikidata.org/wiki/Q1477078'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Da Nang, Hoi An & Hue Central Coast Route',
                'description'  => 'A scenic coastal and imperial cultural journey traversing the Hai Van Pass, UNESCO ancient merchant quarter of Hoi An, and royal Nguyen dynasty monuments in Hue.',
                'tourist_type' => ['Heritage travelers', 'Scenic road trippers', 'Food & culture enthusiasts'],
                'stops'        => [
                    ['name' => 'Da Nang Coastal Gateway', 'url' => '/destinations/da-nang-travel-guide/'],
                    ['name' => 'Hoi An Ancient Town', 'url' => '/destinations/hoi-an-ancient-town-guide/'],
                    ['name' => 'Hue Imperial City', 'url' => '/destinations/hue-imperial-city-guide/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Da Nang, Hoi An & Hue',
                'method' => 'Coastal Scenic Highway & Hai Van Pass Route',
            ],
            'journey_links' => [
                [
                    'name'    => 'Hoi An Ancient Town',
                    'url'     => '/destinations/hoi-an-ancient-town-guide/',
                    'transit' => '45 mins via Coastal Road',
                    'badge'   => 'UNESCO Living Heritage',
                    'desc'    => 'Yellow-ochre alleyways, night lantern riverboats, custom tailoring, and riverside dining.',
                ],
                [
                    'name'    => 'Hue Imperial Citadel & Tombs',
                    'url'     => '/destinations/hue-imperial-city-guide/',
                    'transit' => '2 hrs via Hai Van Tunnel (2.5–3 hrs over Pass)',
                    'badge'   => 'Imperial Dynasty',
                    'desc'    => 'Nguyen dynasty royal palaces, ornate emperor tombs, and Perfume River dragon boat rides.',
                ],
                [
                    'name'    => 'Da Nang City & My Khe Beach',
                    'url'     => '/destinations/da-nang-travel-guide/',
                    'transit' => '45 mins from Hoi An / 2 hrs from Hue',
                    'badge'   => 'Coastal Gateway',
                    'desc'    => 'Modern international airport, Marble Mountains, Ba Na Hills, and fresh seafood dining.',
                ],
                [
                    'name'    => 'Cham Islands Marine Biosphere',
                    'url'     => '/destinations/cham-islands-travel-guide/',
                    'transit' => '30 min speedboat from Cua Dai',
                    'badge'   => 'Marine Reserve',
                    'desc'    => 'Coral reef snorkeling, quiet sandy coves, and fresh island seafood on an offshore day trip.',
                ],
                [
                    'name'    => 'Phong Nha Caves & Karsts',
                    'url'     => '/destinations/phong-nha-travel-guide/',
                    'transit' => '4 hrs north of Hue via Rail/Bus',
                    'badge'   => 'Cave National Park',
                    'desc'    => 'River caves, Paradise Cave boardwalks, and guided jungle caving routes.',
                ],
            ],
        ],

        'southern_delta' => [
            'id'                 => 'southern_delta',
            'name'               => 'Southern Riverine & Heritage Route',
            'hub'                => 'Ho Chi Minh City',
            'hub_url'            => '/destinations/ho-chi-minh-city-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Ho Chi Minh City & Mekong Delta',
                'geo'          => ['latitude' => 10.8231, 'longitude' => 106.6297],
                'name'         => 'Ho Chi Minh City & Mekong Delta',
                'description'  => 'Vietnam\'s largest commercial metropolis, home to French colonial landmarks, dense street-food districts, wartime museums, and direct expressway routes into the Mekong Delta.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q1854',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Ho_Chi_Minh_City',
                'tourist_type' => ['Urban exploration', 'Culinary tourism', 'Historical tourism', 'Riverine ecotourism'],
                'attractions'  => [
                    ['name' => 'War Remnants Museum', 'wikidata' => 'https://www.wikidata.org/wiki/Q703871'],
                    ['name' => 'Cu Chi Tunnels', 'wikidata' => 'https://www.wikidata.org/wiki/Q192721'],
                    ['name' => 'Mekong Delta Waterways', 'wikidata' => 'https://www.wikidata.org/wiki/Q1052867'],
                    ['name' => 'Ben Thanh Market', 'wikidata' => 'https://www.wikidata.org/wiki/Q3232879'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Ho Chi Minh City to Mekong Delta & Cu Chi Southern Journey',
                'description'  => 'A southern Vietnam route connecting the energy of Saigon with the historical Cu Chi tunnel networks and the tranquil sampan waterways of the Mekong Delta.',
                'tourist_type' => ['Independent travelers', 'Culture & history seekers', 'River explorers'],
                'stops'        => [
                    ['name' => 'Ho Chi Minh City', 'url' => '/destinations/ho-chi-minh-city-travel-guide/'],
                    ['name' => 'Mekong Delta', 'url' => '/destinations/mekong-delta-travel-guide/'],
                    ['name' => 'Cu Chi Historic Tunnels', 'url' => '/destinations/best-day-trips-from-ho-chi-minh-city/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Ho Chi Minh City to Mekong Delta & Cu Chi Journey',
                'method' => 'Expressway, Speedboat & River Sampan',
            ],
            'journey_links' => [
                [
                    'name'    => 'Mekong Delta River Life',
                    'url'     => '/destinations/mekong-delta-travel-guide/',
                    'transit' => '2 hrs via Expressway',
                    'badge'   => 'Waterway Ecology',
                    'desc'    => 'Sampan rides under nipa palms, Cai Rang floating market, and rural orchard homestays.',
                ],
                [
                    'name'    => 'Cu Chi Historic Tunnels',
                    'url'     => '/destinations/best-day-trips-from-ho-chi-minh-city/',
                    'transit' => '1.5 hrs via Speedboat/Car',
                    'badge'   => 'Living History',
                    'desc'    => 'Walk through the legendary underground resistance complex and historic forest trails.',
                ],
                [
                    'name'    => 'Phu Quoc Tropical Island',
                    'url'     => '/destinations/phu-quoc-travel-guide/',
                    'transit' => '55 min flight from SGN',
                    'badge'   => 'Island Beaches',
                    'desc'    => 'Sandy beaches, coastal resorts, night market seafood, and a 30-day direct-flight visa exemption.',
                ],
                [
                    'name'    => 'Ho Chi Minh City Gateway',
                    'url'     => '/destinations/ho-chi-minh-city-travel-guide/',
                    'transit' => 'Return overland transfer',
                    'badge'   => 'Southern Hub',
                    'desc'    => 'Return from the delta to Saigon for rooftop dining, heritage museums, and night markets.',
                ],
            ],
        ],

        'northern_highlands' => [
            'id'                 => 'northern_highlands',
            'name'               => 'Northern Highlands Frontier',
            'hub'                => 'Sa Pa & Ha Giang',
            'hub_url'            => '/destinations/sapa-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Lao Cai & Tuyen Quang (formerly Ha Giang)',
                'geo'          => ['latitude' => 22.3364, 'longitude' => 103.8438],
                'name'         => 'Sa Pa & Northern Highlands',
                'description'  => 'Vietnam\'s northern mountain frontier linking Fansipan summit (3,143m), terraced rice valleys, highland ethnic markets, and the 350 km Ha Giang karst loop.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q1000140',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Sa_Pa',
                'tourist_type' => ['Mountain trekking', 'Adventure travel', 'Ethnic cultural immersion', 'Landscape photography'],
                'attractions'  => [
                    ['name' => 'Fansipan Summit', 'wikidata' => 'https://www.wikidata.org/wiki/Q123782'],
                    ['name' => 'Ma Pi Leng Pass', 'wikidata' => 'https://www.wikidata.org/wiki/Q6949928'],
                    ['name' => 'Mu Cang Chai Terraces', 'wikidata' => 'https://www.wikidata.org/wiki/Q10796264'],
                    ['name' => 'Dong Van Karst Plateau', 'wikidata' => 'https://www.wikidata.org/wiki/Q10744325'],
                    ['name' => 'Pu Luong Nature Reserve', 'wikidata' => 'https://www.wikidata.org/wiki/Q7257210'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Northern Highlands & Frontier Loop Circuit',
                'description'  => 'An overland mountain expedition through high alpine passes, terraced amphitheaters, and remote ethnic markets across Sa Pa, Ha Giang, and Mu Cang Chai.',
                'tourist_type' => ['Trekking enthusiasts', 'Motorcycle route riders', 'Overland rural travelers'],
                'stops'        => [
                    ['name' => 'Sa Pa', 'url' => '/destinations/sapa-travel-guide/'],
                    ['name' => 'Ha Giang Loop', 'url' => '/destinations/ha-giang-loop-planning-guide/'],
                    ['name' => 'Mu Cang Chai', 'url' => '/destinations/mu-cang-chai-travel-guide/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Northern Highlands & Mountain Terraces',
                'method' => 'Mountain Pass Highways & Guided Overland Transfer',
            ],
            'journey_links' => [
                [
                    'name'    => 'Ha Giang Extreme Loop',
                    'url'     => '/destinations/ha-giang-loop-planning-guide/',
                    'transit' => '6 hrs via QL279 Mountain Road',
                    'badge'   => 'Mountain Loop',
                    'desc'    => 'Ride through Ma Pi Leng pass, Dong Van Karst Plateau, and rugged ethnic frontiers.',
                ],
                [
                    'name'    => 'Mu Cang Chai Terraced Valleys',
                    'url'     => '/destinations/mu-cang-chai-travel-guide/',
                    'transit' => '3.5 hrs via O Quy Ho Pass',
                    'badge'   => 'Rice Amphitheaters',
                    'desc'    => 'Explore Mu Cang Chai\'s stepped autumn rice terraces along Khau Pha Pass and highland homestays.',
                ],
                [
                    'name'    => 'Pu Luong Nature Reserve',
                    'url'     => '/destinations/pu-luong-travel-guide/',
                    'transit' => '4–4.5 hrs southwest of Hanoi via Mai Chau',
                    'badge'   => 'Eco Valley Retreat',
                    'desc'    => 'Tranquil waterwheels, terraced limestone valleys, and traditional Thai stilt house homestays.',
                ],
                [
                    'name'    => 'Sa Pa Alpine Town',
                    'url'     => '/destinations/sapa-travel-guide/',
                    'transit' => '5.5 hrs from Hanoi',
                    'badge'   => 'Alpine Trekking',
                    'desc'    => 'Summit Fansipan peak via cable car or trek through Muong Hoa valley ethnic villages.',
                ],
                [
                    'name'    => 'Hanoi Capital Base',
                    'url'     => '/destinations/hanoi-travel-guide/',
                    'transit' => '5.5 hrs via Expressway/Train',
                    'badge'   => 'Recovery Hub',
                    'desc'    => 'Return to Hanoi for warm baths, foot massages, and Old Quarter street-food comfort.',
                ],
            ],
        ],

        'coastal_islands' => [
            'id'                 => 'coastal_islands',
            'name'               => 'Coastal & Island Destinations',
            'hub'                => 'Phu Quoc & Con Dao',
            'hub_url'            => '/destinations/phu-quoc-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'An Giang (Phu Quoc, formerly Kien Giang), Ho Chi Minh City (Con Dao, formerly Ba Ria - Vung Tau), Khanh Hoa (Nha Trang), Gia Lai (Quy Nhon, formerly Binh Dinh) & Quang Ngai (Ly Son)',
                'geo'          => ['latitude' => 10.2899, 'longitude' => 103.984],
                'name'         => 'Phu Quoc, Con Dao & Central Coast',
                'description'  => 'Vietnam\'s offshore islands and south-central coastal bays, pairing sandy shorelines with protected coral reefs, marine national parks, and seasonal dry-weather swimming windows.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q146695',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Ph%C3%BA_Qu%E1%BB%91c',
                'tourist_type' => ['Beach resort tourism', 'Marine biodiversity', 'Relaxation', 'Scuba diving'],
                'attractions'  => [
                    ['name' => 'Phu Quoc National Park', 'wikidata' => 'https://www.wikidata.org/wiki/Q1749599'],
                    ['name' => 'Con Dao Marine Park', 'wikidata' => 'https://www.wikidata.org/wiki/Q1258339'],
                    ['name' => 'Quy Nhon Coast', 'wikidata' => 'https://www.wikidata.org/wiki/Q36081'],
                    ['name' => 'Ly Son Island', 'wikidata' => 'https://www.wikidata.org/wiki/Q1320095'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Vietnam Coastal & Island Route',
                'description'  => 'A coastal route linking quiet bays in Quy Nhon with the beaches and marine national parks of Phu Quoc and Con Dao.',
                'tourist_type' => ['Beach lovers', 'Couples', 'Marine life enthusiasts'],
                'stops'        => [
                    ['name' => 'Phu Quoc Island', 'url' => '/destinations/phu-quoc-travel-guide/'],
                    ['name' => 'Con Dao Archipelago', 'url' => '/destinations/con-dao-travel-guide/'],
                    ['name' => 'Quy Nhon Coast', 'url' => '/destinations/quy-nhon-travel-guide/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Island & Coastal Routes',
                'method' => 'Coastal Domestic Flights & Speed Ferry Transfers',
            ],
            'journey_links' => [
                [
                    'name'    => 'Phu Quoc Island',
                    'url'     => '/destinations/phu-quoc-travel-guide/',
                    'transit' => '55 min flight from SGN',
                    'badge'   => 'Island Beaches',
                    'desc'    => 'Sandy beaches, coastal resorts, night market seafood, and a 30-day direct-flight visa exemption.',
                ],
                [
                    'name'    => 'Con Dao Archipelago',
                    'url'     => '/destinations/con-dao-travel-guide/',
                    'transit' => 'Flight via SGN or Tran De ferry (Can Tho)',
                    'badge'   => 'National Park',
                    'desc'    => 'Protected marine national park, seasonal sea turtle nesting beaches, and quiet bays.',
                ],
                [
                    'name'    => 'Quy Nhon Coast',
                    'url'     => '/destinations/quy-nhon-travel-guide/',
                    'transit' => '1 hr flight or coastal train',
                    'badge'   => 'Quieter Coast',
                    'desc'    => 'Uncrowded sandy bays, seaside fishing villages, and Cham cliff towers.',
                ],
                [
                    'name'    => 'Ly Son Volcanic Island',
                    'url'     => '/destinations/ly-son-travel-guide/',
                    'transit' => '35 min speedboat from Sa Ky Port',
                    'badge'   => 'Volcanic Island',
                    'desc'    => 'Extinct volcanic craters, garlic fields, turquoise crater seas, and Hang Pagoda sea cliff.',
                ],
                [
                    'name'    => 'Ho Chi Minh City Gateway',
                    'url'     => '/destinations/ho-chi-minh-city-travel-guide/',
                    'transit' => '55 min flight',
                    'badge'   => 'Southern Hub',
                    'desc'    => 'Short hopper flight back to Saigon for rooftop dining, shopping, and international departures.',
                ],
            ],
        ],

        'central_highlands' => [
            'id'                 => 'central_highlands',
            'name'               => 'Central Highlands & Pine Plateaus',
            'hub'                => 'Da Lat & Buon Ma Thuot',
            'hub_url'            => '/destinations/da-lat-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Lam Dong, Dak Lak, Gia Lai & Quang Ngai (formerly Kon Tum)',
                'geo'          => ['latitude' => 11.9404, 'longitude' => 108.4583],
                'name'         => 'Da Lat & Central Highlands',
                'description'  => 'Vietnam\'s cool-climate coffee country, linking French alpine villas in Da Lat with Buon Ma Thuot\'s volcanic basalt plantations, Kon Tum\'s indigenous communal houses, and the pine forests of Mang Den.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q1140648',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Central_Highlands_(Vietnam)',
                'tourist_type' => ['Highland agriculture & coffee tourism', 'Cool-climate alpine retreats', 'Indigenous ethnic culture & longhouses', 'Waterfalls & adventure trekking'],
                'attractions'  => [
                    ['name' => 'Da Lat French Villas & Tuyen Lam Lake', 'wikidata' => 'https://www.wikidata.org/wiki/Q10772031'],
                    ['name' => 'Mang Den Pine Plateau & Pa Sy Waterfall', 'wikidata' => 'https://www.wikidata.org/wiki/Q10796319'],
                    ['name' => 'Buon Ma Thuot Coffee Plantations & Dray Nur Falls', 'wikidata' => 'https://www.wikidata.org/wiki/Q33469'],
                    ['name' => 'Kon Tum Wooden Church & Bahnar Communal Rong Houses', 'wikidata' => 'https://www.wikidata.org/wiki/Q10800901'],
                    ['name' => 'Bao Loc Tea & Coffee Hills', 'wikidata' => 'https://www.wikidata.org/wiki/Q35620'],
                    ['name' => 'Pleiku Sea Lake (Bien Ho)', 'wikidata' => 'https://www.wikidata.org/wiki/Q10772001'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Da Lat to Buon Ma Thuot & Mang Den Central Highlands Overland Journey',
                'description'  => 'An overland traverse through Vietnam\'s cool-climate coffee country, linking French alpine villas in Da Lat with Buon Ma Thuot\'s volcanic basalt plantations, Kon Tum\'s communal houses, and the pine forests of Mang Den.',
                'tourist_type' => ['Independent road trippers', 'Coffee enthusiasts', 'Nature & ecotourism travelers'],
                'stops'        => [
                    ['name' => 'Da Lat Alpine Retreat', 'url' => '/destinations/da-lat-travel-guide/'],
                    ['name' => 'Buon Ma Thuot Coffee Heart', 'url' => '/destinations/where-to-stay-in-buon-ma-thuot/'],
                    ['name' => 'Pleiku & Bien Ho Crater Lake', 'url' => '/destinations/where-to-stay-in-pleiku/'],
                    ['name' => 'Kon Tum & Mang Den Pine Plateau', 'url' => '/destinations/mang-den-travel-guide/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Central Highlands Overland Route (Da Lat -> Buon Ma Thuot -> Kon Tum -> Mang Den)',
                'method' => 'Highland Highway QL20/QL27/QL14 & Scenic Mountain Passes',
            ],
            'journey_links' => [
                [
                    'name'    => 'Mang Den Pine Plateau',
                    'url'     => '/destinations/mang-den-travel-guide/',
                    'transit' => '2.5 hrs northeast of Pleiku via QL14 & QL24',
                    'badge'   => 'Pine Plateau',
                    'desc'    => 'Cool-climate pine forests, local waterfalls, and quiet mountain stays.',
                ],
                [
                    'name'    => 'Buon Ma Thuot Coffee Capital',
                    'url'     => '/destinations/where-to-stay-in-buon-ma-thuot/',
                    'transit' => '5 hrs via QL27 mountain road',
                    'badge'   => 'Coffee Capital',
                    'desc'    => 'Volcanic basalt soil, shade-grown robusta plantations, world coffee museum, and Dray Nur waterfalls.',
                ],
                [
                    'name'    => 'Kon Tum & Wooden Church',
                    'url'     => '/destinations/where-to-stay-in-kon-tum/',
                    'transit' => '1 hr north of Pleiku via QL14',
                    'badge'   => 'Indigenous Heritage',
                    'desc'    => 'Century-old wooden Romanesque cathedral, Bahnar communal Rong houses, and peaceful Dak Bla river.',
                ],
                [
                    'name'    => 'Nha Trang Coastal Descent',
                    'url'     => '/destinations/nha-trang-travel-guide/',
                    'transit' => '3.5 hrs via Khanh Le Pass',
                    'badge'   => 'Mountain-to-Sea',
                    'desc'    => 'Descend scenic mountain hairpins from 1,500m pine forests to turquoise coastal beaches in Nha Trang.',
                ],
                [
                    'name'    => 'Ho Chi Minh City Gateway',
                    'url'     => '/destinations/ho-chi-minh-city-travel-guide/',
                    'transit' => '6 hrs via expressway & QL20 / 50 min flight',
                    'badge'   => 'Metropolis Hub',
                    'desc'    => 'Overland bus or quick domestic flight back to Saigon for urban dining and international connections.',
                ],
            ],
        ],

        'phong_nha_caves' => [
            'id'                 => 'phong_nha_caves',
            'name'               => 'Phong Nha & Quang Tri Cave Kingdom (formerly Quang Binh)',
            'hub'                => 'Phong Nha (Son Trach) & Dong Hoi',
            'hub_url'            => '/destinations/phong-nha-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Quang Tri Province (formerly Quang Binh)',
                'geo'          => ['latitude' => 17.5906, 'longitude' => 106.2831],
                'name'         => 'Phong Nha-Ke Bang & Quang Tri (formerly Quang Binh)',
                'description'  => 'An expedition circuit exploring karst formations, subterranean river grottos, primary tropical rainforests, and spelunking in UNESCO-listed Phong Nha-Ke Bang.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q23513',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Phong_Nha-K%E1%BA%BB_B%C3%A0ng_National_Park',
                'tourist_type' => ['Spelunking & cave exploration', 'Subterranean river kayaking', 'UNESCO World Heritage nature', 'Jungle trekking & expedition travel'],
                'attractions'  => [
                    ['name' => 'Hang Son Doong (World\'s Largest Cave)', 'wikidata' => 'https://www.wikidata.org/wiki/Q44889'],
                    ['name' => 'Paradise Cave (Thien Duong)', 'wikidata' => 'https://www.wikidata.org/wiki/Q43171'],
                    ['name' => 'Phong Nha Wet Cave & Underground River', 'wikidata' => 'https://www.wikidata.org/wiki/Q3395915'],
                    ['name' => 'Dark Cave (Hang Toi) & Chay River', 'wikidata' => 'https://www.wikidata.org/wiki/Q23513'],
                    ['name' => 'Hang En Cave', 'wikidata' => 'https://www.wikidata.org/wiki/Q22278419'],
                    ['name' => 'Dong Hoi Coastal Gateway & Nhat Le Beach', 'wikidata' => 'https://www.wikidata.org/wiki/Q1877'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Quang Tri (formerly Quang Binh) Subterranean Cave Kingdom & Annamite Jungle Circuit',
                'description'  => 'An expedition circuit exploring karst formations, subterranean river grottos, primary tropical rainforests, and spelunking in UNESCO-listed Phong Nha-Ke Bang.',
                'tourist_type' => ['Active adventurers', 'Spelunkers & trekkers', 'Ecotourists & photographers'],
                'stops'        => [
                    ['name' => 'Dong Hoi Rail & Airport Gateway', 'url' => '/destinations/where-to-stay-in-dong-hoi/'],
                    ['name' => 'Phong Nha Village & Wet Cave', 'url' => '/destinations/phong-nha-travel-guide/'],
                    ['name' => 'Paradise Cave Karst Plateau', 'url' => '/destinations/phong-nha-travel-guide/'],
                    ['name' => 'Tu Lan & Jungle Expedition Base', 'url' => '/plan/phong-nha-cave-treks/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Phong Nha & Quang Tri (formerly Quang Binh) Cave Expeditions',
                'method' => 'Subterranean Boat, Jungle Trekking & Local Transfer Shuttle',
            ],
            'journey_links' => [
                [
                    'name'    => 'Paradise Cave & Dark Cave',
                    'url'     => '/destinations/phong-nha-travel-guide/',
                    'transit' => '30 mins via National Park Loop Road',
                    'badge'   => 'National Park',
                    'desc'    => 'Walk the 1 km illuminated boardwalk in Paradise Cave, then zipline and kayak at Dark Cave.',
                ],
                [
                    'name'    => 'Dong Hoi Coastal Gateway',
                    'url'     => '/destinations/where-to-stay-in-dong-hoi/',
                    'transit' => '45 mins via transfer van / taxi',
                    'badge'   => 'Coastal Rail Base',
                    'desc'    => 'Comfortable beachside hotels on Nhat Le beach, local seafood, domestic airport flights, and railway connections.',
                ],
                [
                    'name'    => 'Hue Imperial Citadel (Southward)',
                    'url'     => '/destinations/hue-imperial-city-guide/',
                    'transit' => '3.5 hrs via Reunification Express Train',
                    'badge'   => 'Imperial Heritage',
                    'desc'    => 'Ride the railway south through the DMZ to the royal Nguyen dynasty palaces and tombs in Hue.',
                ],
                [
                    'name'    => 'Ninh Binh Terrestrial Karsts (Northward)',
                    'url'     => '/destinations/ninh-binh-travel-guide/',
                    'transit' => '7 hrs via Overnight Sleeper Train',
                    'badge'   => 'Terrestrial Karsts',
                    'desc'    => 'Board the night train north toward the peaceful paddleboat limestone valleys and rice fields of Tam Coc.',
                ],
            ],
        ],

        'mekong_delta' => [
            'id'                 => 'mekong_delta',
            'name'               => 'Mekong Delta Riverine Network',
            'hub'                => 'Can Tho & Chau Doc',
            'hub_url'            => '/destinations/mekong-delta-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Can Tho City, Vinh Long (formerly Ben Tre), An Giang (incl. former Kien Giang) & Ca Mau',
                'geo'          => ['latitude' => 10.0452, 'longitude' => 105.7469],
                'name'         => 'Mekong Delta Riverways',
                'description'  => 'A waterway route across the delta, navigating morning wholesale markets, mangrove boat passages, traditional fruit orchards, and cross-border river routes into Cambodia.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q1052867',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Mekong_Delta',
                'tourist_type' => ['Riverine ecotourism', 'Floating market culture', 'Fruit orchard homestays', 'Mangrove biosphere exploration', 'Cross-border river transit'],
                'attractions'  => [
                    ['name' => 'Cai Rang Floating Market', 'wikidata' => 'https://www.wikidata.org/wiki/Q10748803'],
                    ['name' => 'Tra Su Cajuput Melaleuca Forest', 'wikidata' => 'https://www.wikidata.org/wiki/Q16480259'],
                    ['name' => 'Ben Tre Coconut Waterways', 'wikidata' => 'https://www.wikidata.org/wiki/Q33366'],
                    ['name' => 'Sam Mountain & Chau Doc Border Temples', 'wikidata' => 'https://www.wikidata.org/wiki/Q373214'],
                    ['name' => 'Mui Ca Mau Biosphere (Southernmost Tip)', 'wikidata' => 'https://www.wikidata.org/wiki/Q125333'],
                    ['name' => 'Ha Tien Coastal Frontier', 'wikidata' => 'https://www.wikidata.org/wiki/Q800154'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Can Tho to Chau Doc, Ben Tre & Ca Mau Mekong Riverine Circuit',
                'description'  => 'A waterway route across the delta, navigating morning wholesale markets, mangrove boat passages, traditional fruit orchards, and cross-border river routes into Cambodia.',
                'tourist_type' => ['Cultural explorers', 'Slow travelers', 'Culinary & riverine adventurers'],
                'stops'        => [
                    ['name' => 'Can Tho & Cai Rang Floating Market', 'url' => '/destinations/where-to-stay-in-can-tho/'],
                    ['name' => 'Ben Tre Coconut Country', 'url' => '/destinations/where-to-stay-in-ben-tre/'],
                    ['name' => 'Chau Doc & Tra Su Melaleuca Forest', 'url' => '/destinations/where-to-stay-in-chau-doc/'],
                    ['name' => 'Ha Tien & Rach Gia Coastal Ports', 'url' => '/destinations/where-to-stay-in-ha-tien/'],
                    ['name' => 'Ca Mau Southernmost Mangrove Tip', 'url' => '/destinations/where-to-stay-in-ca-mau/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Navigate Mekong Delta Waterway & Cross-Border Network',
                'method' => 'Wooden Sampan, River Speedboat & Delta Highway Van',
            ],
            'journey_links' => [
                [
                    'name'    => 'Cai Rang Floating Market (Can Tho)',
                    'url'     => '/destinations/mekong-delta-floating-markets-guide/',
                    'transit' => '30 min dawn sampan from Ninh Kieu wharf',
                    'badge'   => 'Floating Market',
                    'desc'    => 'Experience authentic morning trading from wooden riverboats with fresh noodle soup and iced coffee on the water.',
                ],
                [
                    'name'    => 'Chau Doc & Tra Su Forest',
                    'url'     => '/destinations/where-to-stay-in-chau-doc/',
                    'transit' => '3 hrs northwest of Can Tho via QL91',
                    'badge'   => 'Border Waterways',
                    'desc'    => 'Glide along canal passages under emerald melaleuca canopies, visit stilt-house Cham villages.',
                ],
                [
                    'name'    => 'Phu Quoc Island Speed Ferry Connection',
                    'url'     => '/destinations/phu-quoc-travel-guide/',
                    'transit' => '1 hr 15 min speedboat from Ha Tien / 2 hrs 15 min from Rach Gia',
                    'badge'   => 'Island Ferry Link',
                    'desc'    => 'Transition directly from delta riverways to the beaches and seaside resorts of Phu Quoc.',
                ],
                [
                    'name'    => 'Phnom Penh International Riverboat (Cambodia)',
                    'url'     => '/plan/vietnam-to-cambodia-boat-guide/',
                    'transit' => '4.5 hrs daily express boat from Chau Doc',
                    'badge'   => 'International River Crossing',
                    'desc'    => 'River journey up the Mekong River from Chau Doc to Phnom Penh with streamlined river border clearance.',
                ],
                [
                    'name'    => 'Ho Chi Minh City Urban Hub',
                    'url'     => '/destinations/ho-chi-minh-city-travel-guide/',
                    'transit' => '2.5 hrs via Trung Luong - My Thuan Expressway',
                    'badge'   => 'Southern Metropolis',
                    'desc'    => 'Expressway return to Saigon for rooftop dining, heritage museums, and flight departures.',
                ],
            ],
        ],

        'far_north_frontier' => [
            'id'                 => 'far_north_frontier',
            'name'               => 'North-Central & Far North Frontier',
            'hub'                => 'Cao Bang & Ba Be',
            'hub_url'            => '/destinations/cao-bang-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Cao Bang, Thai Nguyen (formerly Bac Kan), Dien Bien, Lao Cai, Phu Tho (formerly Hoa Binh & Vinh Phuc) & Thanh Hoa',
                'geo'          => ['latitude' => 22.6667, 'longitude' => 106.2500],
                'name'         => 'Cao Bang & Far North Frontier',
                'description'  => 'An overland frontier circuit spanning the freshwater lakes of Ba Be, the tiered cascades of Ban Gioc Waterfall on the northern border, and the mountain valleys of Mai Chau and Dien Bien Phu.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q36865',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Cao_B%E1%BA%B1ng_province',
                'tourist_type' => ['Geopark geological exploration', 'Waterfall & freshwater lake ecotourism', 'Frontier motorcycle route touring', 'Ethnic minority homestay immersion', 'Historical battleground tourism'],
                'attractions'  => [
                    ['name' => 'Ban Gioc Waterfall (UNESCO Global Geopark)', 'wikidata' => 'https://www.wikidata.org/wiki/Q983252'],
                    ['name' => 'Ba Be National Park & Freshwater Lake', 'wikidata' => 'https://www.wikidata.org/wiki/Q1968747'],
                    ['name' => 'Nguom Ngao Tiger Cave', 'wikidata' => 'https://www.wikidata.org/wiki/Q10842294'],
                    ['name' => 'Bac Ha Sunday Ethnic Market', 'wikidata' => 'https://www.wikidata.org/wiki/Q4838559'],
                    ['name' => 'Dien Bien Phu Historic Valley', 'wikidata' => 'https://www.wikidata.org/wiki/Q36027'],
                    ['name' => 'Mai Chau Valley & Stilt Villages', 'wikidata' => 'https://www.wikidata.org/wiki/Q6735119'],
                ],
            ],
            'trip_schema' => [
                'name'         => 'Northeast to Northwest Frontier Expedition (Ba Be, Ban Gioc & Dien Bien Phu)',
                'description'  => 'An overland frontier circuit spanning the freshwater lakes of Ba Be, the tiered cascades of Ban Gioc Waterfall on the northern border, and the mountain valleys of Mai Chau and Dien Bien Phu.',
                'tourist_type' => ['Adventure motorcycle riders', 'Off-the-beaten-track travelers', 'Landscape photographers'],
                'stops'        => [
                    ['name' => 'Ba Be National Park', 'url' => '/destinations/ba-be-lake-travel-guide/'],
                    ['name' => 'Cao Bang Geopark & Ban Gioc', 'url' => '/destinations/cao-bang-travel-guide/'],
                    ['name' => 'Bac Ha Highland Market', 'url' => '/destinations/where-to-stay-in-bac-ha/'],
                    ['name' => 'Mai Chau Valley', 'url' => '/destinations/where-to-stay-in-mai-chau/'],
                    ['name' => 'Dien Bien Phu Historical Basin', 'url' => '/destinations/where-to-stay-in-dien-bien-phu/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Northeast & Far North Frontier Circuit',
                'method' => 'Mountain Ridge Highways QL3/QL4A/QL6 & Local Boat Ferries',
            ],
            'journey_links' => [
                [
                    'name'    => 'Ban Gioc Waterfall & Nguom Ngao Cave',
                    'url'     => '/destinations/cao-bang-travel-guide/',
                    'transit' => '2 hrs northeast of Cao Bang city via QL3',
                    'badge'   => 'UNESCO Geopark',
                    'desc'    => 'Southeast Asia\'s largest border waterfall, boat on the Quay Son river, and explore stalactite caverns.',
                ],
                [
                    'name'    => 'Ba Be Lake',
                    'url'     => '/destinations/ba-be-lake-travel-guide/',
                    'transit' => '3.5 hrs southwest of Cao Bang via scenic mountain pass',
                    'badge'   => 'Freshwater Lake',
                    'desc'    => 'Kayak through limestone gorges, stay with Tay families in Pac Ngoi stilt houses, and swim in clear freshwater.',
                ],
                [
                    'name'    => 'Ha Giang Karst Plateau Connection',
                    'url'     => '/destinations/ha-giang-loop-planning-guide/',
                    'transit' => '6 hrs west via Bao Lac & Meo Vac (QL34)',
                    'badge'   => 'Frontier Loop Link',
                    'desc'    => 'Connect the Northeast waterfall loop directly to the dramatic passes of Ma Pi Leng and Dong Van.',
                ],
                [
                    'name'    => 'Mai Chau & Pu Luong Terraces',
                    'url'     => '/destinations/where-to-stay-in-mai-chau/',
                    'transit' => '3.5 hrs southwest of Hanoi via QL6',
                    'badge'   => 'Rural Valley',
                    'desc'    => 'Cycle through White Thai villages, emerald rice paddies, and connect south into Pu Luong Nature Reserve.',
                ],
                [
                    'name'    => 'Hanoi Capital Gateway',
                    'url'     => '/destinations/hanoi-travel-guide/',
                    'transit' => '6–6.5 hrs via QL3 & Thai Nguyen Expressway',
                    'badge'   => 'Northern Hub',
                    'desc'    => 'Return overland to Hanoi for recovery, street-food comforts, and international flight onward connections.',
                ],
            ],
        ],

        'national_circuit' => [
            'id'                 => 'national_circuit',
            'name'               => 'Classic Vietnam Grand Route',
            'hub'                => 'Vietnam',
            'hub_url'            => '/plan/vietnam-travel-guide/',
            'destination_schema' => [
                'addressRegion' => 'Vietnam',
                'geo'          => ['latitude' => 16.0544, 'longitude' => 108.2022],
                'name'         => 'Vietnam',
                'description'  => 'A Southeast Asian destination with 3,200 km of coastline, UNESCO heritage towns, limestone karst bays, and regional street food.',
                'wikidata'     => 'https://www.wikidata.org/wiki/Q881',
                'wikipedia'    => 'https://en.wikipedia.org/wiki/Vietnam',
                'tourist_type' => ['Cultural tourism', 'Nature & adventure', 'Culinary exploration', 'Heritage tourism'],
                'attractions'  => [
                    ['name' => 'Ha Long Bay', 'wikidata' => 'https://www.wikidata.org/wiki/Q190128'],
                    ['name' => 'Hoi An Ancient Town', 'wikidata' => 'https://www.wikidata.org/wiki/Q5965459'],
                    ['name' => 'Trang An Landscape Complex', 'wikidata' => 'https://www.wikidata.org/wiki/Q10810559'],
                    ['name' => 'Imperial City of Hue', 'wikidata' => 'https://www.wikidata.org/wiki/Q10769129'],
                ],
                'containedInPlace' => [
                    '@type'  => 'Place',
                    'name'   => 'Southeast Asia',
                    'sameAs' => 'https://www.wikidata.org/wiki/Q11708',
                ],
            ],
            'trip_schema' => [
                'name'         => 'Classic North-to-South Vietnam Grand Circuit',
                'description'  => 'The definitive travel route connecting Hanoi, Ha Long Bay, Ninh Binh, Hue, Hoi An, Da Nang, Ho Chi Minh City, and the Mekong Delta.',
                'tourist_type' => ['First-time visitors', 'Multi-week travelers', 'Comprehensive route planners'],
                'stops'        => [
                    ['name' => 'Hanoi', 'url' => '/destinations/hanoi-travel-guide/'],
                    ['name' => 'Ha Long Bay', 'url' => '/destinations/ha-long-bay-travel-guide/'],
                    ['name' => 'Ninh Binh', 'url' => '/destinations/ninh-binh-travel-guide/'],
                    ['name' => 'Hoi An & Da Nang', 'url' => '/destinations/hoi-an-ancient-town-guide/'],
                    ['name' => 'Ho Chi Minh City', 'url' => '/destinations/ho-chi-minh-city-travel-guide/'],
                    ['name' => 'Mekong Delta', 'url' => '/destinations/mekong-delta-travel-guide/'],
                ],
            ],
            'action_schema' => [
                'name'   => 'Explore Classic Vietnam Grand Circuit',
                'method' => 'Express Railway, Domestic Air & Highway',
            ],
            'journey_links' => [
                [
                    'name'    => 'Hanoi & Northern Karsts',
                    'url'     => '/destinations/hanoi-travel-guide/',
                    'transit' => 'Gateway to North',
                    'badge'   => 'Capital & Karsts',
                    'desc'    => 'Begin in Hanoi with Old Quarter food alleys before cruising Ha Long Bay and cycling Ninh Binh.',
                ],
                [
                    'name'    => 'Da Nang, Hoi An & Hue',
                    'url'     => '/destinations/da-nang-travel-guide/',
                    'transit' => '1.2 hr flight from North/South',
                    'badge'   => 'Heritage & Beaches',
                    'desc'    => 'Lantern-lit streets in Hoi An, imperial palaces in Hue, and sandy beaches in Da Nang.',
                ],
                [
                    'name'    => 'Southern Riverine Route',
                    'url'     => '/destinations/ho-chi-minh-city-travel-guide/',
                    'transit' => 'Gateway to South',
                    'badge'   => 'Metropolis & Delta',
                    'desc'    => 'Experience Saigon\'s energy, historic Cu Chi tunnels, and sampan waterways in the Mekong Delta.',
                ],
            ],
        ],
    ];

    return $registry;
}

/**
 * Identify matching travel cluster for a given URI path.
 */
function vg_find_travel_cluster_by_path(string $path): array
{
    $clusters = vg_get_travel_clusters_registry();
    $normalized = strtolower(trim($path, '/'));

    // 1. Central Highlands / Mang Den / Da Lat
    if (
        str_contains($normalized, 'da-lat')
        || str_contains($normalized, 'mang-den')
        || str_contains($normalized, 'kon-tum')
        || str_contains($normalized, 'pleiku')
        || str_contains($normalized, 'buon-ma-thuot')
        || str_contains($normalized, 'bao-loc')
        || str_contains($normalized, 'central-highlands')
    ) {
        return $clusters['central_highlands'] ?? $clusters['national_circuit'];
    }

    // 2. Phong Nha & Quang Tri Cave / DMZ Kingdom (formerly Quang Binh & Quang Tri)
    if (
        str_contains($normalized, 'phong-nha')
        || str_contains($normalized, 'dong-hoi')
        || str_contains($normalized, 'quang-binh')
        || str_contains($normalized, 'quang-tri')
        || str_contains($normalized, 'vinh-moc')
        || str_contains($normalized, 'dmz')
    ) {
        return $clusters['phong_nha_caves'] ?? $clusters['central_heritage'];
    }

    // 3. Mekong Delta Riverine Network
    if (
        str_contains($normalized, 'mekong')
        || str_contains($normalized, 'can-tho')
        || str_contains($normalized, 'ben-tre')
        || str_contains($normalized, 'chau-doc')
        || str_contains($normalized, 'an-giang')
        || str_contains($normalized, 'ca-mau')
        || str_contains($normalized, 'bac-lieu')
        || str_contains($normalized, 'soc-trang')
        || str_contains($normalized, 'ha-tien')
        || str_contains($normalized, 'rach-gia')
        || str_contains($normalized, 'cambodia-boat')
        || str_contains($normalized, 'border-crossings')
    ) {
        return $clusters['mekong_delta'] ?? $clusters['southern_delta'];
    }

    // 4. North-Central & Far North Frontier
    if (
        str_contains($normalized, 'cao-bang')
        || str_contains($normalized, 'ban-gioc')
        || str_contains($normalized, 'ba-be')
        || str_contains($normalized, 'bac-ha')
        || str_contains($normalized, 'bao-lac')
        || str_contains($normalized, 'dien-bien')
        || str_contains($normalized, 'mai-chau')
        || str_contains($normalized, 'tam-dao')
        || str_contains($normalized, 'northeast-vietnam')
        || str_contains($normalized, 'northwest-vietnam')
    ) {
        return $clusters['far_north_frontier'] ?? $clusters['national_circuit'];
    }

    // 5. Northern Golden Triangle (Hanoi)
    if (
        str_contains($normalized, 'hanoi')
        || str_contains($normalized, 'old-quarter')
        || str_contains($normalized, 'west-lake')
        || str_contains($normalized, 'french-quarter')
        || str_contains($normalized, 'northern')
    ) {
        return $clusters['northern_triangle'];
    }

    // 6. Gulf of Tonkin Karst Archipelago & Yen Tu Heritage (Ha Long Bay)
    if (
        str_contains($normalized, 'ha-long')
        || str_contains($normalized, 'lan-ha')
        || str_contains($normalized, 'cat-ba')
        || str_contains($normalized, 'bai-tu-long')
        || str_contains($normalized, 'hai-phong')
        || str_contains($normalized, 'yen-tu')
        || str_contains($normalized, 'vinh-nghiem')
    ) {
        return $clusters['ha_long_bay'];
    }

    // 7. Ninh Binh Karst Countryside
    if (
        str_contains($normalized, 'ninh-binh')
        || str_contains($normalized, 'tam-coc')
        || str_contains($normalized, 'trang-an')
    ) {
        return $clusters['ninh_binh'];
    }

    // 8. Northern Highlands (Sa Pa, Fansipan, Ha Giang, Mu Cang Chai, Pu Luong)
    if (
        str_contains($normalized, 'sapa')
        || str_contains($normalized, 'fansipan')
        || str_contains($normalized, 'ha-giang')
        || str_contains($normalized, 'mu-cang-chai')
        || str_contains($normalized, 'pu-luong')
        || str_contains($normalized, 'rice-terraces')
        || str_contains($normalized, 'dong-van')
        || str_contains($normalized, 'meo-vac')
        || str_contains($normalized, 'du-gia')
        || str_contains($normalized, 'yen-minh')
    ) {
        return $clusters['northern_highlands'];
    }

    // 9. Central Heritage Coast (Da Nang, Hoi An, Hue, My Son, Hai Van)
    if (
        str_contains($normalized, 'da-nang')
        || str_contains($normalized, 'hoi-an')
        || str_contains($normalized, 'hue')
        || str_contains($normalized, 'my-son')
        || str_contains($normalized, 'hai-van')
        || str_contains($normalized, 'marble-mountains')
        || str_contains($normalized, 'son-tra')
        || str_contains($normalized, 'cham-islands')
        || str_contains($normalized, 'ba-na')
        || str_contains($normalized, 'lang-co')
        || str_contains($normalized, 'central-vietnam')
    ) {
        return $clusters['central_heritage'];
    }

    // 10. Southern Delta / Saigon Urban Hub
    if (
        str_contains($normalized, 'ho-chi-minh')
        || str_contains($normalized, 'hcmc')
        || str_contains($normalized, 'cu-chi')
        || str_contains($normalized, 'saigon')
        || str_contains($normalized, 'tan-son-nhat')
        || str_contains($normalized, 'long-thanh')
        || str_contains($normalized, 'vung-tau')
        || str_contains($normalized, 'southern-vietnam')
    ) {
        return $clusters['southern_delta'];
    }

    // 11. Coastal & Island Sanctuaries
    if (
        str_contains($normalized, 'phu-quoc')
        || str_contains($normalized, 'phu-quy')
        || str_contains($normalized, 'con-dao')
        || str_contains($normalized, 'nha-trang')
        || str_contains($normalized, 'quy-nhon')
        || str_contains($normalized, 'mui-ne')
        || str_contains($normalized, 'ly-son')
        || str_contains($normalized, 'quang-ngai')
        || str_contains($normalized, 'phu-yen')
        || str_contains($normalized, 'cam-ranh')
        || str_contains($normalized, 'phan-rang')
        || str_contains($normalized, 'vinh-hy')
        || str_contains($normalized, 'beach')
        || str_contains($normalized, 'island')
    ) {
        return $clusters['coastal_islands'];
    }

    return $clusters['national_circuit'];
}

/**
 * Filter and format journey links for current page (excluding self).
 */
function vg_get_active_journey_links_for_path(array $cluster, string $current_path): array
{
    $links = $cluster['journey_links'] ?? [];
    $filtered = [];
    $currentPathParsed = (string) parse_url($current_path, PHP_URL_PATH);
    $normalizedCurrent = strtolower(trim($currentPathParsed !== '' ? $currentPathParsed : $current_path, '/'));

    foreach ($links as $link) {
        $linkPath = strtolower(trim((string) parse_url($link['url'], PHP_URL_PATH), '/'));
        if ($linkPath !== '' && $linkPath === $normalizedCurrent) {
            continue; // Skip self-link
        }
        $filtered[] = $link;
    }

    // If filtering left fewer than 2, fill with national cluster highlights
    if (count($filtered) < 2 && $cluster['id'] !== 'national_circuit') {
        $registry = vg_get_travel_clusters_registry();
        $fallbackLinks = $registry['national_circuit']['journey_links'] ?? [];
        foreach ($fallbackLinks as $fallback) {
            $fPath = strtolower(trim((string) parse_url($fallback['url'], PHP_URL_PATH), '/'));
            if ($fPath === $normalizedCurrent) {
                continue;
            }
            $alreadyExists = false;
            foreach ($filtered as $ex) {
                if ($ex['url'] === $fallback['url']) {
                    $alreadyExists = true;
                    break;
                }
            }
            if (! $alreadyExists) {
                $filtered[] = $fallback;
                if (count($filtered) >= 3) {
                    break;
                }
            }
        }
    }

    return array_slice($filtered, 0, 3);
}

/**
 * Render the HTML component for Contextual Next-Step Journey Links.
 */
function vg_render_contextual_journey_html(?array $cluster = null, string $current_path = ''): string
{
    if ($current_path === '') {
        if (function_exists('get_the_ID')) {
            $qid = (int) get_the_ID();
            if ($qid > 0) {
                $permalink = get_permalink($qid);
                if (is_string($permalink) && $permalink !== '') {
                    $current_path = strtolower(trim((string) parse_url($permalink, PHP_URL_PATH), '/'));
                }
            }
        }
        if ($current_path === '' && function_exists('get_queried_object_id')) {
            $qid = (int) get_queried_object_id();
            if ($qid > 0) {
                $permalink = get_permalink($qid);
                if (is_string($permalink) && $permalink !== '') {
                    $current_path = strtolower(trim((string) parse_url($permalink, PHP_URL_PATH), '/'));
                }
            }
        }
        if ($current_path === '') {
            $uri = isset($_SERVER['REQUEST_URI']) ? (string) $_SERVER['REQUEST_URI'] : '';
            $current_path = strtolower(trim((string) parse_url($uri, PHP_URL_PATH), '/'));
        }
    }

    if ($cluster === null) {
        $cluster = vg_find_travel_cluster_by_path($current_path);
    }

    $links = vg_get_active_journey_links_for_path($cluster, $current_path);
    if (empty($links)) {
        return '';
    }

    $cluster_name = esc_html($cluster['name']);

    ob_start();
    ?>
    <section class="vg-contextual-journey" aria-label="<?php esc_attr_e('Related destinations', 'vietnamguide-premium'); ?>">
        <div class="vg-contextual-journey__inner">
            <header class="vg-contextual-journey__header">
                <span class="vg-contextual-journey__kicker"><?php esc_html_e('Continue your trip', 'vietnamguide-premium'); ?></span>
                <h3 class="vg-contextual-journey__title"><?php echo sprintf(esc_html__('Nearby stops: %s', 'vietnamguide-premium'), $cluster_name); ?></h3>
                <p class="vg-contextual-journey__subtitle"><?php esc_html_e('Nearby places you can connect directly with current travel times.', 'vietnamguide-premium'); ?></p>
            </header>
            <div class="vg-contextual-journey__grid">
                <?php foreach ($links as $link) : ?>
                    <a href="<?php echo esc_url($link['url']); ?>" class="vg-contextual-journey__card">
                        <div class="vg-contextual-journey__card-top">
                            <span class="vg-contextual-journey__badge"><?php echo esc_html($link['badge']); ?></span>
                            <span class="vg-contextual-journey__transit"><?php echo esc_html($link['transit']); ?></span>
                        </div>
                        <h4 class="vg-contextual-journey__card-title">
                            <?php echo esc_html($link['name']); ?>
                        </h4>
                        <p class="vg-contextual-journey__card-desc">
                            <?php echo esc_html($link['desc']); ?>
                        </p>
                        <div class="vg-contextual-journey__card-footer">
                            <span class="vg-contextual-journey__action-text"><?php esc_html_e('Read guide', 'vietnamguide-premium'); ?></span>
                            <span class="vg-contextual-journey__arrow" aria-hidden="true">&rarr;</span>
                        </div>
                    </a>
                <?php endforeach; ?>
            </div>
        </div>
    </section>
    <?php
    return (string) ob_get_clean();
}

/**
 * Shortcode handler for manual placement in editorial articles or hubs: [vg_journey_links]
 * Supports optional cluster attribute: [vg_journey_links cluster="central_heritage"]
 */
function vg_contextual_journey_shortcode($atts = []): string
{
    $cluster_id = '';
    if (is_array($atts) && ! empty($atts['cluster'])) {
        $cluster_id = sanitize_key((string) $atts['cluster']);
    }
    $cluster = null;
    if ($cluster_id !== '') {
        $registry = vg_get_travel_clusters_registry();
        $cluster = $registry[$cluster_id] ?? null;
    }
    return vg_render_contextual_journey_html($cluster);
}
add_shortcode('vg_journey_links', 'vg_contextual_journey_shortcode');
add_shortcode('vg_contextual_journey', 'vg_contextual_journey_shortcode');

/**
 * Automatically inject Contextual Journey Links into singular content.
 */
add_filter('the_content', static function (string $content): string {
    if (is_front_page() || is_home()) {
        return $content;
    }
    if (! is_singular() && ! is_page()) {
        return $content;
    }
    if (is_admin() || wp_doing_ajax() || wp_doing_cron()) {
        return $content;
    }
    if (is_feed()) {
        return $content;
    }
    // Guard against injecting into hero blocks or already injected content
    if (
        str_contains($content, 'vg-guide-hero')
        || str_contains($content, 'vg-contextual-journey')
    ) {
        return $content;
    }

    $uri_path = '';
    if (function_exists('get_the_ID')) {
        $qid = (int) get_the_ID();
        if ($qid > 0) {
            $permalink = get_permalink($qid);
            if (is_string($permalink) && $permalink !== '') {
                $uri_path = strtolower(trim((string) parse_url($permalink, PHP_URL_PATH), '/'));
            }
        }
    }
    if ($uri_path === '' && function_exists('get_queried_object_id')) {
        $qid = (int) get_queried_object_id();
        if ($qid > 0) {
            $permalink = get_permalink($qid);
            if (is_string($permalink) && $permalink !== '') {
                $uri_path = strtolower(trim((string) parse_url($permalink, PHP_URL_PATH), '/'));
            }
        }
    }
    if ($uri_path === '') {
        $uri = isset($_SERVER['REQUEST_URI']) ? (string) $_SERVER['REQUEST_URI'] : '';
        $uri_path = strtolower(trim((string) parse_url($uri, PHP_URL_PATH), '/'));
    }

    $non_travel_paths = [
        'about',
        'editorial-policy',
        'privacy-policy',
        'terms-of-service',
        'source-update-policy',
        'affiliate-disclosure',
        'contact',
        'newsletter',
    ];
    if ($uri_path !== '' && in_array($uri_path, $non_travel_paths, true)) {
        return $content;
    }

    $journeyHtml = vg_render_contextual_journey_html(null, $uri_path);
    if ($journeyHtml === '') {
        return $content;
    }

    return $content . "\n" . $journeyHtml;
}, 35);

