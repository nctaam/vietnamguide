<?php
/**
 * VietnamGuide Interactive Airport Transit & Scam Shield Navigator Component
 *
 * Provides a real-time, zero-dependency client-side transit intelligence engine for Vietnam's
 * major international gateways (HAN, SGN, DAD, CXR, PQC). Features verified fare calculators,
 * step-by-step gate-to-curb navigation, Grab pickup bay locators, and an anti-scam shield.
 *
 * @package VietnamGuide
 * @since 1.0.0
 */

if (! defined('ABSPATH')) {
    exit;
}

/**
 * Returns the official airport transit and gateway logistics dataset.
 *
 * @return array<string, mixed>
 */
function vg_get_airport_navigator_dataset(): array
{
    return [
        'airports' => [
            'HAN' => [
                'code' => 'HAN',
                'name' => 'Noi Bai International Airport',
                'city' => 'Hanoi',
                'badge' => 'North Gateway',
                'terminals' => 'T1 (Domestic) & T2 (International) — Free shuttle bus runs between T1 & T2 every 15–20 mins.',
                'distance_city' => '28–32 km to Hanoi Old Quarter (Hoan Kiem)',
                'travel_time' => '40–55 mins (Expressway Vo Nguyen Giap)',
                'toll_fee' => '9,000–10,000 VND (~$0.40 USD) official airport gate exit toll (cars under 9 seats; 14,000–15,000 VND for 10–29 seat vans)',
                'official_taxi' => [
                    'brand' => 'Mai Linh Taxi & G7 Taxi',
                    'phones' => 'Mai Linh: 1055 / 024.38.333.333 | G7 Taxi: 024.32.32.32.32',
                    'location' => 'Arrivals Hall ground floor curbside queue (follow Taxi signs outside Door 2 & 3).',
                    'meter_rate' => '~12,500 – 14,000 VND / km after flag fall (first 1 km ~20,000 VND)',
                ],
                'grab_pickup' => [
                    't2_international' => 'Exit T2 ground floor arrivals, cross pedestrian crosswalk to Outer Island Lane 2 / Lane 3 (between Columns 10 and 14).',
                    't1_domestic' => 'Exit T1 arrivals, cross to outer pickup lane (Lane 2) opposite Door A/B.',
                    'warning' => 'Ignore individuals inside the terminal soliciting rides; official Grab drivers wait at their vehicles in outer lanes (Lane 2/3).',
                ],
                'public_bus' => [
                    'name' => 'Express Bus 86 (Orange Bus)',
                    'fare' => '45,000 VND (~$1.80 USD) per passenger',
                    'route' => 'Noi Bai (T1/T2) → Long Bien → Opera House → Hoan Kiem Lake → Hanoi Central Railway Station (Ga Ha Noi).',
                    'frequency' => 'Every 30–45 mins from 06:15 to 22:00. Dedicated luggage racks & English-speaking attendant.',
                ],
                'zones' => [
                    [
                        'name' => 'Old Quarter / Hoan Kiem Lake',
                        'dist' => '30 km',
                        'time' => '40–50 min',
                        'grab_fare' => '280,000 – 350,000 VND ($11 – $14 USD)',
                        'taxi_fare' => '320,000 – 380,000 VND ($13 – $15 USD)',
                        'bus_fare' => 'Bus 86: 45,000 VND ($1.80 USD)',
                        'best_choice' => 'GrabCar or Express Bus 86',
                    ],
                    [
                        'name' => 'West Lake (Tay Ho)',
                        'dist' => '22 km',
                        'time' => '30–40 min',
                        'grab_fare' => '240,000 – 300,000 VND ($10 – $12 USD)',
                        'taxi_fare' => '270,000 – 330,000 VND ($11 – $13 USD)',
                        'bus_fare' => 'GrabCar recommended (Bus 86 stops further south)',
                        'best_choice' => 'GrabCar',
                    ],
                    [
                        'name' => 'Ba Dinh / French Quarter',
                        'dist' => '27 km',
                        'time' => '35–45 min',
                        'grab_fare' => '270,000 – 330,000 VND ($11 – $14 USD)',
                        'taxi_fare' => '300,000 – 360,000 VND ($12 – $14 USD)',
                        'bus_fare' => 'Bus 86 or GrabCar',
                        'best_choice' => 'GrabCar',
                    ],
                    [
                        'name' => 'Ha Dong / West Hanoi Suburbs',
                        'dist' => '38 km',
                        'time' => '55–75 min',
                        'grab_fare' => '360,000 – 440,000 VND ($14 – $17 USD)',
                        'taxi_fare' => '400,000 – 480,000 VND ($16 – $19 USD)',
                        'bus_fare' => 'Bus 68 or GrabCar',
                        'best_choice' => 'GrabCar',
                    ],
                ],
            ],

            'SGN' => [
                'code' => 'SGN',
                'name' => 'Tan Son Nhat International Airport',
                'city' => 'Ho Chi Minh City',
                'badge' => 'South Gateway',
                'terminals' => 'T1 (Vietjet Air domestic) + T3 (Vietnam Airlines Group, Pacific Airlines, VASCO, Vietravel Airlines & Sun PhuQuoc Airways 9G domestic, opened April 19, 2025) + T2 (International) — 5-minute walkway connects T1/T2; free airport shuttle links Terminal T3. Note: Long Thanh International Airport commercial launch has been delayed beyond December 2026 into 2027, so SGN remains Ho Chi Minh City\'s active hub.',
                'distance_city' => '7–9 km to District 1 (Ben Thanh / Opera House / Bui Vien)',
                'travel_time' => '30–55 mins (Heavy traffic on Truong Son / Nam Ky Khoi Nghia)',
                'toll_fee' => '10,000 VND (~$0.40 USD) official airport gate exit toll',
                'official_taxi' => [
                    'brand' => 'Vinasun Taxi & Mai Linh Taxi',
                    'phones' => 'Vinasun: 028.38.27.27.27 | Mai Linh: 1055 / 028.38.38.38.38',
                    'location' => 'T2 International: Exit left, walk past column 1–3 to the uniformed dispatcher desk. T1/T3 Domestic: Designated ground curbside taxi queues.',
                    'meter_rate' => '~15,000 – 17,500 VND / km after flag fall (first 500m ~11,000 VND)',
                ],
                'grab_pickup' => [
                    't2_international' => 'Exit T2 ground floor arrivals, cross to outdoor pickup lane (Lane B / Lane C, columns 8–12).',
                    't1_domestic' => 'Important note: At T1 Domestic, proceed across to the TCP multi-story parking garage (Floors 3–5 via elevators). At Terminal T3, use the dedicated ride-hailing bays.',
                    'warning' => 'Aggressive touts near T2 arrivals will offer "cheap Grab". They show counterfeit apps and overcharge $30–$50 USD. Only book on your own active Grab app.',
                ],
                'public_bus' => [
                    'name' => 'Electric Shuttle Bus 109 (T3) & Standard Bus 152 (T1/T2 — links to HCMC Metro Line 1)',
                    'fare' => 'Bus 109: 15,000 VND ($0.60 USD) full route (8,000 VND short leg) | Bus 152: 0 VND free through Dec 31, 2026 via tap/QR auth (standard 5,000–6,000 VND) | Metro Line 1: 6,000–20,000 VND',
                    'route' => 'Bus 109: Domestic T3 direct (no T1/T2 curb stop — take free T2/T1-to-T3 shuttle at T2 Lane B Pillars B12–B16 / T1 B17–B20) → Ham Nghi → Ben Thanh Market (Metro Line 1 interchange) → September 23rd Park. Bus 152: T2/T1 → Ben Thanh → Trung Son (does not stop at T3).',
                    'frequency' => 'Bus 109 runs every 20–30 mins: 05:30 to 22:40 from Domestic T3 (05:45 to 22:30 from September 23rd Park). Bus 152 runs every 15–20 mins from 05:15 to 19:00.',
                ],
                'zones' => [
                    [
                        'name' => 'District 1 (Ben Thanh / Bui Vien / Opera)',
                        'dist' => '8 km',
                        'time' => '30–50 min',
                        'grab_fare' => '120,000 – 180,000 VND ($5 – $7 USD)',
                        'taxi_fare' => '130,000 – 170,000 VND ($5 – $7 USD)',
                        'bus_fare' => 'Bus 109: 15,000 VND ($0.60 USD)',
                        'best_choice' => 'GrabCar or Vinasun Taxi',
                    ],
                    [
                        'name' => 'District 3 (Turtle Lake / War Remnants)',
                        'dist' => '6 km',
                        'time' => '25–40 min',
                        'grab_fare' => '100,000 – 150,000 VND ($4 – $6 USD)',
                        'taxi_fare' => '110,000 – 150,000 VND ($4.50 – $6 USD)',
                        'bus_fare' => 'Bus 109 (drop off at Nam Ky Khoi Nghia)',
                        'best_choice' => 'GrabCar',
                    ],
                    [
                        'name' => 'District 2 / Thao Dien (Expat Quarter)',
                        'dist' => '14 km',
                        'time' => '35–55 min',
                        'grab_fare' => '180,000 – 260,000 VND ($7 – $10 USD)',
                        'taxi_fare' => '220,000 – 280,000 VND ($9 – $11 USD)',
                        'bus_fare' => 'Bus 109 (15,000 VND) to Ben Thanh + Metro Line 1 (6,000–7,000 VND) to Thao Dien Station (~21,000–22,000 VND total)',
                        'best_choice' => 'GrabCar or Bus 109 + Metro Line 1',
                    ],
                    [
                        'name' => 'District 7 (Phu My Hung)',
                        'dist' => '15 km',
                        'time' => '45–65 min',
                        'grab_fare' => '210,000 – 290,000 VND ($8 – $12 USD)',
                        'taxi_fare' => '240,000 – 310,000 VND ($10 – $13 USD)',
                        'bus_fare' => 'Bus 152 to Trung Son then short Grab',
                        'best_choice' => 'GrabCar',
                    ],
                ],
            ],

            'DAD' => [
                'code' => 'DAD',
                'name' => 'Da Nang International Airport',
                'city' => 'Da Nang & Hoi An',
                'badge' => 'Central Hub',
                'terminals' => 'T1 (Domestic) & T2 (International) — Adjacent terminals connected by a 2-minute outdoor walkway.',
                'distance_city' => '3 km to Da Nang City Center / Dragon Bridge; 29 km to Hoi An Ancient Town',
                'travel_time' => '10 mins to Da Nang center; 40–50 mins to Hoi An',
                'toll_fee' => '10,000 VND (~$0.40 USD) official airport gate exit toll',
                'official_taxi' => [
                    'brand' => 'Mai Linh Taxi & Tien Sa Taxi',
                    'phones' => 'Mai Linh: 1055 / 0236.3.56.56.56 | Tien Sa: 0236.3.79.79.79',
                    'location' => 'Curbside taxi line directly outside T1 and T2 arrival exits.',
                    'meter_rate' => '~13,000 – 15,000 VND / km',
                ],
                'grab_pickup' => [
                    't2_international' => 'Walk straight out of T2 arrivals across the inner road to the designated ride-hailing island (Zone C).',
                    't1_domestic' => 'Exit T1 arrivals, walk past curbside taxi rank to the outer parking lot ride-hailing shelter.',
                    'warning' => 'Drivers in arrivals often offer a "flat rate 500,000 VND to Hoi An." An official GrabCar ride costs 320,000–380,000 VND.',
                ],
                'public_bus' => [
                    'name' => 'FUTA Public Bus (Route 02 to Hoi An / Route 03 Direct to Ba Na Hills) & Hoi An Express Shuttle',
                    'fare' => 'FUTA Bus 02 (direct bus to Hoi An): 8,000–30,000 VND ($0.30–$1.15 USD) | FUTA Bus 03 (DAD Airport → Ba Na Hills): 30,000 VND ($1.15 USD) | Hoi An Express Shared Shuttle: 130,000–150,000 VND ($5–$6 USD)',
                    'route' => 'Hoi An Express departs DAD direct to Hoi An hotels; FUTA Bus 03 runs direct from DAD to Ba Na Hills; unified FUTA Route 02 links Da Nang city stops (500m outside airport gate) to Hoi An / Cua Dai.',
                    'frequency' => 'Hoi An Express every 60 mins (07:00–21:00); FUTA Bus 02 every 15–30 mins (05:45–18:00); FUTA Bus 03 daily 07:00–19:00.',
                ],
                'zones' => [
                    [
                        'name' => 'Da Nang Center / Han River / Dragon Bridge',
                        'dist' => '3.5 km',
                        'time' => '10–15 min',
                        'grab_fare' => '70,000 – 100,000 VND ($2.80 – $4 USD)',
                        'taxi_fare' => '80,000 – 110,000 VND ($3 – $4.50 USD)',
                        'bus_fare' => 'Taxi/Grab faster & cheaper than any bus',
                        'best_choice' => 'GrabCar or Metered Taxi',
                    ],
                    [
                        'name' => 'My Khe Beach (Coastal Hotel Strip)',
                        'dist' => '6.5 km',
                        'time' => '15–20 min',
                        'grab_fare' => '110,000 – 150,000 VND ($4.50 – $6 USD)',
                        'taxi_fare' => '120,000 – 160,000 VND ($5 – $6.50 USD)',
                        'bus_fare' => 'GrabCar direct',
                        'best_choice' => 'GrabCar',
                    ],
                    [
                        'name' => 'Hoi An Ancient Town (Hotels / Old Town)',
                        'dist' => '29 km',
                        'time' => '40–50 min',
                        'grab_fare' => '320,000 – 400,000 VND ($13 – $16 USD)',
                        'taxi_fare' => '350,000 – 420,000 VND ($14 – $17 USD)',
                        'bus_fare' => 'Shared Shuttle: 130,000 VND/pax',
                        'best_choice' => 'GrabCar (if 2+ pax) or Shuttle (solo)',
                    ],
                    [
                        'name' => 'Ba Na Hills (Sun World Cable Car Station)',
                        'dist' => '25 km',
                        'time' => '35–45 min',
                        'grab_fare' => '300,000 – 380,000 VND ($12 – $15 USD)',
                        'taxi_fare' => '330,000 – 400,000 VND ($13 – $16 USD)',
                        'bus_fare' => 'FUTA Public Bus Route 03 (direct from DAD): 30,000 VND ($1.15 USD)',
                        'best_choice' => 'Pre-booked Private Transfer',
                    ],
                ],
            ],

            'CXR' => [
                'code' => 'CXR',
                'name' => 'Cam Ranh International Airport',
                'city' => 'Nha Trang',
                'badge' => 'Coastal Resort Hub',
                'terminals' => 'T1 (Domestic) & T2 (International) — Modern terminal complex on the Cam Ranh peninsula.',
                'distance_city' => '35 km north to Nha Trang Beach / Tran Phu boulevard',
                'travel_time' => '40–50 mins (Scenic coastal highway Nguyen Tat Thanh)',
                'toll_fee' => '10,000 VND (~$0.40 USD) official airport gate exit toll',
                'official_taxi' => [
                    'brand' => 'Mai Linh Taxi & Asia Taxi (Yellow)',
                    'phones' => 'Mai Linh: 1055 / 0258.3.838.383 | Asia Taxi: 0258.3.53.53.53',
                    'location' => 'Curbside taxi counter and ranks outside T1/T2 arrivals.',
                    'meter_rate' => 'Fixed airport contract fare typically ~300,000 – 350,000 VND to Nha Trang center.',
                ],
                'grab_pickup' => [
                    't2_international' => 'Exit T2 arrivals, cross inner drop-off road to the parking lot pickup area.',
                    't1_domestic' => 'Exit T1 arrivals, walk 30m to the right side of the curbside canopy.',
                    'warning' => 'Grab availability can be sparse late at night at Cam Ranh; official metered fixed-rate taxis are reliable alternatives.',
                ],
                'public_bus' => [
                    'name' => 'Dat Moi Airport Shuttle Bus (Bus 18)',
                    'fare' => '60,000–65,000 VND (~$2.30–$2.50 USD) per passenger (65,000 VND full route)',
                    'route' => 'Cam Ranh Airport → Yersin Stadium / Nha Trang Center.',
                    'frequency' => 'Every 30 mins matching flight arrivals from 05:30 to 21:30.',
                ],
                'zones' => [
                    [
                        'name' => 'Nha Trang Center / Tran Phu Beach',
                        'dist' => '35 km',
                        'time' => '40–50 min',
                        'grab_fare' => '320,000 – 380,000 VND ($13 – $15 USD)',
                        'taxi_fare' => '300,000 – 350,000 VND ($12 – $14 USD fixed)',
                        'bus_fare' => 'Dat Moi Bus 18: 60,000–65,000 VND ($2.30–$2.50 USD)',
                        'best_choice' => 'Fixed-rate Taxi or Bus 18',
                    ],
                    [
                        'name' => 'Bai Dai Resort Strip (Cam Ranh Beach)',
                        'dist' => '5–10 km',
                        'time' => '10–15 min',
                        'grab_fare' => '90,000 – 140,000 VND ($3.50 – $5.50 USD)',
                        'taxi_fare' => '100,000 – 150,000 VND ($4 – $6 USD)',
                        'bus_fare' => 'Hotel Shuttle / Taxi',
                        'best_choice' => 'Complimentary Resort Shuttle / Taxi',
                    ],
                ],
            ],

            'PQC' => [
                'code' => 'PQC',
                'name' => 'Phu Quoc International Airport',
                'city' => 'Phu Quoc Island',
                'badge' => 'Island Gateway',
                'terminals' => 'Single unified terminal for both international and domestic flights.',
                'distance_city' => '10 km to Duong Dong town center; 18 km to Sunset Town (An Thoi); 32 km to Grand World',
                'travel_time' => '15 mins to Duong Dong; 25 mins to An Thoi; 45 mins to North Island',
                'toll_fee' => '10,000 VND (~$0.40 USD) official airport exit toll',
                'official_taxi' => [
                    'brand' => 'Phu Quoc Taxi & Mai Linh Taxi & Vinasun',
                    'phones' => 'Mai Linh: 1055 / 0297.3.97.97.97 | Vinasun: 0297.3.827.272',
                    'location' => 'Curbside directly outside the main arrival doors.',
                    'meter_rate' => '~15,000 – 18,000 VND / km',
                ],
                'grab_pickup' => [
                    't2_international' => 'Curbside directly outside the arrival doors across the pedestrian walkway.',
                    't1_domestic' => 'Same unified curb zone.',
                    'warning' => 'Many Phu Quoc resorts provide FREE airport shuttle pickup if requested 24h before arrival. Check your booking before paying for a taxi!',
                ],
                'public_bus' => [
                    'name' => 'VinBus Electric Shuttle (Routes 17 & 19)',
                    'fare' => '20,000–50,000 VND (~$0.80–$2.00 USD) per trip on Routes 17 & 19 (paid since Jan 1, 2026; internal North Island V-shuttles remain free).',
                    'route' => 'PQC Airport → Long Beach / Duong Dong Center → Grand World North Island (Routes 17 & 19).',
                    'frequency' => 'Every 15–30 mins from 06:00 to 23:40 (with night runs; internal V-series resort shuttles inside Grand World / VinWonders / Safari remain free).',
                ],
                'zones' => [
                    [
                        'name' => 'Duong Dong Town Center / Night Market',
                        'dist' => '10 km',
                        'time' => '15–20 min',
                        'grab_fare' => '140,000 – 190,000 VND ($5.50 – $7.50 USD)',
                        'taxi_fare' => '150,000 – 200,000 VND ($6 – $8 USD)',
                        'bus_fare' => 'VinBus Route 17: 20,000–50,000 VND ($0.80–$2.00 USD)',
                        'best_choice' => 'Resort Transfer, GrabCar, or VinBus Route 17',
                    ],
                    [
                        'name' => 'Sunset Town / An Thoi (South Island Cable Car)',
                        'dist' => '18 km',
                        'time' => '25–35 min',
                        'grab_fare' => '220,000 – 290,000 VND ($9 – $11.50 USD)',
                        'taxi_fare' => '240,000 – 310,000 VND ($9.50 – $12 USD)',
                        'bus_fare' => 'Taxi or Resort Transfer',
                        'best_choice' => 'GrabCar or Metered Taxi',
                    ],
                    [
                        'name' => 'Grand World / Ganh Dau (North Island)',
                        'dist' => '32 km',
                        'time' => '40–50 min',
                        'grab_fare' => '350,000 – 430,000 VND ($14 – $17 USD)',
                        'taxi_fare' => '380,000 – 460,000 VND ($15 – $18 USD)',
                        'bus_fare' => 'VinBus Routes 17 & 19: 50,000 VND ($2.00 USD)',
                        'best_choice' => 'VinBus Electric Shuttle (50k VND; internal V-shuttles free)',
                    ],
                ],
            ],

            'HUI' => [
                'code' => 'HUI',
                'name' => 'Phu Bai International Airport (Terminal T2)',
                'city' => 'Hue Imperial City',
                'badge' => 'Imperial Heritage Gateway',
                'terminals' => 'Terminal T2 (opened June 2023, Imperial architecture design) handles both domestic and international flights under one modern two-level structure.',
                'distance_city' => '14–15 km south of Hue Imperial Citadel & Perfume River hotel quarter',
                'travel_time' => '20–30 mins via National Highway 1A (Nguyen Tat Thanh — Ha Noi Boulevard)',
                'toll_fee' => '10,000 VND (~$0.40 USD) official airport gate exit toll',
                'official_taxi' => [
                    'brand' => 'Mai Linh Taxi, Thanh Cong Taxi & Xanh SM Electric',
                    'phones' => 'Mai Linh: 1055 / 0234.3.89.89.89 | Thanh Cong: 0234.3.57.57.57',
                    'location' => 'Ground level curbside taxi rank directly outside Terminal T2 Arrival Gate A.',
                    'meter_rate' => '~13,500 – 15,500 VND / km (or 220,000 – 250,000 VND flat airport contract to Hue center)',
                ],
                'grab_pickup' => [
                    't2_international' => 'Exit Terminal T2 ground floor arrivals, cross the inner taxi lane to the outer curbside ride-hailing zone (Pillar 4–6).',
                    't1_domestic' => 'Same Terminal T2 ground floor outer island pickup bay.',
                    'warning' => 'Unlicensed drivers at the arrival doors quote 350,000–400,000 VND to Hue center. Official GrabCar or Xanh SM rides cost 200,000–250,000 VND.',
                ],
                'public_bus' => [
                    'name' => 'Phu Bai Airport Minibus Shuttle & Public Bus #02 / #11',
                    'fare' => 'Airport Shuttle: 50,000 – 60,000 VND ($2.00 – $2.40 USD) | Public Bus #02/#11: 7,000 – 10,000 VND ($0.40 USD)',
                    'route' => 'Phu Bai T2 → Highway 1A → Southern Bus Station → Hue Railway Station / Ly Thuong Kiet Center.',
                    'frequency' => 'Shuttle departs after each flight arrival; Public Bus #02 runs every 30–45 mins from 05:30 to 21:00 along Highway 1A.',
                ],
                'zones' => [
                    [
                        'name' => 'Hue Center / Pham Ngu Lao / Perfume River South Bank',
                        'dist' => '14.5 km',
                        'time' => '20–25 min',
                        'grab_fare' => '200,000 – 250,000 VND ($8 – $10 USD)',
                        'taxi_fare' => '220,000 – 260,000 VND ($9 – $10.50 USD)',
                        'bus_fare' => 'Airport Shuttle: 50,000 – 60,000 VND',
                        'best_choice' => 'GrabCar or Xanh SM Taxi',
                    ],
                    [
                        'name' => 'Hue Imperial Citadel (North Bank / Kim Long)',
                        'dist' => '16.5 km',
                        'time' => '25–30 min',
                        'grab_fare' => '230,000 – 280,000 VND ($9 – $11 USD)',
                        'taxi_fare' => '250,000 – 300,000 VND ($10 – $12 USD)',
                        'bus_fare' => 'Shuttle + short taxi across Phu Xuan Bridge',
                        'best_choice' => 'GrabCar or Thanh Cong Taxi',
                    ],
                    [
                        'name' => 'Lang Co Bay & Lagoon Resorts',
                        'dist' => '52 km',
                        'time' => '55–65 min',
                        'grab_fare' => '600,000 – 750,000 VND ($24 – $30 USD)',
                        'taxi_fare' => '650,000 – 800,000 VND ($26 – $32 USD)',
                        'bus_fare' => 'Pre-booked Resort Transfer',
                        'best_choice' => 'Pre-booked Private Car',
                    ],
                ],
            ],

            'DLI' => [
                'code' => 'DLI',
                'name' => 'Lien Khuong International Airport',
                'city' => 'Da Lat Highlands',
                'badge' => 'Central Highlands Hub',
                'terminals' => 'Unified two-story terminal serving domestic and regional international flights in Duc Trong (closed March 4 – August 18, 2026 for ACV runway rehabilitation; reopened ahead of the original August 25 target at 00:00 August 19, 2026 with upgraded 4E runway).',
                'distance_city' => '28–30 km south of Da Lat Market & Xuan Huong Lake (1,500m elevation)',
                'travel_time' => '35–45 mins via Lien Khuong – Prenn Expressway and newly widened Prenn Pass',
                'toll_fee' => '10,000 VND (~$0.40 USD) airport gate toll + 30,000 VND Dinh An Expressway ETC toll (cars under 12 seats)',
                'official_taxi' => [
                    'brand' => 'Lado Taxi, Mai Linh Taxi & Xanh SM',
                    'phones' => 'Lado Taxi: 0263.3.666.777 | Mai Linh: 1055 / 0263.3.511.511',
                    'location' => 'Curbside taxi rank directly outside the ground floor baggage claim exit.',
                    'meter_rate' => 'Fixed airport contract fare: 250,000 – 300,000 VND (4-seater) or 320,000 – 380,000 VND (7-seater) to Da Lat center.',
                ],
                'grab_pickup' => [
                    't2_international' => 'Walk 40m past the curbside taxi line to the front parking zone.',
                    't1_domestic' => 'Same front parking lot pickup bay outside ground floor arrivals.',
                    'warning' => 'Always verify whether the driver includes the 30,000 VND Dinh An Expressway ETC toll (cars under 12 seats). Lado Taxi fixed airport tickets sold at the official counter include highway tolls.',
                ],
                'public_bus' => [
                    'name' => 'Lien Khuong Airport Shuttle Bus (Blue/White Airport Coach)',
                    'fare' => '40,000 – 50,000 VND (~$1.60 – $2.00 USD) per passenger',
                    'route' => 'Lien Khuong Airport → Prenn Pass → Da Lat Interprovincial Bus Station → Le Thi Hong Gam / Ngoc Phat Hotel (near Da Lat Market).',
                    'frequency' => 'Departs 20–25 mins after every flight lands from 06:00 to 21:00.',
                ],
                'zones' => [
                    [
                        'name' => 'Da Lat Market / Xuan Huong Lake / Hoa Binh Area',
                        'dist' => '30 km',
                        'time' => '35–45 min',
                        'grab_fare' => '260,000 – 320,000 VND ($10.50 – $13 USD)',
                        'taxi_fare' => '250,000 – 300,000 VND ($10 – $12 USD Lado fixed)',
                        'bus_fare' => 'Airport Shuttle: 40,000 – 50,000 VND ($1.60 – $2 USD)',
                        'best_choice' => 'Lado Fixed-Rate Taxi or Airport Shuttle Bus',
                    ],
                    [
                        'name' => 'Tuyen Lam Lake Resort Zone (Terracotta / Edensee)',
                        'dist' => '24 km',
                        'time' => '30–35 min',
                        'grab_fare' => '220,000 – 270,000 VND ($9 – $11 USD)',
                        'taxi_fare' => '230,000 – 280,000 VND ($9 – $11 USD)',
                        'bus_fare' => 'Taxi or Resort Transfer (Shuttle bypasses lake loop)',
                        'best_choice' => 'Lado Taxi or GrabCar',
                    ],
                ],
            ],

            'VDH' => [
                'code' => 'VDH',
                'name' => 'Dong Hoi Airport',
                'city' => 'Quang Tri (formerly Quang Binh) & Phong Nha',
                'badge' => 'Cave Kingdom Gateway',
                'terminals' => 'Compact single-terminal domestic facility in Loc Ninh commune, 6 km north of Dong Hoi center.',
                'distance_city' => '6 km to Dong Hoi city & Nhat Le Beach; 43–45 km to Phong Nha-Ke Bang National Park town (Son Trach)',
                'travel_time' => '12 mins to Dong Hoi / Nhat Le Beach; 45–55 mins to Phong Nha town',
                'toll_fee' => '10,000 VND (~$0.40 USD) official airport gate exit toll',
                'official_taxi' => [
                    'brand' => 'Mai Linh Taxi, Xanh SM & Sun Taxi Quang Binh',
                    'phones' => 'Mai Linh: 1055 / 0232.3.85.85.85 | Sun Taxi: 0232.3.53.53.53',
                    'location' => 'Curbside rank immediately outside the arrival hall sliding doors.',
                    'meter_rate' => '~13,500 – 15,000 VND / km; negotiated private transfer to Phong Nha town is 450,000 – 550,000 VND.',
                ],
                'grab_pickup' => [
                    't2_international' => 'Outside main terminal curb.',
                    't1_domestic' => 'Walk 20m straight from arrival gate to the main parking apron.',
                    'warning' => 'For Phong Nha transfers (45 km), pre-booking a private car through your Phong Nha homestay/lodge (450,000–500,000 VND) is cheaper than running a raw street taxi meter.',
                ],
                'public_bus' => [
                    'name' => 'Public Bus B4 (Dong Hoi – Phong Nha, Quang Tri / former Quang Binh)',
                    'fare' => '35,000 – 50,000 VND (~$1.40 – $2.00 USD) per passenger',
                    'route' => 'Dong Hoi City Center (Tran Hung Dao / Nam Ly) → Hoan Lao → Phong Nha Central Boat Station.',
                    'frequency' => 'Take a 90,000 VND taxi (6 km) from VDH Airport to Dong Hoi center/Highway 1A to catch Bus B4 (runs every 45–60 mins from 05:30 to 17:30).',
                ],
                'zones' => [
                    [
                        'name' => 'Phong Nha Town / Son River Boat Station',
                        'dist' => '44 km',
                        'time' => '45–55 min',
                        'grab_fare' => '450,000 – 550,000 VND ($18 – $22 USD)',
                        'taxi_fare' => '480,000 – 580,000 VND ($19 – $23 USD)',
                        'bus_fare' => 'Taxi to Highway 1A + Bus B4: ~125,000 VND total',
                        'best_choice' => 'Pre-booked Lodge Car (450k–500k VND) or Xanh SM',
                    ],
                    [
                        'name' => 'Dong Hoi City Center & Nhat Le Beach',
                        'dist' => '6.5 km',
                        'time' => '12–15 min',
                        'grab_fare' => '90,000 – 130,000 VND ($3.50 – $5 USD)',
                        'taxi_fare' => '100,000 – 140,000 VND ($4 – $5.50 USD)',
                        'bus_fare' => 'Direct Metered Taxi',
                        'best_choice' => 'Xanh SM or Mai Linh Taxi',
                    ],
                ],
            ],

            'HPH' => [
                'code' => 'HPH',
                'name' => 'Cat Bi International Airport',
                'city' => 'Hai Phong & Cat Ba Island',
                'badge' => 'Lan Ha Bay Gateway',
                'terminals' => 'Modern unified passenger terminal in Hai An District serving domestic routes and regional Asian flights.',
                'distance_city' => '8 km to Hai Phong center; 28–30 km to Dong Bai Ferry Terminal (Cat Ba Gateway); 45 km to Ha Long (Tuan Chau)',
                'travel_time' => '15 mins to Hai Phong center; 35–40 mins via Tan Vu – Lach Huyen Sea Bridge to Dong Bai Ferry Terminal',
                'toll_fee' => '10,000 VND (~$0.40 USD) official airport gate exit toll',
                'official_taxi' => [
                    'brand' => 'Mai Linh Taxi, Xanh SM & Hoang Anh Taxi (Pink)',
                    'phones' => 'Mai Linh: 1055 / 0225.3.833.833 | Hoang Anh: 0225.3.222.222',
                    'location' => 'Ground floor arrival curbside rank outside Gate 1 & Gate 2.',
                    'meter_rate' => '~13,500 – 15,000 VND / km; flat airport car to Dong Bai Ferry Terminal is 320,000 – 400,000 VND.',
                ],
                'grab_pickup' => [
                    't2_international' => 'Exit arrival doors, cross the inner taxi lane to the outdoor parking lot pickup bay.',
                    't1_domestic' => 'Same outdoor parking lot ride-hailing zone opposite Gate 1.',
                    'warning' => 'CRITICAL 2024–2026 UPDATE: The old Got Ferry Pier (Bến phà Gót) permanently closed in March 2024. All ferries and the Sun World Cat Hai Cable Car operate adjacent to the new Dong Bai Ferry Terminal (Bến phà Đồng Bài).',
                ],
                'public_bus' => [
                    'name' => 'Cat Ba Express / Good Morning Cat Ba Combined Bus + Speedboat',
                    'fare' => 'Ferry Foot Passenger: 12,000 VND | Dong Bai Speedboat: 50,000–80,000 VND | Hai Phong–Cat Ba Combo: 140,000–200,000 VND | Cable Car: 70,000 VND one-way (140,000 VND round-trip)',
                    'route' => 'Cat Bi Airport (HPH) → Tan Vu Sea Bridge → Dong Bai Ferry Terminal → Cai Vieng Pier → Cat Ba Town.',
                    'frequency' => 'Dong Bai ferries run every 30 mins from 05:30 to 18:30 (25–30 min crossing to Cai Vieng, then 35 min island bus to Cat Ba Town).',
                ],
                'zones' => [
                    [
                        'name' => 'Dong Bai Ferry Terminal & Cat Hai Cable Car (Cat Ba Gateway)',
                        'dist' => '29 km',
                        'time' => '35–40 min',
                        'grab_fare' => '320,000 – 400,000 VND ($13 – $16 USD)',
                        'taxi_fare' => '350,000 – 430,000 VND ($14 – $17 USD)',
                        'bus_fare' => '12,000 VND Dong Bai Ferry ticket after taxi drop-off',
                        'best_choice' => 'GrabCar to Dong Bai Terminal + Ferry/Speedboat',
                    ],
                    [
                        'name' => 'Hai Phong City Center / Opera House / Lach Tray',
                        'dist' => '8 km',
                        'time' => '15–20 min',
                        'grab_fare' => '100,000 – 140,000 VND ($4 – $5.50 USD)',
                        'taxi_fare' => '110,000 – 150,000 VND ($4.50 – $6 USD)',
                        'bus_fare' => 'Bus 18 or GrabCar',
                        'best_choice' => 'GrabCar or Xanh SM',
                    ],
                    [
                        'name' => 'Tuan Chau Marina / Ha Long Bay Cruise Port (via Expressway)',
                        'dist' => '45 km',
                        'time' => '45–55 min',
                        'grab_fare' => '480,000 – 580,000 VND ($19 – $23 USD)',
                        'taxi_fare' => '520,000 – 620,000 VND ($21 – $25 USD)',
                        'bus_fare' => 'Private Transfer via Hai Phong–Ha Long Expressway',
                        'best_choice' => 'GrabCar or Private Cruise Transfer',
                    ],
                ],
            ],
        ],

        'scams' => [
            [
                'id' => 'grab_cancelled',
                'title' => 'The "Grab Cancelled / I Am Your Driver" Switch',
                'severity' => 'Critical',
                'icon' => '!',
                'pattern' => 'A tout approaches you inside the arrivals hall or curbside holding a smartphone with an active Grab screen. They insist: "Your Grab ride was cancelled because of traffic" or "I am your Grab driver, come to my car". They then disable the app or quote 5x the real price upon arrival.',
                'antidote' => 'Never follow anyone inside the terminal. Only board a vehicle whose license plate matches the registration number shown in your Grab app. If your Grab booking were cancelled, your app would notify you directly.',
            ],
            [
                'id' => 'fast_meter',
                'title' => 'Rigged Fast Meter (Đồng hồ nhảy xung)',
                'severity' => 'High',
                'icon' => '!',
                'pattern' => 'Unofficial or counterfeit taxis (painted like Mai Linh or Vinasun with subtle spelling changes like "Mailinh" or "Vinasum") install an electronic pulse accelerator. The fare jumps 50,000 VND every 300 meters.',
                'antidote' => 'Only use the official uniformed dispatcher booths outside the terminal. Ensure the driver turns on the dashboard meter (starting around 10,000–20,000 VND) and that the driver ID card with photo is clearly visible on the dashboard.',
            ],
            [
                'id' => 'note_switch',
                'title' => 'The 500,000 VND vs 20,000 VND Color Switch',
                'severity' => 'High',
                'icon' => '!',
                'pattern' => 'The 500,000 VND note (highest denomination, ~$20 USD) and the 20,000 VND note (~$0.80 USD) share an identical cyan/blue color palette. In dim vehicle lighting, the driver takes your 500k note, quickly drops it between the seats, flashes a 20k note, and angrily demands: "You only gave me 20k!"',
                'antidote' => 'Always separate your notes beforehand. When paying cash, hold the note up, look the driver in the eye, and clearly announce: "Here is five hundred thousand VND" before handing it over.',
            ],
            [
                'id' => 'hotel_closed',
                'title' => '"Your Hotel Is Closed / On Fire" Diversion',
                'severity' => 'Medium',
                'icon' => '!',
                'pattern' => 'During transit from the airport, the driver claims your booked hotel is closed for government inspection, undergoing noisy construction, or burned down yesterday. They offer to take you to a "much better, cheaper" hotel where they pocket a 40% kickback.',
                'antidote' => 'Never accept route deviations. Insist firmly: "Take me to my address, my friend is already waiting for me at reception." Call your hotel reception directly if in doubt.',
            ],
            [
                'id' => 'toll_extortion',
                'title' => 'Inflated Airport Toll Fee (Phí ra cổng)',
                'severity' => 'Medium',
                'icon' => '!',
                'pattern' => 'At the airport exit toll booth, the driver demands 100,000 – 200,000 VND cash from you, claiming it is an "international airport passenger tax".',
                'antidote' => 'The official airport gate toll for standard passenger cars under 9 seats is 9,000–10,000 VND (~$0.35–$0.40 USD; 14,000–15,000 VND for 10–29 seat vans) for the first 10 minutes. On Grab, this toll is automatically added into your digital receipt.',
            ],
        ],

        'essentials' => [
            'currency' => [
                'title' => 'Airport Currency Exchange',
                'rule' => 'Change only $20 – $50 USD at airport booths for immediate bus or cash needs.',
                'detail' => 'Airport bank kiosks (Vietcombank, BIDV, Eximbank) offer fair but slightly wider spreads (2–3% lower). Wait until city center jewelry shops (Phố Hà Trung in Hanoi Old Quarter, Chợ Bến Thành gold shops in HCMC) or official bank branches for the highest market rates.',
                'atm_tip' => 'Airport arrival ATMs (VPBank, ACB, Vietcombank, BIDV) dispense 2,000,000–10,000,000 VND per withdrawal. VPBank charges 0 VND operator fee for foreign cards; Vietcombank, BIDV, and TPBank charge 50,000–66,000 VND (~3%–3.3%). Always choose "WITHOUT CONVERSION" on the ATM screen to avoid dynamic currency conversion (DCC) markups.',
            ],
            'sim' => [
                'title' => 'Airport SIM vs eSIM',
                'rule' => 'Pre-purchase an eSIM online or buy only at official Viettel / Vinaphone airport kiosks.',
                'detail' => 'Ensure the kiosk attendant registers the SIM card with your physical passport scan before you leave the counter. If the SIM is not registered under Decree 163/2024/ND-CP, the telecom provider will deactivate the data service within 48 to 72 hours.',
            ],
        ],
    ];
}

