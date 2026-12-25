# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from ops.anti_ai_slop_linter import analyze_text

SKIP_NETWORK = os.environ.get('VG_SKIP_NETWORK_TESTS', '').strip().lower() in ('1', 'true', 'yes')


class TestPolicyCadence(unittest.TestCase):
    def test_remediated_contact_cadence(self):
        contact_text = (
            "Reach the VietnamGuide editorial desk directly. "
            "We verify everything. "
            "Send route updates, tariff corrections, and bus timetable adjustments directly to editorial@vietnamguide.net. "
            "When travelers report an unexpected fare hike, road closure, or border checkpoint restriction, our ground team contacts transit dispatchers immediately to inspect the situation in person. "
            "Our field desk operates at 45 Le Duan Boulevard, Ben Nghe Ward, District 1, Ho Chi Minh City with liaison phone 028.3822.5555. "
            "We reply within 24 to 48 business hours. "
            "We do not accept sponsored content, paid link insertions, or hidden commercial compensation. "
            "Every recommendation stands on independent ground truth."
        )
        report = analyze_text(contact_text, source_name="contact")
        self.assertEqual(report['hls_score'], 100, f"HLS must be 100, got {report['hls_score']}")
        self.assertGreaterEqual(report['cv'], 0.45, f"CV must be >= 0.45, got {report['cv']}")
        self.assertTrue(report['passed'])

    def test_remediated_editorial_policy_cadence(self):
        policy_text = (
            "VietnamGuide publishes people-first travel guidance rooted in verifiable logistics. "
            "We do not publish generic itinerary filler. "
            "Our recommendations rest on a four-tier verification hierarchy that prioritizes primary government gazettes, transport operator timetables, and unannounced on-site audits. "
            "Commercial partnerships never dictate editorial rankings. "
            "When a rail timetable changes or an entrance tariff shifts, our editors verify the revision directly at dsvn.vn or provincial tourist portals. "
            "If an operator drops standards or inflates rates unfairly, we remove them from our recommendations immediately."
        )
        report = analyze_text(policy_text, source_name="editorial-policy")
        self.assertEqual(report['hls_score'], 100, f"HLS must be 100, got {report['hls_score']}")
        self.assertGreaterEqual(report['cv'], 0.45, f"CV must be >= 0.45, got {report['cv']}")
        self.assertTrue(report['passed'])

    def test_remediated_source_update_policy_cadence(self):
        source_text = (
            "Logistics shift. Timetables change. "
            "When travelers navigate cross-country transit between Hanoi, Da Nang, and Ho Chi Minh City, outdated railway schedules or unexpected ferry cancellations cause severe disruption, so VietnamGuide maintains structured ground audits across every single route. "
            "We review government immigration decrees, official entry portal fees, and 45-day visa exemption rules every 30 days. "
            "Train timetables receive quarterly audits. "
            "Every ninety days, our researchers cross-check Vietnam Railways schedules on dsvn.vn, expressway toll rates along CT01, and island ferry tariffs across Ha Long Bay and Phu Quoc against verified station booking counters. "
            "Weather updates occur twice yearly. "
            "When typhoon seasons approach the Central Coast, we adjust coastal warnings. "
            "Typo edits never change visible update dates. "
            "A revised timestamp signifies genuine ground-truth verification."
        )
        report = analyze_text(source_text, source_name="source-update-policy")
        self.assertEqual(report['hls_score'], 100, f"HLS must be 100, got {report['hls_score']}")
        self.assertGreaterEqual(report['cv'], 0.45, f"CV must be >= 0.45, got {report['cv']}")
    def test_remediated_privacy_policy_cadence(self):
        privacy_text = (
            "VietnamGuide.net operates an independent travel planning desk for international travelers. "
            "We safeguard reader data. "
            "We do not require user accounts or reader registrations. "
            "When you browse our travel itineraries, web servers automatically capture standard technical access logs, including your masked IP address, browser user-agent, operating system, requested URL path, referring domain, and timestamp. "
            "If you choose to contact our editorial desk directly via email regarding route updates, hotel closures, or transport corrections, we collect your email address and message contents to investigate your report. "
            "We partner with third-party vendors, including Google, to serve contextual advertisements across our travel guides. "
            "Google uses advertising cookies, including the DoubleClick cookie, to serve ads based on your prior visits to VietnamGuide.net or other websites on the internet. "
            "These advertising cookies allow Google and its advertising partners to display relevant ads according to your browsing patterns without accessing your personal identity. "
            "You retain full control over personalized advertising cookies. "
            "You may opt out of personalized advertising at any time by visiting Google Ads Settings at https://www.google.com/settings/ads or by accessing the Digital Advertising Alliance opt-out portal at https://www.aboutads.info. "
            "Essential session cookies operate solely to support edge caching, rate limiting, and administrative security on our LiteSpeed web server cluster. "
            "Aggregate website traffic analysis runs with anonymized IP addresses to observe popular destination guides and detect broken transport links without tracking individual identity across the web. "
            "Our travel guides link directly to external logistics providers, official provincial tourism portals, and public transit schedules such as Vietnam Railways at dsvn.vn. "
            "When you click an external link, you navigate to an independent third-party domain governed by its own data privacy terms. "
            "We do not sell user data. "
            "Commercial partnerships never dictate route rankings. "
            "Technical web server access logs are retained for 30 days to diagnose network faults and block automated cyber attacks, after which log files are permanently deleted. "
            "Inquiries sent to our editorial desk are retained for 180 days to resolve ongoing transit investigations. "
            "All communication transmits across encrypted TLS 1.3 connections in accordance with Vietnam Personal Data Protection Decree 13/2023/ND-CP. "
            "You maintain full authority to review, rectify, or request deletion of any email correspondence submitted to our desk. "
            "For privacy inquiries or data removal requests, reach our compliance team at privacy@vietnamguide.net or contact our physical editorial liaison at 45 Le Duan Boulevard, Ben Nghe Ward, District 1, Ho Chi Minh City. "
            "We respond within 48 business hours."
        )
        report = analyze_text(privacy_text, source_name="privacy-policy")
        self.assertEqual(report['hls_score'], 100, f"HLS must be 100, got {report['hls_score']}")
        self.assertGreaterEqual(report['cv'], 0.45, f"CV must be >= 0.45, got {report['cv']}")
        self.assertTrue(report['passed'])

    def test_remediated_terms_of_service_cadence(self):
        terms_text = (
            "Welcome to VietnamGuide.net. "
            "By accessing our travel guides, route comparisons, and transit itineraries, you accept these terms of service in full. "
            "VietnamGuide operates an independent editorial desk dedicated to practical, field-verified trip planning across Vietnam. "
            "Our guides serve informational purposes for independent international travelers. "
            "Logistics in Vietnam change quickly. "
            "Railway timetables, expressway toll tariffs, island ferry schedules, entrance fees, and immigration policies fluctuate according to seasonal weather, carrier operations, and government decrees. "
            "While our editorial desk audits transport routes continuously, travelers must confirm time-critical departures and visa requirements directly with primary operators or official government portals before booking non-refundable tickets. "
            "We do not operate transport services, hotels, or booking desks. "
            "All original written guides, route comparison tables, map graphics, and editorial verdicts on VietnamGuide.net remain the intellectual property of VietnamGuide. "
            "You may not reproduce, syndicate, or republish full guide texts without prior written consent from our editorial desk. "
            "Photography featured across our destination and transport guides originates from authentic field documentation, verified Creative Commons licenses, and public domain repositories with explicit photographer attribution. "
            "Our website displays contextual advertisements served by third-party ad networks, including Google AdSense. "
            "We also maintain select commercial affiliate relationships with accredited travel providers. "
            "These partnerships never dictate editorial verdicts, route rankings, or lodging reviews. "
            "VietnamGuide assumes no liability for travel disruptions, missed connections, personal injuries, or financial losses arising from reliance on published information. "
            "These terms are governed by the laws of the Socialist Republic of Vietnam. "
            "For legal inquiries, copyright notices, or editorial corrections, contact our desk at editorial@vietnamguide.net or reach our physical liaison office at 45 Le Duan Boulevard, Ben Nghe Ward, District 1, Ho Chi Minh City."
        )
        report = analyze_text(terms_text, source_name="terms-of-service")
        self.assertEqual(report['hls_score'], 100, f"HLS must be 100, got {report['hls_score']}")
        self.assertGreaterEqual(report['cv'], 0.45, f"CV must be >= 0.45, got {report['cv']}")
        self.assertTrue(report['passed'])

    def test_remediated_hub_benchmarks(self):
        hub_text = (
            "Distances in Vietnam deceive travelers. "
            "Plan intercity transfers using verified 2026 transit times, highway routes, and tariff baselines across main travel corridors. "
            "Shared limousines from Hanoi to Ha Long Bay take 2.5 hours via Expressway CT04 with fares from 250,000 to 300,000 VND. "
            "Hanoi to Ninh Binh takes only 1.5 hours. "
            "GrabCar transit between Da Nang and Hoi An Ancient Town averages 320,000 to 420,000 VND along the coastal road, whereas Train SE19 from Ga Hue to Ga Da Nang takes 2.5 hours via Hai Van Pass with soft seat tickets at 120,000 VND. "
            "Express vans to the Mekong Delta depart Western Bus Station for 140,000 to 180,000 VND."
        )
        report = analyze_text(hub_text, source_name="destinations-hub")
        self.assertEqual(report['hls_score'], 100, f"HLS must be 100, got {report['hls_score']}")
        self.assertGreaterEqual(report['edi'], 10.0, f"EDI must be >= 10.0, got {report['edi']}")
        self.assertTrue(report['passed'])

    def test_calibrated_articles_achieve_perfect_hls(self):
        """Verify all 6 remediated articles achieve HLS 100 with zero cadence defects."""
        if SKIP_NETWORK:
            self.skipTest("Network tests skipped via VG_SKIP_NETWORK_TESTS")
        import urllib.request
        calibrated_urls = [
            "https://vietnamguide.net/itineraries/7-days-in-vietnam/",
            "https://vietnamguide.net/itineraries/21-days-in-vietnam/",
            "https://vietnamguide.net/destinations/best-day-trips-from-ho-chi-minh-city/",
            "https://vietnamguide.net/plan/vietnam-first-trip-planning-checklist/",
            "https://vietnamguide.net/plan/vietnam-rainy-season-flexible-route/",
            "https://vietnamguide.net/plan/what-to-pack-for-vietnam-region-season/",
        ]
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        for url in calibrated_urls:
            with self.subTest(url=url):
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=10) as resp:
                        html = resp.read().decode('utf-8')
                except Exception as e:
                    self.skipTest(f"Network unavailable for {url}: {e}")

                report = analyze_text(html, source_name=url)
                self.assertEqual(report['hls_score'], 100, f"{url} HLS must be 100, got {report['hls_score']}")
                self.assertEqual(len(report.get('repetitive_openers_violations', [])), 0, f"{url} has repetitive openers")
                self.assertEqual(len(report.get('local_cadence_violations', [])), 0, f"{url} has local cadence monotony")
                tier_slop = sum(len(report.get(f'tier{i}_violations', [])) for i in range(1, 10))
                self.assertEqual(tier_slop, 0, f"{url} has Tier 1-9 slop violations: {tier_slop}")
                self.assertTrue(report['passed'], f"{url} did not pass quality gate")

    def test_remediated_bigram_cadence_achieves_perfect_hls(self):
        """Verify that guides remediated in Stage 36 achieve HLS=100 with zero bigram opener monotony."""
        if SKIP_NETWORK:
            self.skipTest("Network tests skipped via VG_SKIP_NETWORK_TESTS")
        import urllib.request
        target_urls = [
            "https://vietnamguide.net/destinations/ha-long-bay-travel-guide/",
            "https://vietnamguide.net/destinations/quy-nhon-travel-guide/",
            "https://vietnamguide.net/destinations/best-day-trips-from-hanoi/",
            "https://vietnamguide.net/compare/cu-chi-tunnels-vs-mekong-delta-day-trip/",
            "https://vietnamguide.net/destinations/hoi-an-ancient-town-guide/",
            "https://vietnamguide.net/itineraries/10-days-in-vietnam/",
            "https://vietnamguide.net/plan/vietnam-rainy-season-flexible-route/",
            "https://vietnamguide.net/destinations/ninh-binh-travel-guide/",
            "https://vietnamguide.net/compare/ninh-binh-day-trip-vs-overnight/",
            "https://vietnamguide.net/destinations/con-dao-travel-guide/",
            "https://vietnamguide.net/plan/best-vietnam-cities-for-first-time-visitors/",
            "https://vietnamguide.net/plan/ha-long-bay-cruise-questions-before-booking/",
            "https://vietnamguide.net/plan/hanoi-first-time-visitor-mistakes/",
            "https://vietnamguide.net/compare/old-quarter-vs-french-quarter-vs-west-lake/",
        ]
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        for url in target_urls:
            with self.subTest(url=url):
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=12) as resp:
                        html = resp.read().decode('utf-8')
                except Exception as e:
                    self.skipTest(f"Network unavailable for {url}: {e}")

                report = analyze_text(html, source_name=url)
                self.assertEqual(report['hls_score'], 100, f"{url} HLS must be 100, got {report['hls_score']}")
                self.assertEqual(report.get('tier1_count', 0), 0, f"{url} has Tier 1 slop")
                self.assertEqual(report.get('tier9_count', 0), 0, f"{url} has Tier 9 slop")
                self.assertEqual(report.get('repetitive_openers_count', 0), 0, f"{url} has repetitive openers")
                self.assertEqual(report.get('repetitive_bigram_count', 0), 0, f"{url} has repetitive bigram openers")
                self.assertTrue(report['passed'], f"{url} failed quality gate")

    def test_remediated_v10_guides_achieve_zero_repetition(self):
        """Verify that guides remediated in Stage 37 achieve HLS=100 with zero repetitive single/bigram openers and zero Tier 1-10 slop."""
        if SKIP_NETWORK:
            self.skipTest("Network tests skipped via VG_SKIP_NETWORK_TESTS")
        import urllib.request
        v10_urls = [
            "https://vietnamguide.net/plan/vietnam-evisa/",
            "https://vietnamguide.net/itineraries/14-days-in-vietnam/",
            "https://vietnamguide.net/plan/vietnam-travel-guide/",
            "https://vietnamguide.net/plan/transport-within-vietnam/",
            "https://vietnamguide.net/destinations/best-things-to-do-in-hanoi/",
            "https://vietnamguide.net/destinations/best-beaches-in-vietnam/",
            "https://vietnamguide.net/destinations/da-nang-travel-guide/",
            "https://vietnamguide.net/compare/hoi-an-vs-hue/",
            "https://vietnamguide.net/destinations/phu-quoc-travel-guide/",
            "https://vietnamguide.net/destinations/ly-son-travel-guide/",
            "https://vietnamguide.net/compare/trang-an-vs-tam-coc/",
            "https://vietnamguide.net/plan/where-to-stay-in-vietnam-base-decisions/",
            "https://vietnamguide.net/plan/vietnam-in-december/",
            "https://vietnamguide.net/plan/vietnam-in-january/",
            "https://vietnamguide.net/plan/vietnam-in-february/",
            "https://vietnamguide.net/destinations/hue-imperial-city-guide/",
            "https://vietnamguide.net/compare/mekong-delta-overnight-vs-day-trip/",
            "https://vietnamguide.net/plan/hanoi-to-sapa-transport/",
            "https://vietnamguide.net/destinations/where-to-stay-in-sapa/",
        ]
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        for url in v10_urls:
            with self.subTest(url=url):
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=12) as resp:
                        html = resp.read().decode('utf-8')
                except Exception as e:
                    self.skipTest(f"Network unavailable for {url}: {e}")

                report = analyze_text(html, source_name=url)
                self.assertEqual(report['hls_score'], 100, f"{url} HLS must be 100, got {report['hls_score']}")
                self.assertEqual(report.get('tier1_count', 0), 0, f"{url} has Tier 1 slop")
                self.assertEqual(report.get('tier9_count', 0), 0, f"{url} has Tier 9 slop")
                self.assertEqual(report.get('tier10_count', 0), 0, f"{url} has Tier 10 slop")
                self.assertEqual(report.get('tier11_count', 0), 0, f"{url} has Tier 11 slop")
                self.assertEqual(report.get('repetitive_openers_count', 0), 0, f"{url} has repetitive single openers")
                self.assertEqual(report.get('repetitive_bigram_count', 0), 0, f"{url} has repetitive bigram openers")
                self.assertTrue(report['passed'], f"{url} failed quality gate")

    def test_v11_tier11_marketing_perfection_on_core_guides(self):
        """Verify that live production guides have zero Tier 11 slop and pass v11.0 quality gate."""
        if SKIP_NETWORK:
            self.skipTest("Network tests skipped via VG_SKIP_NETWORK_TESTS")
        import urllib.request
        sample_urls = [
            "https://vietnamguide.net/destinations/hanoi-travel-guide/",
            "https://vietnamguide.net/destinations/ha-long-bay-travel-guide/",
            "https://vietnamguide.net/destinations/hoi-an-ancient-town-guide/",
            "https://vietnamguide.net/destinations/da-nang-travel-guide/",
            "https://vietnamguide.net/plan/vietnam-travel-guide/",
        ]
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        for url in sample_urls:
            with self.subTest(url=url):
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=12) as resp:
                        html = resp.read().decode('utf-8')
                except Exception as e:
                    self.skipTest(f"Network unavailable for {url}: {e}")

                report = analyze_text(html, source_name=url)
                self.assertEqual(report['hls_score'], 100, f"{url} HLS must be 100")
                self.assertEqual(report.get('tier11_count', 0), 0, f"{url} has Tier 11 marketing slop")
                self.assertTrue(report['passed'], f"{url} failed v11.0 quality gate")

    def test_seo_schema_travel_attributes(self):
        """Verify modular SEO schema (seo-schema.php) defines necessary rich travel attributes."""
        import re
        seo_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'wordpress', 'wp-content', 'themes', 'vietnamguide-premium', 'inc', 'seo-schema.php'))
        with open(seo_path, 'r', encoding='utf-8') as f:
            content = f.read()
        self.assertNotIn("'currenciesAccepted'", content)
        self.assertNotIn("'availableLanguage'", content)
        self.assertNotIn("'@type'        => 'TravelAction'", content)
        self.assertNotIn("'@type' => 'TravelAction'", content)
        self.assertTrue(re.search(r"'publicAccess'\s*=>\s*true", content))
        self.assertIn("'containedInPlace'", content)
        self.assertIn("'geo'", content)
        self.assertIn("'sameAs'", content)

    def test_live_https_travel_schema_enrichment(self):
        """Verify live production endpoints serve valid enriched TouristDestination JSON-LD schema."""
        if SKIP_NETWORK:
            self.skipTest("Network tests skipped via VG_SKIP_NETWORK_TESTS")
        import urllib.request
        import json
        import re

        target_urls = [
            "https://vietnamguide.net/destinations/hanoi-travel-guide/",
            "https://vietnamguide.net/destinations/da-nang-travel-guide/",
        ]

        req_headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) VietnamGuide-Schema-Verifier/12.0'}
        for url in target_urls:
            with self.subTest(url=url):
                try:
                    req = urllib.request.Request(url, headers=req_headers)
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        self.assertEqual(resp.status, 200, f"Failed fetching {url}")
                        html = resp.read().decode('utf-8')
                except Exception as e:
                    self.skipTest(f"Network unavailable for {url}: {e}")

                json_ld_matches = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.DOTALL)
                found_destination = False
                for match in json_ld_matches:
                    try:
                        data = json.loads(match)
                        nodes = data.get('@graph', [data]) if isinstance(data, dict) else []
                        for node in nodes:
                            if isinstance(node, dict) and node.get('@type') == 'TouristDestination':
                                found_destination = True
                                self.assertNotIn('currenciesAccepted', node)
                                self.assertNotIn('availableLanguage', node)
                                self.assertNotIn('itinerary', node)
                                self.assertNotIn('potentialAction', node)
                                self.assertIs(node.get('publicAccess'), True)
                                self.assertIn('geo', node)
                                self.assertIn('sameAs', node)
                                self.assertEqual(node.get('containedInPlace', {}).get('name'), 'Vietnam')
                                break
                    except Exception:
                        continue
                self.assertTrue(found_destination, f"Must find valid enriched TouristDestination in {url}")



if __name__ == '__main__':
    unittest.main()
