<?php
if (! defined('ABSPATH')) { exit; }
function vg_home_url(string $path): string { return home_url('/' . trim($path, '/') . '/'); }
function vg_homepage_data(): array
{
    return [
        'navigation' => [
            ['label' => 'Plan', 'url' => vg_home_url('plan')],
            ['label' => 'Destinations', 'url' => vg_home_url('destinations')],
            ['label' => 'Itineraries', 'url' => vg_home_url('itineraries')],
            ['label' => 'Compare', 'url' => vg_home_url('compare')],
            ['label' => 'Costs', 'url' => vg_home_url('plan/vietnam-travel-cost')],
        ],
        'trip_lengths' => [
            ['label' => '7 days', 'url' => vg_home_url('itineraries/7-days-in-vietnam')],
            ['label' => '10 days', 'url' => vg_home_url('itineraries/10-days-in-vietnam')],
            ['label' => '14 days', 'url' => vg_home_url('itineraries/14-days-in-vietnam')],
            ['label' => '21 days', 'url' => vg_home_url('itineraries/21-days-in-vietnam')],
        ],
        'travel_styles' => [
            ['label' => 'First trip', 'url' => vg_home_url('plan/vietnam-travel-guide')],
            ['label' => 'Food', 'url' => vg_home_url('plan/vietnam-food-safety-street-food-etiquette')],
            ['label' => 'Beach', 'url' => vg_home_url('destinations/best-beaches-in-vietnam')],
            ['label' => 'Family', 'url' => vg_home_url('itineraries/vietnam-family-travel-guide')],
            ['label' => 'Upscale', 'url' => vg_home_url('destinations/con-dao-travel-guide')],
        ],
        'itineraries' => [
            ['eyebrow' => 'One week', 'title' => '7 Days: Northern Vietnam Highlights', 'fit' => 'Hanoi, Ninh Binh, and Ha Long or Lan Ha Bay without wasting days on flights.', 'url' => vg_home_url('itineraries/7-days-in-vietnam')],
            ['eyebrow' => 'First trip', 'title' => '10 Days: North, Central, and South', 'fit' => 'A clear first-time route across the main highlights without rushing every day.', 'url' => vg_home_url('itineraries/10-days-in-vietnam')],
            ['eyebrow' => 'Slower pace', 'title' => '14 Days: Two Weeks Across Vietnam', 'fit' => 'Extra time in each stop, fewer flights, and room for day trips.', 'url' => vg_home_url('itineraries/14-days-in-vietnam')],
            ['eyebrow' => 'One region', 'title' => 'North, Central, or South Only', 'fit' => 'Ideal for shorter trips when you want to see one area well instead of crossing the whole country.', 'url' => vg_home_url('compare/north-central-south-vietnam')],
        ],
        'destinations' => [
            ['title' => 'Hanoi', 'best_for' => 'Street food, historic lanes, and easy airport arrival via Bus 86 (45,000 VND).', 'skip_if' => 'Quiet beach resorts are your top priority.', 'url' => vg_home_url('destinations/hanoi-travel-guide')],
            ['title' => 'Hoi An', 'best_for' => 'Walkable old town (120,000 VND 5-site ticket), tailors, and nearby beaches.', 'skip_if' => 'You prefer a fast-paced big city.', 'url' => vg_home_url('destinations/best-things-to-do-in-hoi-an')],
            ['title' => 'Ninh Binh', 'best_for' => 'Limestone cliffs and Trang An boat rides (300,000 VND) without booking an overnight cruise.', 'skip_if' => 'Early mornings and countryside transfers sound tiring.', 'url' => vg_home_url('destinations/ninh-binh-travel-guide')],
            ['title' => 'Cat Ba', 'best_for' => 'An island base reached by the Dong Bai – Cai Vieng ferry (12,000 VND) with direct Lan Ha Bay trips.', 'skip_if' => 'Your main goal is an overnight Ha Long Bay cruise.', 'url' => vg_home_url('destinations/cat-ba-travel-guide')],
            ['title' => 'Ha Long Bay', 'best_for' => 'The classic limestone bay, 2.5 hours from Hanoi on the CT04/CT06 expressway.', 'skip_if' => 'Busy cruise piers put you off.', 'url' => vg_home_url('destinations/ha-long-bay-travel-guide')],
            ['title' => 'Phu Quoc', 'best_for' => 'Easy beach resorts and a 30-day island visa exemption when flying into PQC.', 'skip_if' => 'Historic old towns matter more than beach time.', 'url' => vg_home_url('destinations/phu-quoc-travel-guide')],
        ],
        'comparisons' => [
            ['title' => 'Ha Long Bay vs Lan Ha Bay', 'verdict' => 'Compare classic Ha Long cruise routes with quieter boat trips from Cat Ba.', 'url' => vg_home_url('compare/ha-long-bay-vs-lan-ha-bay')],
            ['title' => 'Da Nang vs Hoi An', 'verdict' => 'Choose between Da Nang\'s beach and airport convenience or Hoi An\'s walkable old town (30 km apart).', 'url' => vg_home_url('compare/da-nang-vs-hoi-an')],
            ['title' => 'North vs Central vs South', 'verdict' => 'Pick the best region for your travel dates before planning a cross-country route.', 'url' => vg_home_url('compare/north-central-south-vietnam')],
        ],
        'essentials' => [
            ['title' => 'Airport arrivals', 'meta' => 'Official taxi ranks, GrabCar pickup lanes, Bus 86/109 fares, and arrival steps at 9 airports.', 'url' => vg_home_url('plan/vietnam-airport-arrival-checklist')],
            ['title' => 'Money, cash & ATMs', 'meta' => 'Zero-fee ATM banks, card acceptance, cash tips, and avoiding poor airport exchange counters.', 'url' => vg_home_url('plan/money-cash-cards-atms')],
            ['title' => 'Where to stay', 'meta' => 'Choose the right neighborhood in Hanoi, Hoi An, Da Nang, and Ho Chi Minh City before booking.', 'url' => vg_home_url('plan/where-to-stay-in-vietnam-base-decisions')],
            ['title' => 'SIM cards & eSIMs', 'meta' => 'Viettel and Vinaphone 4G/5G tourist data plans (150,000–350,000 VND) and where to buy them.', 'url' => vg_home_url('plan/sim-esim-vietnam')],
            ['title' => 'Getting around', 'meta' => 'Domestic flights, North–South sleeper trains (SE1–SE4), and expressway buses.', 'url' => vg_home_url('plan/transport-within-vietnam')],
            ['title' => 'Safety & scams', 'meta' => 'How to check airport taxis, avoid ATM fee traps, and stay safe day to day.', 'url' => vg_home_url('plan/safety-scams-vietnam')],
        ],
    ];
}