/**
 * Renders the Interactive Airport Transit & Scam Shield Navigator component HTML.
 *
 * Enforces zero H2 tags to prevent TOC pollution.
 *
 * @return string
 */
function vg_render_airport_navigator_html(): string
{
    $data = vg_get_airport_navigator_dataset();
    $airportsJson = esc_attr(wp_json_encode($data['airports']));

    ob_start();
    ?>
    <section class="vg-airport-navigator" id="airport-navigator" data-vg-qr-title="<?php echo esc_attr__('Vietnam Airport Arrival Guide', 'vietnamguide-premium'); ?>" aria-label="<?php esc_attr_e('Vietnam Airport Arrival & Transit Navigator', 'vietnamguide-premium'); ?>" data-airports="<?php echo $airportsJson; ?>">
        <div class="vg-an-header">
            <div class="vg-an-heading-group">
                <span class="vg-an-kicker"><?php esc_html_e('Airport Arrival Guide', 'vietnamguide-premium'); ?></span>
                <div class="vg-an-title" role="heading" aria-level="3"><?php esc_html_e('Vietnam Airport Arrivals Guide', 'vietnamguide-premium'); ?></div>
                <p class="vg-an-subtitle"><?php esc_html_e('Verified taxi fares, Grab pickup zones, airport buses, and arrival tips for Vietnam’s major airports.', 'vietnamguide-premium'); ?></p>
            </div>
            <div class="vg-an-header-actions">
                <button type="button" class="vg-an-btn vg-an-btn-secondary vg-an-copy-btn" id="vg-an-copy-cheat-sheet" aria-label="<?php esc_attr_e('Copy arrival summary to clipboard', 'vietnamguide-premium'); ?>">
                    <span class="vg-an-btn-icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></span>
                    <span class="vg-an-btn-text"><?php esc_html_e('Copy Summary', 'vietnamguide-premium'); ?></span>
                </button>
                <button type="button" class="vg-an-btn vg-an-btn-secondary vg-an-print-btn" data-vg-print aria-label="<?php esc_attr_e('Print arrival guide', 'vietnamguide-premium'); ?>">
                    <span class="vg-an-btn-icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg></span>
                    <span class="vg-an-btn-text"><?php esc_html_e('Print', 'vietnamguide-premium'); ?></span>
                </button>
            </div>
        </div>

        <noscript>
            <div class="vg-airport-noscript-card">
                <p><strong>2026 Vietnam Major Airports Transit Summary (No-JavaScript Reference):</strong></p>
                <p>Interactive airport navigator requires JavaScript. Flat arrival transfer benchmarks:</p>
                <ul>
                    <li><strong>Hanoi Noi Bai (HAN):</strong> Express Bus 86 costs 45,000 VND (Pillar 2, T2); GrabCar to Hoan Kiem costs 280,000–320,000 VND (40 mins).</li>
                    <li><strong>HCMC Tan Son Nhat (SGN):</strong> Electric Bus 109 costs 15,000 VND from Domestic T3 only (05:30–22:30; take free inter-terminal shuttle from T2 Lane B Pillars B12–B16 / T1 B17–B20) to Ben Thanh; Bus 152 serves T2/T1 (0 VND free through Dec 31, 2026 via tap/QR auth; standard 5,000–6,000 VND); GrabCar pickup from Lane B / Lane C, columns 8–12 (T2 International) costs 120,000–180,000 VND (30–50 mins).</li>
                    <li><strong>Da Nang International (DAD):</strong> 3.5 km to downtown; GrabCar to city center costs 70,000–100,000 VND (My Khe Beach: 110,000–150,000 VND); to Hoi An costs 320,000–400,000 VND (45 mins).</li>
                    <li><strong>Cam Ranh / Nha Trang (CXR):</strong> Dat Moi Bus 18 costs 60,000–65,000 VND (65,000 VND full route); GrabCar to Nha Trang costs 320,000–380,000 VND (45 mins).</li>
                    <li><strong>Phu Quoc International (PQC):</strong> 10 km to Duong Dong town; VinBus Routes 17 &amp; 19 run electric shuttles to Duong Dong &amp; Grand World (20,000–50,000 VND since Jan 1, 2026; internal North Island V-shuttles remain free); GrabCar/Xanh SM to Duong Dong costs 140,000–190,000 VND (15–20 mins).</li>
                    <li><strong>Hue Phu Bai T2 (HUI):</strong> 14.5 km to Hue center; Airport Shuttle costs 50,000–60,000 VND; GrabCar/Xanh SM costs 200,000–250,000 VND (25 mins).</li>
                    <li><strong>Da Lat Lien Khuong (DLI):</strong> 30 km to Da Lat Market via Prenn Pass; Airport Shuttle costs 40,000–50,000 VND; Lado Fixed Taxi costs 250,000–300,000 VND (40 mins).</li>
                    <li><strong>Dong Hoi (VDH):</strong> 44 km to Phong Nha town; private car costs 450,000–550,000 VND (50 mins); Public Bus B4 from Dong Hoi center costs 35,000–50,000 VND.</li>
                    <li><strong>Hai Phong Cat Bi (HPH):</strong> 29 km to Dong Bai Ferry Terminal (replaced old Got Pier in March 2024); GrabCar costs 320,000–400,000 VND + 12,000 VND ferry ticket to Cat Ba Island.</li>
                </ul>
            </div>
        </noscript>

        <!-- Airport Selector Chips -->
        <div class="vg-an-airports-bar">
            <span class="vg-an-bar-label" id="vg-an-airport-selector-label"><?php esc_html_e('Select Airport:', 'vietnamguide-premium'); ?></span>
            <div class="vg-an-chips-wrapper" role="tablist" aria-labelledby="vg-an-airport-selector-label">
                <?php
                $chipLabels = [
                    'PQC' => 'Phu Quoc',
                    'HUI' => 'Hue',
                    'DLI' => 'Da Lat',
                    'VDH' => 'Phong Nha',
                    'HPH' => 'Hai Phong & Cat Ba',
                ];
                $first = true;
                foreach ($data['airports'] as $code => $airport) :
                    $activeClass = $first ? ' active' : '';
                    $ariaSelected = $first ? 'true' : 'false';
                    $first = false;
                    $chipCity = $chipLabels[$code] ?? $airport['city'];
                ?>
                    <button type="button" class="vg-an-chip<?php echo $activeClass; ?>" role="tab" aria-selected="<?php echo $ariaSelected; ?>" aria-controls="vg-an-airport-banner" data-airport="<?php echo esc_attr($code); ?>" id="vg-an-chip-<?php echo esc_attr($code); ?>">
                        <span class="vg-an-chip-code"><?php echo esc_html($code); ?></span>
                        <span class="vg-an-chip-city"><?php echo esc_html($chipCity); ?></span>
                    </button>
                <?php endforeach; ?>
            </div>
        </div>

        <!-- Active Airport Quick Banner -->
        <div class="vg-an-airport-banner" id="vg-an-airport-banner" role="tabpanel">
            <div class="vg-an-banner-info">
                <div class="vg-an-banner-top">
                    <span class="vg-an-banner-code" id="vg-an-b-code">HAN</span>
                    <span class="vg-an-banner-name" id="vg-an-b-name">Noi Bai International Airport</span>
                    <span class="vg-an-badge" id="vg-an-b-badge">North Gateway</span>
                </div>
                <div class="vg-an-banner-meta">
                    <span class="vg-an-meta-item">Distance: <strong id="vg-an-b-dist">28–32 km to Hanoi Old Quarter</strong></span>
                    <span class="vg-an-meta-item">Transit: <strong id="vg-an-b-time">40–55 mins</strong></span>
                    <span class="vg-an-meta-item">Toll: <strong id="vg-an-b-toll">9,000–10,000 VND</strong></span>
                </div>
                <div class="vg-an-terminal-note" id="vg-an-b-terminals">
                    T1 (Domestic) & T2 (International) — Free shuttle bus runs between T1 & T2 every 15–20 mins.
                </div>
            </div>
        </div>

        <!-- Module Navigation Tabs -->
        <div class="vg-an-tabs" role="tablist" aria-label="<?php esc_attr_e('Navigator Sections', 'vietnamguide-premium'); ?>">
            <button type="button" class="vg-an-tab active" role="tab" aria-selected="true" aria-controls="vg-panel-fare-calc" data-tab="fare-calc" id="vg-tab-fare-calc">
                <span class="vg-tab-icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg></span>
                <span class="vg-tab-text"><?php esc_html_e('Fair Fares & Options', 'vietnamguide-premium'); ?></span>
            </button>
            <button type="button" class="vg-an-tab" role="tab" aria-selected="false" aria-controls="vg-panel-gate-nav" data-tab="gate-nav" id="vg-tab-gate-nav">
                <span class="vg-tab-icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="3 11 22 2 13 21 11 13 3 11"/></svg></span>
                <span class="vg-tab-text"><?php esc_html_e('Gate-to-Curb Navigator', 'vietnamguide-premium'); ?></span>
            </button>
            <button type="button" class="vg-an-tab" role="tab" aria-selected="false" aria-controls="vg-panel-scam-shield" data-tab="scam-shield" id="vg-tab-scam-shield">
                <span class="vg-tab-icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg></span>
                <span class="vg-tab-text"><?php esc_html_e('Common Scams to Avoid', 'vietnamguide-premium'); ?></span>
            </button>
            <button type="button" class="vg-an-tab" role="tab" aria-selected="false" aria-controls="vg-panel-money-sim" data-tab="money-sim" id="vg-tab-money-sim">
                <span class="vg-tab-icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/></svg></span>
                <span class="vg-tab-text"><?php esc_html_e('Money & SIM Cards', 'vietnamguide-premium'); ?></span>
            </button>
        </div>

        <!-- Tab 1: Fair Fares & Options -->
        <div class="vg-an-panel active" id="vg-panel-fare-calc" role="tabpanel" aria-labelledby="vg-tab-fare-calc">
            <div class="vg-an-zone-selector-bar">
                <label for="vg-an-zone-select" class="vg-an-zone-label"><?php esc_html_e('Select Destination District / Zone:', 'vietnamguide-premium'); ?></label>
                <select id="vg-an-zone-select" class="vg-an-select" aria-label="<?php esc_attr_e('Destination zone', 'vietnamguide-premium'); ?>">
                    <!-- Populated dynamically via JS -->
                </select>
            </div>

            <div class="vg-an-fares-grid" id="vg-an-fares-grid">
                <!-- Card 1: GrabCar -->
                <div class="vg-an-fare-card vg-an-card-grab">
                    <div class="vg-an-card-header">
                        <span class="vg-an-card-badge">Digital App</span>
                        <span class="vg-an-card-title">GrabCar (4–7 Seats)</span>
                    </div>
                    <div class="vg-an-card-price" id="vg-an-price-grab">280,000 – 350,000 VND</div>
                    <div class="vg-an-card-usd" id="vg-an-usd-grab">~$11 – $14 USD</div>
                    <ul class="vg-an-card-features">
                        <li>Fixed upfront price locked on app before booking</li>
                        <li>Toll fee automatically included in digital receipt</li>
                        <li>Cashless payment via credit card (Visa/Mastercard)</li>
                    </ul>
                    <div class="vg-an-card-verdict">Best for: Transparent pricing & solo / couple travelers</div>
                </div>

                <!-- Card 2: Official Metered Taxi -->
                <div class="vg-an-fare-card vg-an-card-taxi">
                    <div class="vg-an-card-header">
                        <span class="vg-an-card-badge">Metered Taxi</span>
                        <span class="vg-an-card-title" id="vg-an-brand-taxi">Mai Linh / Vinasun</span>
                    </div>
                    <div class="vg-an-card-price" id="vg-an-price-taxi">320,000 – 380,000 VND</div>
                    <div class="vg-an-card-usd" id="vg-an-usd-taxi">~$13 – $15 USD</div>
                    <ul class="vg-an-card-features">
                        <li>Queue at official curbside dispatcher booth</li>
                        <li>Always confirm meter is activated at flag fall</li>
                        <li>Driver phone: <strong id="vg-an-phones-taxi">Mai Linh: 1055 / 024.38.333.333</strong></li>
                    </ul>
                    <div class="vg-an-card-verdict">Best for: No active data SIM upon landing</div>
                </div>

                <!-- Card 3: Express Public Bus -->
                <div class="vg-an-fare-card vg-an-card-bus">
                    <div class="vg-an-card-header">
                        <span class="vg-an-card-badge">Public Transit</span>
                        <span class="vg-an-card-title" id="vg-an-name-bus">Express Bus 86</span>
                    </div>
                    <div class="vg-an-card-price" id="vg-an-price-bus">45,000 VND</div>
                    <div class="vg-an-card-usd" id="vg-an-usd-bus">~$1.80 USD / passenger</div>
                    <ul class="vg-an-card-features">
                        <li id="vg-an-route-bus">Stops at Old Quarter & Central Railway Station</li>
                        <li id="vg-an-freq-bus">Every 30–45 mins from 06:15 to 22:00. Dedicated luggage racks &amp; English-speaking attendant.</li>
                        <li>Spacious luggage racks, air conditioned</li>
                    </ul>
                    <div class="vg-an-card-verdict">Best for: Budget travelers with rolling luggage</div>
                </div>
            </div>

            <!-- Grab Pickup Location Callout -->
            <div class="vg-an-pickup-callout" id="vg-an-pickup-callout">
                <div class="vg-an-callout-icon" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg></div>
                <div class="vg-an-callout-content">
                    <strong class="vg-an-callout-title"><?php esc_html_e('Exact Grab Pickup Point:', 'vietnamguide-premium'); ?></strong>
                    <p id="vg-an-pickup-text"><?php esc_html_e('Exit T2 ground floor arrivals, cross pedestrian crosswalk to Outer Island Lane 2 / Lane 3 (between Columns 10 and 14).', 'vietnamguide-premium'); ?></p>
                    <div class="vg-an-callout-alert" id="vg-an-pickup-warning">
                        <?php esc_html_e('Advisory: Never accept rides from individuals inside the terminal hall shouting "Grab, Grab". Genuine drivers must remain with their vehicles.', 'vietnamguide-premium'); ?>
                    </div>
                </div>
            </div>
        </div>

        <!-- Tab 2: Gate-to-Curb Step Navigator -->
        <div class="vg-an-panel" id="vg-panel-gate-nav" role="tabpanel" aria-labelledby="vg-tab-gate-nav" hidden>
            <div class="vg-an-steps-container">
                <div class="vg-an-step-item">
                    <div class="vg-an-step-marker">1</div>
                    <div class="vg-an-step-content">
                        <div class="vg-an-step-title"><?php esc_html_e('Immigration Clearance & Baggage Reclaim', 'vietnamguide-premium'); ?></div>
                        <p><?php esc_html_e('Present passport, printed E-visa, and boarding pass at Immigration. Once cleared, head down to the baggage carousels. Verify your baggage claim tag before exiting.', 'vietnamguide-premium'); ?></p>
                    </div>
                </div>

                <div class="vg-an-step-item">
                    <div class="vg-an-step-marker">2</div>
                    <div class="vg-an-step-content">
                        <div class="vg-an-step-title"><?php esc_html_e('Customs & Arrivals Hall Exit', 'vietnamguide-premium'); ?></div>
                        <p><?php esc_html_e('Walk through Green Customs channel (nothing to declare). As sliding doors open into the public arrivals hall, you will see money changers, SIM kiosks, and crowds of greeters.', 'vietnamguide-premium'); ?></p>
                    </div>
                </div>

                <div class="vg-an-step-item">
                    <div class="vg-an-step-marker">3</div>
                    <div class="vg-an-step-content">
                        <div class="vg-an-step-title"><?php esc_html_e('Essential Needs: SIM & Small Cash (2 Minutes)', 'vietnamguide-premium'); ?></div>
                        <p><?php esc_html_e('If you do not have an active eSIM, visit an official Viettel or Vinaphone desk. Withdraw 1,000,000–2,000,000 VND from an ATM or exchange $30–$50 USD for immediate cash.', 'vietnamguide-premium'); ?></p>
                    </div>
                </div>

                <div class="vg-an-step-item">
                    <div class="vg-an-step-marker">4</div>
                    <div class="vg-an-step-content">
                        <div class="vg-an-step-title"><?php esc_html_e('Connecting With Your Vehicle Outside', 'vietnamguide-premium'); ?></div>
                        <p id="vg-an-step4-detail"><?php esc_html_e('Do not stop for greeters inside. Walk completely outside into the fresh air. For Grab: cross to Lane 2/3. For metered taxi: turn left to the official queue.', 'vietnamguide-premium'); ?></p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Tab 3: Common Scams & Red Flags -->
        <div class="vg-an-panel" id="vg-panel-scam-shield" role="tabpanel" aria-labelledby="vg-tab-scam-shield" hidden>
            <div class="vg-an-scam-intro">
                <p><?php esc_html_e('Vietnam is generally safe, but tired arrivals at airports are a common target for overcharging. Here are the 5 most common airport taxi scams and how to avoid them.', 'vietnamguide-premium'); ?></p>
            </div>

            <div class="vg-an-scams-accordion">
                <?php foreach ($data['scams'] as $index => $scam) : ?>
                    <details class="vg-an-scam-item" id="vg-an-scam-<?php echo esc_attr($scam['id']); ?>" <?php echo $index === 0 ? 'open' : ''; ?>>
                        <summary class="vg-an-scam-summary">
                            <span class="vg-an-scam-icon" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg></span>
                            <span class="vg-an-scam-title-text"><?php echo esc_html($scam['title']); ?></span>
                            <span class="vg-an-scam-badge-sev"><?php echo esc_html($scam['severity']); ?></span>
                        </summary>
                        <div class="vg-an-scam-body">
                            <div class="vg-an-scam-pattern">
                                <strong><?php esc_html_e('What happens:', 'vietnamguide-premium'); ?></strong>
                                <p><?php echo esc_html($scam['pattern']); ?></p>
                            </div>
                            <div class="vg-an-scam-antidote">
                                <strong><?php esc_html_e('How to avoid it:', 'vietnamguide-premium'); ?></strong>
                                <p><?php echo esc_html($scam['antidote']); ?></p>
                            </div>
                        </div>
                    </details>
                <?php endforeach; ?>
            </div>
        </div>

        <!-- Tab 4: Money & SIM Cards -->
        <div class="vg-an-panel" id="vg-panel-money-sim" role="tabpanel" aria-labelledby="vg-tab-money-sim" hidden>
            <div class="vg-an-essentials-grid">
                <div class="vg-an-essential-box">
                    <div class="vg-an-essential-head">
                        <span class="vg-an-essential-icon" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/></svg></span>
                        <div class="vg-an-essential-title" role="heading" aria-level="3"><?php echo esc_html($data['essentials']['currency']['title']); ?></div>
                    </div>
                    <div class="vg-an-essential-rule">
                        <strong>Key tip:</strong> <?php echo esc_html($data['essentials']['currency']['rule']); ?>
                    </div>
                    <p><?php echo esc_html($data['essentials']['currency']['detail']); ?></p>
                    <div class="vg-an-essential-tip">
                        Note — <?php echo esc_html($data['essentials']['currency']['atm_tip']); ?>
                    </div>
                </div>

                <div class="vg-an-essential-box">
                    <div class="vg-an-essential-head">
                        <span class="vg-an-essential-icon" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/></svg></span>
                        <div class="vg-an-essential-title" role="heading" aria-level="3"><?php echo esc_html($data['essentials']['sim']['title']); ?></div>
                    </div>
                    <div class="vg-an-essential-rule">
                        <strong>Key tip:</strong> <?php echo esc_html($data['essentials']['sim']['rule']); ?>
                    </div>
                    <p><?php echo esc_html($data['essentials']['sim']['detail']); ?></p>
                    <div class="vg-an-essential-tip">
                        Note — <?php esc_html_e('Viettel has the strongest coverage across remote mountainous regions (Ha Giang, Pu Luong, Sa Pa). Vinaphone is optimal for major metropolitan cities and island resorts.', 'vietnamguide-premium'); ?>
                    </div>
                </div>
            </div>
        </div>

        <!-- Viral Social & Deep-Link Sharing Bar -->
        <div class="vg-tool-share-bar">
            <span class="vg-share-label"><?php esc_html_e('Share Airport Guide:', 'vietnamguide-premium'); ?></span>
            <button type="button" class="vg-btn-share" id="vg-an-share-link">
                <span><?php esc_html_e('Copy Airport Link', 'vietnamguide-premium'); ?></span>
            </button>
            <a href="#" class="vg-btn-share vg-btn-share--wa" id="vg-an-share-wa" target="_blank" rel="noopener noreferrer">
                <span>WhatsApp</span>
            </a>
            <a href="#" class="vg-btn-share vg-btn-share--tg" id="vg-an-share-tg" target="_blank" rel="noopener noreferrer">
                <span>Telegram</span>
            </a>
            <button type="button" class="vg-btn-share vg-btn-share--qr" id="vg-an-share-qr" aria-label="<?php esc_attr_e('Show QR code for mobile', 'vietnamguide-premium'); ?>">
                <span><?php esc_html_e('QR to Phone', 'vietnamguide-premium'); ?></span>
            </button>
        </div>

        <!-- Cross-Tool Synergy & Next Steps Bridge -->
        <div class="vg-an-next-steps vg-tool-synergy-bar">
            <span class="vg-an-steps-kicker"><?php esc_html_e('More Planning Tools', 'vietnamguide-premium'); ?></span>
            <div class="vg-an-steps-grid">
                <a href="<?php echo esc_url(home_url('/plan/vietnam-evisa/')); ?>" class="vg-an-step-link vg-synergy-bridge">
                    <span class="vg-an-step-icon" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg></span>
                    <span class="vg-an-step-title"><?php esc_html_e('Visa & E-Visa Checker', 'vietnamguide-premium'); ?></span>
                    <span class="vg-an-step-desc"><?php esc_html_e('Check entry rules & avoid agency markups', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-travel-cost/')); ?>" class="vg-an-step-link vg-synergy-bridge">
                    <span class="vg-an-step-icon" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="8" y1="11" x2="10" y2="11"/><line x1="14" y1="11" x2="16" y2="11"/><line x1="8" y1="16" x2="10" y2="16"/><line x1="14" y1="16" x2="16" y2="16"/></svg></span>
                    <span class="vg-an-step-title"><?php esc_html_e('Travel Cost Calculator', 'vietnamguide-premium'); ?></span>
                    <span class="vg-an-step-desc"><?php esc_html_e('Estimate daily and total trip budgets', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/best-time-to-visit-vietnam/')); ?>" class="vg-an-step-link vg-synergy-bridge">
                    <span class="vg-an-step-icon" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/></svg></span>
                    <span class="vg-an-step-title"><?php esc_html_e('Weather & Best Time to Visit', 'vietnamguide-premium'); ?></span>
                    <span class="vg-an-step-desc"><?php esc_html_e('Compare North, Central, and South rain seasons', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/itineraries/')); ?>" class="vg-an-step-link vg-synergy-bridge">
                    <span class="vg-an-step-icon" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/></svg></span>
                    <span class="vg-an-step-title"><?php esc_html_e('Itinerary Finder', 'vietnamguide-premium'); ?></span>
                    <span class="vg-an-step-desc"><?php esc_html_e('Filter routes from 7 to 21 days', 'vietnamguide-premium'); ?></span>
                </a>
                <a href="<?php echo esc_url(home_url('/plan/vietnam-first-trip-planning-checklist/')); ?>" class="vg-an-step-link vg-synergy-bridge">
                    <span class="vg-an-step-icon" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg></span>
                    <span class="vg-an-step-title"><?php esc_html_e('Packing Checklist', 'vietnamguide-premium'); ?></span>
                    <span class="vg-an-step-desc"><?php esc_html_e('24-item gear & document checklist saved in your browser', 'vietnamguide-premium'); ?></span>
                </a>
            </div>
        </div>

        <div id="vg-an-aria-status" class="screen-reader-text" role="status" aria-live="polite" aria-atomic="true"></div>
    </section>

    <!-- Vanilla Client-Side Controller -->

    <?php
    return (string) ob_get_clean();
}

function vg_get_airport_navigator_slugs(): array
{
    return [
        'vietnam-airport-arrival-checklist',
        'transport-within-vietnam',
        'safety-and-scams-in-vietnam',
        'safety-scams-vietnam',
        'hanoi-airport-to-old-quarter',
        'saigon-airport-to-district-1',
        'long-thanh-vs-tan-son-nhat-airport-guide',
        'ho-chi-minh-city-airport-to-district-1',
        'da-nang-airport-to-hoi-an',
        'da-nang-airport-to-hoi-an-transfer',
        'cam-ranh-airport-to-nha-trang',
        'phu-quoc-airport-to-duong-dong-resorts',
        'phu-bai-airport-to-hue',
        'lien-khuong-airport-to-da-lat',
        'cat-bi-airport-to-hai-phong-cat-ba',
        'domestic-flights-in-vietnam',
        'domestic-flights-in-vietnam-guide',
        'vietnam-domestic-flights-guide',
        'apps-for-vietnam-travel',
        'vietnam-travel-apps',
        'sim-esim-vietnam',
        'vietnam-sim-card-airport-vs-city',
        'grab-taxi-scams-vietnam',
        'grab-in-vietnam-guide',
        'getting-around-vietnam',
        'hanoi-to-ha-long-bay-transport-guide',
        'da-nang-to-hoi-an-transport-guide',
        'hue-to-hoi-an-transport-guide',
        'hanoi-to-ninh-binh-transport-guide',
        'hanoi-to-sapa-transport-guide',
    ];
}

/**
 * Register shortcode [vg_airport_navigator].
 */
add_shortcode('vg_airport_navigator', static function (): string {
    if (function_exists('vg_enqueue_toolkit_style')) {
        vg_enqueue_toolkit_style('airport-navigator');
    }
    return vg_render_airport_navigator_html();
});

/**
 * Injects the Airport Navigator automatically on relevant travel planning guides.
 *
 * Enforces hero group guard and post ID idempotence guard to protect single-pass rendering.
 *
 * @param string $content
 * @return string
 */
function vg_inject_airport_navigator_on_page(string $content): string
{
    if (! is_singular() && ! is_page()) {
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
    $airportSlugs = vg_get_airport_navigator_slugs();

    $isTargetPage = in_array($currentSlug, $airportSlugs, true)
        || is_page('vietnam-airport-arrival-checklist')
        || is_page('plan/vietnam-airport-arrival-checklist')
        || (is_singular('page') && get_post_field('post_name') === 'vietnam-airport-arrival-checklist')
        || is_page('transport-within-vietnam')
        || is_page('plan/transport-within-vietnam')
        || (is_singular('page') && get_post_field('post_name') === 'transport-within-vietnam')
        || is_page('safety-and-scams-in-vietnam')
        || is_page('plan/safety-and-scams-in-vietnam')
        || (is_singular('page') && get_post_field('post_name') === 'safety-and-scams-in-vietnam');

    if (! $isTargetPage) {
        return $content;
    }

    if (has_shortcode($content, 'vg_airport_navigator') || strpos($content, 'vg-airport-navigator') !== false) {
        return $content;
    }

    if ($postId) {
        $injectedPosts[$postId] = true;
    }

    $navigatorHtml = vg_render_airport_navigator_html();

    return $navigatorHtml . "\n\n" . $content;
}
add_filter('the_content', 'vg_inject_airport_navigator_on_page', 20);
