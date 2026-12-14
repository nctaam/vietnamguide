# -*- coding: utf-8 -*-
"""
Unit tests for the Ground-Truth Tariff & Freshness Sentinel (ops/tariff_sentinel.py).
"""
import datetime
import json
import tempfile
import unittest
from pathlib import Path

from ops.tariff_sentinel import (
    audit_route_registry,
    audit_toolkit_anchors,
    run_sentinel,
    scan_theme_for_drifts,
)


class TariffSentinelTests(unittest.TestCase):
    def test_production_sentinel_passes_all_282_routes_and_toolkits(self):
        """Production route registry and interactive toolkits must pass all sentinel checks."""
        passed, report = run_sentinel()
        self.assertTrue(passed, f"Production sentinel failed: {report}")
        self.assertEqual(report['status'], 'PASS')
        reg = report['registry']
        tk = report['toolkits']
        self.assertGreaterEqual(reg['route_count'], 282)
        self.assertEqual(len(reg['stale_routes']), 0)
        self.assertEqual(len(reg['invalid_date_routes']), 0)
        self.assertEqual(len(reg['title_violations']), 0)
        self.assertEqual(len(reg['description_violations']), 0)
        self.assertGreaterEqual(reg['empirical_coverage_pct'], 98.0)
        self.assertEqual(len(tk['missing_files']), 0)
        self.assertEqual(len(tk['missing_anchors']), 0)

    def test_audit_route_registry_detects_stale_dates_and_serp_violations(self):
        """Sentinel must flag stale last_reviewed dates, titles > 60 chars, and descriptions outside 147-157 chars."""
        with tempfile.TemporaryDirectory() as tmpdir:
            reg_path = Path(tmpdir) / 'route_registry.json'
            payload = {
                'routes': [
                    {
                        'path': 'destinations/stale-route',
                        'title': 'A' * 65,
                        'description': 'Short description without empirical signals.',
                        'last_reviewed': '2024-01-01',
                    }
                ]
            }
            reg_path.write_text(json.dumps(payload), encoding='utf-8')
            res = audit_route_registry(
                registry_path=reg_path,
                max_age_days=365,
                reference_date=datetime.date(2026, 9, 28),
            )
            self.assertEqual(res['route_count'], 1)
            self.assertEqual(len(res['stale_routes']), 1)
            self.assertEqual(len(res['title_violations']), 1)
            self.assertEqual(len(res['description_violations']), 1)
            self.assertEqual(res['empirical_counts']['any_empirical_signal'], 0)

    def test_audit_toolkit_anchors_detects_missing_files(self):
        """Toolkit anchor auditor must detect missing toolkit files in a synthetic theme directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            res = audit_toolkit_anchors(theme_inc_dir=Path(tmpdir))
            self.assertGreater(len(res['missing_files']), 0)

    def test_scan_theme_for_drifts_detects_stale_tariffs_and_resolutions(self):
        """scan_theme_for_drifts must detect stale Paradise Cave 250,000 VND, Central Heritage Train fares, and Resolution 128/NQ-CP."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir)
            (tmp_inc / 'guide-seo.php').write_text(
                "<?php\n$a = 'Paradise Cave entry is 250,000 VND';\n$b = 'Central Heritage Train HD1/HD2 costs 150,000–210,000 VND';\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-visa-checker.php').write_text(
                "<?php\n$c = 'Exempt under Resolution 128/NQ-CP for 45 days.';\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc)
            self.assertFalse(res['passed'])
            self.assertEqual(len(res['drifts']), 3)

    def test_scan_theme_for_drifts_detects_2026_statutory_regressions(self):
        """scan_theme_for_drifts must catch plural Resolutions 128/NQ-CP, 42 ports, 25-country 45-day, Belarus 45d, Myanmar 14d, Panama 30d, Cu Chi 125k, Hon Thom 650k, Ba Na 950k, Thang Long 70k, and 63 provinces."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()
            (tmp_inc / 'guide-visa-checker.php').write_text(
                "<?php\n"
                "$ports = '42 Ports Total';\n"
                "$by = ['BY' => ['cat' => 'exemption_45', 'days' => 45]];\n"
                "$mm = ['MM' => ['cat' => 'exemption_14', 'days' => 14]];\n"
                "$pa = ['PA' => ['cat' => 'exemption_30', 'days' => 30]];\n",
                encoding='utf-8',
            )
            (tmp_content / 'sample.md').write_text(
                "Under Resolutions 128/NQ-CP, 25 countries get 45-day visa-free entry across 63 provinces.\n"
                "Imperial Citadel of Thang Long costs 70,000 VND, Ngoc Son Temple 30,000 VND, Cu Chi Ben Dinh 125,000 VND.\n"
                "Ba Na Hills costs 950,000 VND and Hon Thom Cable Car costs 650,000 VND.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 11)

    def test_scan_theme_for_drifts_detects_deep_review_statutory_regressions(self):
        """scan_theme_for_drifts must catch Cam Ranh Seaport, Phu Quoc domestic transit wording, deprecated primary portal_url, SGN T3 Vietjet inversion, War Remnants 40k, Independence Palace 65k, Con Dao Prison 50k, Cu Lao Cham 170k, Datanla 50k, Ha Tien 310k, Bus 86 50k, Metro 2A 15k, Cat Ba cable car 150k, Decree 168/2024/2026, Tet 2027 Feb 3-11, and Ba Be 46k."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()
            (tmp_inc / 'guide-visa-checker.php').write_text(
                "<?php\n"
                "$port = 'Cam Ranh Seaport (Khanh Hoa)';\n"
                "$pq = 'without leaving the domestic transit terminal';\n"
                "$links = ['portal_url' => 'https://evisa.xuatnhapcanh.gov.vn/'];\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-photo-dispatch.php').write_text(
                "<?php\n"
                "$c = '170,000 VND (Cù Lao Chàm) and Datanla Waterfall costs 50,000 VND entry';\n",
                encoding='utf-8',
            )
            (tmp_content / 'regression.md').write_text(
                "T3 Domestic for Vietnam Airlines and VietJet Air.\n"
                "War Remnants Museum costs 40,000 VND and Independence Palace charges 65,000 VND.\n"
                "Con Dao Prison Complex (50,000 VND) and Ba Be National Park (46,000 VND).\n"
                "Ha Tien to Phu Quoc ferry 310,000 VND; Express Bus 86: 50,000 VND; Metro Line 2A costs 15,000 VND.\n"
                "Cat Hai cable car 100,000-150,000 VND; Decree 168/2024/2026; Feb 3 – Feb 11, 2027.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 14)

    def test_scan_theme_for_drifts_covers_root_templates_patterns_js_and_registry(self):
        """scan_theme_for_drifts must scan top-level templates, patterns/*.php, assets/js/toolkit-*.js, and ops/route_registry.json for Round 2 regressions while ignoring annotated historical province labels."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            tmp_inc = root / 'inc'
            tmp_patterns = root / 'patterns'
            tmp_js = root / 'assets' / 'js'
            tmp_content = root / 'content'
            tmp_inc.mkdir(parents=True)
            tmp_patterns.mkdir(parents=True)
            tmp_js.mkdir(parents=True)
            tmp_content.mkdir(parents=True)

            (root / 'front-page.php').write_text(
                "<?php\n$fx = '1 USD ≈ 25,500 VND';\n$v = 'Verify bilateral visa exemptions (up to 45 days)';\n",
                encoding='utf-8',
            )
            (root / 'search.php').write_text(
                "<?php\n$q = '25 countries under Resolutions 44/NQ-CP and 42 official entry border gates';\n",
                encoding='utf-8',
            )
            (tmp_patterns / 'sample.php').write_text(
                "<?php\n$p = 'Line 2A & Line 3 (9,000–19,000 VND)';\n",
                encoding='utf-8',
            )
            (tmp_js / 'toolkit-visa-checker.js').write_text(
                "const note = 'international-to-domestic transfer where immigration clearance occurs at PQC';\n",
                encoding='utf-8',
            )
            # Ensure .min.js is skipped so drifts are not double-counted
            (tmp_js / 'toolkit-visa-checker.min.js').write_text(
                "const note='1 USD ≈ 25,500 VND';",
                encoding='utf-8',
            )
            (tmp_inc / 'seo-clusters.php').write_text(
                "<?php\n$c = ['addressRegion' => 'Thua Thien Hue'];\n",
                encoding='utf-8',
            )
            reg_path = root / 'route_registry.json'
            reg_path.write_text(
                json.dumps({
                    'routes': [
                        {
                            'path': 'destinations/test',
                            'description': '200,000 VND royal tomb combo tickets with 2026 prices rates in VND and craft beer 2026 VND room prices.',
                        }
                    ]
                }),
                encoding='utf-8',
            )
            (tmp_content / 'regressions.md').write_text(
                "Ha Long Bay Route 1 costs 290,000 VND; Ha Tien ferry costs 330,000–390,000 VND.\n"
                "Tickets cost 150,000 VND ($6.00 USD) for adults; Ba Na Hills costs 900,000 VND.\n"
                "Sleeper buses operated by Phuong Trang or Thanh Buoi; e-Visa $25 USD (635,000 VND).\n"
                "Located in Quang Binh Province.\n"
                "Clean annotated reference: Quang Tri Province (formerly Quang Binh).\n",
                encoding='utf-8',
            )

            res = scan_theme_for_drifts(
                theme_inc_dir=tmp_inc,
                content_dir=tmp_content,
                theme_root_dir=root,
                registry_path=reg_path,
            )
            self.assertFalse(res['passed'])
            self.assertIn('front-page.php', res['scanned_files'])
            self.assertIn('search.php', res['scanned_files'])
            self.assertIn('patterns/sample.php', res['scanned_files'])
            self.assertIn('assets/js/toolkit-visa-checker.js', res['scanned_files'])
            self.assertNotIn('assets/js/toolkit-visa-checker.min.js', res['scanned_files'])
            self.assertIn('ops/route_registry.json', res['scanned_files'])
            self.assertGreaterEqual(len(res['drifts']), 14)

            # Verify annotated historical reference alone passes cleanly
            (tmp_content / 'regressions.md').write_text(
                "Quang Tri Province (formerly Quang Binh) and Hue City (formerly Thua Thien Hue) are accurate post-2025 labels.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=root / 'empty_inc', content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Annotated historical province caused false positive: {clean_res}")

    def test_scan_theme_for_drifts_closes_decimal_span_defunct_qualifier_and_pwa_blind_spots(self):
        """Hardened sentinel must catch tariffs separated by decimal numbers (2.0 km, 1.5 hours), match-local defunct province bypasses (historic on same line + plural provinces), offline.html, vietnamguide-core.php, 8 UNESCO count, diacritic Thanh Buoi, Fansipan 950k, Phong Nha 550k boat, and Tuan Chau 40k port fee."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            tmp_inc = root / 'inc'
            tmp_content = root / 'content'
            tmp_wp = root / 'wordpress'
            tmp_mu = tmp_wp / 'wp-content' / 'mu-plugins'
            tmp_inc.mkdir(parents=True)
            tmp_content.mkdir(parents=True)
            tmp_mu.mkdir(parents=True)

            (tmp_wp / 'offline.html').write_text(
                "<html><body>e-Visa valid at 42 gates nationwide.</body></html>\n",
                encoding='utf-8',
            )
            (tmp_mu / 'vietnamguide-core.php').write_text(
                "<?php\n$e = ['@type' => 'AdministrativeArea', 'name' => 'Ha Giang'];\n",
                encoding='utf-8',
            )
            (tmp_content / 'decimal_and_deep.md').write_text(
                "| Imperial Citadel of Thang Long | 2.0 km | 70,000 VND |\n"
                "| Ngoc Son Temple | 0.1 km | 30,000 VND |\n"
                "Cu Chi Tunnels (1.5 hours, 125,000 VND) and heritage train (2.5 hours, 180,000–231,000 VND).\n"
                "HD1 and HD3 northbound depart Hue.\n"
                "Vietnam holds 8 UNESCO World Heritage Sites.\n"
                "Sleeper buses operated by Phương Trang or Thành Bưởi.\n"
                "Fansipan Legend Cable Car terminal (850,000 VND weekday / 950,000 VND Saturdays).\n"
                "Phong Nha Cave (150,000 VND ticket plus 550,000 VND dragon boat).\n"
                "Metro Line 2A costs 8,000–15,000 VND (day pass 30,000 VND).\n"
                "Passengers pay a 40,000 VND ($1.60 USD) Tuan Chau municipal port fee.\n"
                "Historic citadel in Quang Binh Province.\n",
                encoding='utf-8',
            )
            (tmp_content / 'plural_province.md').write_text(
                "Download offline navigation data for Ha Giang and Cao Bang provinces.\n",
                encoding='utf-8',
            )

            res = scan_theme_for_drifts(
                theme_inc_dir=tmp_inc,
                content_dir=tmp_content,
                wp_root_dir=tmp_wp,
            )
            self.assertFalse(res['passed'])
            self.assertIn('wordpress/offline.html', res['scanned_files'])
            self.assertIn('wordpress/wp-content/mu-plugins/vietnamguide-core.php', res['scanned_files'])
            self.assertGreaterEqual(len(res['drifts']), 13, f"Expected >= 13 drifts, got {len(res['drifts'])}: {res['drifts']}")

            # Verify valid historical artisan migration and annotated labels do not false-positive
            (tmp_content / 'decimal_and_deep.md').write_text(
                "Founded by 16th-century artisans migrating from Thanh Hoa and Nam Dinh provinces.\n"
                "Quang Tri Province (formerly Quang Binh) and Tuyen Quang (formerly Ha Giang) are current.\n",
                encoding='utf-8',
            )
            (tmp_content / 'plural_province.md').unlink()
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Unexpected false positive on clean historical context: {clean_res}")

    def test_scan_theme_for_drifts_detects_stale_res202_provincial_capitals(self):
        """Hardened sentinel must flag stale pre-July-2025 provincial capital claims (Tuy Hoa, Long Xuyen, Bac Lieu, Ben Tre, Kon Tum, Tam Ky, Pleiku, Can Tho) while permitting annotated historical labels and valid post-2025 centers (Dong Hoi, Rach Gia, Quy Nhon, Buon Ma Thuot, Lai Chau)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            tmp_inc = root / 'inc'
            tmp_content = root / 'content'
            tmp_inc.mkdir(parents=True)
            tmp_content.mkdir(parents=True)

            (tmp_content / 'phu-yen-travel-guide.md').write_text(
                "[Central: Tuy Hoa Provincial Capital]\n"
                "| (Provincial Capital) | urban beach |\n",
                encoding='utf-8',
            )
            (tmp_content / 'where-to-stay-in-an-giang.md').write_text(
                "Long Xuyen is the administrative and commercial capital of An Giang province.\n",
                encoding='utf-8',
            )
            (tmp_content / 'where-to-stay-in-ben-tre.md').write_text(
                "Cross the bridge south of the provincial capital into coconut lanes.\n",
                encoding='utf-8',
            )
            (tmp_content / 'where-to-stay-in-kon-tum.md').write_text(
                "Most travelers treat the provincial capital of Kon Tum as a two-night anchor.\n",
                encoding='utf-8',
            )
            (tmp_content / 'da-nang-to-quy-nhon-transport.md').write_text(
                "Tracks pass the provincial capital of Tam Ky.\n",
                encoding='utf-8',
            )
            (tmp_content / 'ho-chi-minh-city-to-can-tho-transport.md').write_text(
                "Connecting HCMC with the provincial capital of the Mekong Delta.\n",
                encoding='utf-8',
            )
            (tmp_content / 'quy-nhon-to-phu-yen-coastal-drive.md').write_text(
                "Drive south to Tuy Hoa, the coastal capital of Dak Lak Province.\n",
                encoding='utf-8',
            )
            (tmp_content / 'where-to-stay-in-pleiku.md').write_text(
                "Pleiku is the commercial capital of Gia Lai Province.\n",
                encoding='utf-8',
            )
            (tmp_content / 'nha-trang-to-quy-nhon-transport.md').write_text(
                "+-- 135 km: Tuy Hoa City (Phu Yen Provincial Capital, Da Rang River Bridge)\n",
                encoding='utf-8',
            )
            (tmp_content / 'hanoi-to-ba-be-transport.md').write_text(
                "[Bac Kan Provincial City]\n",
                encoding='utf-8',
            )
            (tmp_content / 'multi-line-and-multi-drift.md').write_text(
                "| Tuy Hoa City         | Coast |\n"
                "| (Provincial Capital) | 35 km |\n"
                "Long Xuyen, the capital of An Giang, and Dong Ha, capital of Quang Tri.\n",
                encoding='utf-8',
            )
            (tmp_content / 'round3_factual_drifts.md').write_text(
                "Vietnam operates three UNESCO Global Geoparks.\n"
                "Ganh Da Dia is a UNESCO-recognized geological wonder.\n"
                "| MobiFone | State Commission for Capital Management |\n"
                "Watch the Dragon Bridge breathe fire on Saturday and Sunday at 21:00.\n"
                "Ride Free VinBus Route 17 (0 VND) from PQC Airport to Grand World.\n"
                "Hoa Lo Prison Relic (50,000 VND entry, 45,000 VND audio guide).\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-aio.php').write_text(
                "<?php\n$d = 'Choose which UNESCO World Heritage Sites in Vietnam fit your route, with 2025 updates.';\n",
                encoding='utf-8',
            )

            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            flagged_files = {d['file'] for d in res['drifts']}
            for expected_file in [
                'content/phu-yen-travel-guide.md',
                'content/where-to-stay-in-an-giang.md',
                'content/where-to-stay-in-ben-tre.md',
                'content/where-to-stay-in-kon-tum.md',
                'content/da-nang-to-quy-nhon-transport.md',
                'content/ho-chi-minh-city-to-can-tho-transport.md',
                'content/quy-nhon-to-phu-yen-coastal-drive.md',
                'content/where-to-stay-in-pleiku.md',
                'content/nha-trang-to-quy-nhon-transport.md',
                'content/hanoi-to-ba-be-transport.md',
                'content/multi-line-and-multi-drift.md',
                'content/round3_factual_drifts.md',
                'guide-aio.php',
            ]:
                self.assertIn(expected_file, flagged_files, f"Expected drift in {expected_file}, got: {res['drifts']}")

            multi_drifts = [d for d in res['drifts'] if d['file'] == 'content/multi-line-and-multi-drift.md']
            self.assertGreaterEqual(len(multi_drifts), 2, f"Expected multi-line table AND prose drifts, got: {multi_drifts}")
            factual_drifts = [d for d in res['drifts'] if d['file'] == 'content/round3_factual_drifts.md']
            self.assertGreaterEqual(len(factual_drifts), 6, f"Expected >= 6 factual drifts, got: {factual_drifts}")

            # Verify valid post-July-2025 administrative centers and annotated former capitals pass cleanly
            for f in tmp_content.glob('*.md'):
                f.unlink()
            (tmp_inc / 'guide-aio.php').unlink()
            (tmp_content / 'where-to-stay-in-ben-tre.md').write_text(
                "This former provincial capital (merged into Vinh Long Province in July 2025) stays compact.\n",
                encoding='utf-8',
            )
            (tmp_content / 'valid-centers.md').write_text(
                "Dong Hoi is the coastal administrative center of expanded Quang Tri Province (formerly Quang Binh).\n"
                "Rach Gia is the administrative center of expanded An Giang Province; Long Xuyen is the former provincial capital.\n"
                "Lai Chau City (Provincial Capital) and Quang Ngai provincial capital remain unchanged or seated centers.\n"
                "Phan Rang (historic capital of former Ninh Thuan) and Tam Ky (former provincial capital of Quang Nam).\n"
                "Vietnam operates four UNESCO Global Geoparks (Dong Van, Cao Bang, Dak Nong, Lang Son).\n"
                "Ganh Da Dia is a National Special Heritage geological wonder.\n"
                "| MobiFone | Ministry of Public Security (transferred Feb 2025) |\n"
                "Dragon Bridge breathes fire every Friday, Saturday, and Sunday at 21:00.\n"
                "VinBus Routes 17 & 19 charge 20,000–50,000 VND since Jan 1, 2026 (internal North Island V-shuttles remain free).\n"
                "Hoa Lo Prison Relic costs 50,000 VND entry plus 50,000 VND audio guide.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid post-2025 centers caused false positive: {clean_res}")

    def test_round4_ground_truth_drift_rules(self):
        """Regression test for Round 4 verified 2026 drifts: VinWonders 1.05M, Safari 950k, Landmark 81 300k/500k, Perfume Pagoda 230k, abbreviated shorthand, Bamboo Airways suspension, and Shark Jaws demolition."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_content / 'round4_drifts.md').write_text(
                "VinWonders Nha Trang cable car pass costs 950,000 VND adult and 710,000 VND child.\n"
                "Vinpearl Safari Phu Quoc costs 750,000 VND adult.\n"
                "Landmark 81 SkyView costs 810,000 VND per adult (or 420,000 VND weekday).\n"
                "Perfume Pagoda combined ticket and boat costs 205,000 VND.\n"
                "See Hang Mua (100k VND), Trang An Route 2 (250k), and Cu Chi Tunnels (125k).\n"
                "Flights are operated by Vietnam Airlines, Vietjet Air, and Bamboo Airways.\n"
                "Located 300 meters from Shark Jaws square.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 7, f"Expected >= 7 Round 4 drifts, got: {res['drifts']}")

            (tmp_content / 'round4_drifts.md').write_text(
                "VinWonders Nha Trang cable car pass costs 1,050,000 VND adult and 800,000 VND child.\n"
                "Vinpearl Safari Phu Quoc costs 950,000 VND adult (1,500,000 VND 1-day combo with VinWonders).\n"
                "Landmark 81 SkyView costs 300,000 VND Mon-Fri and 500,000 VND weekend.\n"
                "Perfume Pagoda combined ticket and boat costs 230,000 VND (cable car 260,000 VND).\n"
                "See Hang Mua (150k VND), Trang An Route 2 (300k), and Cu Chi Tunnels (135k).\n"
                "Flights are operated by Vietnam Airlines, Vietjet Air, Vietravel Airlines, Pacific Airlines, and Sun PhuQuoc Airways.\n"
                "Note: Bamboo Airways suspended scheduled flights in Q3 2026 while undergoing restructuring.\n"
                "Located 300 meters south of Dong Kinh Nghia Thuc Square.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 4 facts triggered false positive: {clean_res}")

    def test_round5_ground_truth_drift_rules(self):
        """Regression test for Round 5 verified 2026 drifts: Sun PhuQuoc 9G IATA, Cannon Fort closure, Hospital Cave open, Lan Ha 120k, Tea Resort Prenn 220k, Ga Da Lat 50k, Metro Line 3 15k cap, and abolished MOT/MIC ministries."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_content / 'round5_drifts.md').write_text(
                "| **Sun PhuQuoc Airways (`SPA`)** | Leisure Carrier |\n"
                "| **Cannon Fort Viewpoint** | Summit | 50,000 VND |\n"
                "Hospital Cave between 1963 and 1965 remains closed to tourists for structural safety audits.\n"
                "[Ben Beo Harbor Terminal] (Municipal port levy: 80,000 VND included)\n"
                "Prenn Waterfall (open 07:30 to 17:00, entry 50,000 VND adult).\n"
                "| **Da Lat Railway Station** | Relic | 2 km | 07:00 | Station entry 20,000 VND |\n"
                "Line 2A & Line 3 Nhon–Cau Giay (8.5 km): 9,000 VND ($0.35) to 19,000 VND ($0.75).\n"
                "Verified against Ministry of Transport (MOT) and Ministry of Information and Communications (MIC).\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 8, f"Expected >= 8 Round 5 drifts, got: {res['drifts']}")

            (tmp_content / 'round5_drifts.md').write_text(
                "| **Sun PhuQuoc Airways (`9G`)** | Leisure Carrier (ICAO SPQ) |\n"
                "| **Cannon Fort Viewpoint** | Temporarily closed (barricaded since late 2023) |\n"
                "Hospital Cave (Hang Quan Y) is open daily 08:00-17:00 (80,000 VND adult).\n"
                "[Ben Beo Harbor Terminal] (Lan Ha Bay statutory day fee: 120,000 VND adult under Res 47/2025)\n"
                "Prenn Waterfall (Tea Resort Prenn) admission is 220,000 VND adult (110,000 VND child).\n"
                "| **Da Lat Railway Station** | Relic | 2 km | 07:00 | Station entry 50,000 VND |\n"
                "Line 2A: 9,000-19,000 VND; Line 3 Nhon–Cau Giay (8.5 km): 9,000-15,000 VND cash.\n"
                "Verified against Ministry of Construction (MOC, incorporating former MOT) and Ministry of Science and Technology (formerly MIC).\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 5 facts triggered false positive: {clean_res}")

    def test_round6_da_lat_and_lan_ha_table_drift_rules(self):
        """Regression test for broadened Da Lat station/Elephant/Pongour/Dambri and Lan Ha 80k drift rules."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_content / 'round6_drifts.md').write_text(
                "| **Da Lat Railway Station** | 2.0 km | 20,000 VND ($0.80) station; 150,000 VND Trai Mat |\n"
                "| **Elephant Falls & Linh An Pagoda** | 28 km | 30,000 VND ($1.20) falls entry; Linh An Pagoda free |\n"
                "| **Pongour Waterfall** | 48 km | 50,000 VND ($2.00) conservation entry |\n"
                "The general entrance ticket for the Dambri complex is 50,000–80,000 VND per person.\n"
                "Boat trips from Ben Beo Port covering the 80,000 VND Lan Ha Bay entrance ticket.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 5, f"Expected >= 5 Round 6 drifts, got: {res['drifts']}")

            (tmp_content / 'round6_drifts.md').write_text(
                "| **Da Lat Railway Station** | 2.0 km | 50,000 VND ($1.95) station entry (waived with train ticket) |\n"
                "| **Elephant Falls & Linh An Pagoda** | 28 km | Lower falls gorge closed; free (0 VND) view from Linh An Pagoda |\n"
                "| **Pongour Waterfall** | 48 km | 20,000 VND ($0.80) adult entry (10,000 VND child) |\n"
                "The all-inclusive ticket for the Dambri Eco-Tourism Complex is **250,000 VND ($9.60 USD)** adult.\n"
                "Boat trips from Ben Beo Port covering the 120,000 VND Lan Ha Bay entrance ticket (Res. 47/2025/NQ-HDND).\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 6 facts triggered false positive: {clean_res}")

    def test_round7_boost_drift_rules(self):
        """Regression test for Round 7 verified 2026 drifts: Hai Au seaplane cessation, Bamboo shorthand at T3, Hiep Phuoc-Con Dao closure, Ha Long Bell 505 suspension, and War Remnants 40k-60k range."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_content / 'round7_drifts.md').write_text(
                "Terminal T3 (Vietnam Airlines Group, Bamboo, Vietravel) handles domestic departures.\n"
                "For aerial photography, Hai Au Aviation operates 12-passenger Cessna seaplanes from Noi Bai.\n"
                "Board the ferry from Hiep Phuoc to Con Dao which departs daily.\n"
                "Book a Bell 505 helicopter scenic flight over Ha Long Bay for 2,400,000 VND.\n"
                "War Remnants Museum adult admission is 40,000 VND to 60,000 VND.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 5, f"Expected >= 5 Round 7 drifts, got: {res['drifts']}")

            (tmp_content / 'round7_drifts.md').write_text(
                "Terminal T3 (Vietnam Airlines Group, Vietravel Airlines, Sun PhuQuoc Airways) handles domestic departures.\n"
                "Hai Au Aviation permanently ceased Ha Long Bay seaplane tours on April 1, 2026.\n"
                "The legacy Hiep Phuoc to Con Dao ferry ceased permanently and relocated to Nha Rong - Khanh Hoi Port.\n"
                "Local Bell 505 helicopter sightseeing flights over Ha Long Bay remain suspended since April 2023.\n"
                "War Remnants Museum adult admission is 60,000 VND effective Oct 1, 2026.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 7 facts triggered false positive: {clean_res}")

    def test_round8_sgn_bus109_bengot_tpbank_vinbus_haiau_table_drift_rules(self):
        """Regression test for Round 8 verified 2026 drifts: Bus 109 T3-only & 22:30 cutoff, Ben Got closure, TPBank ~3.3% fee, Phu Quoc paid VinBus, Bamboo Hybrid carrier row, and Hai Au seaplane price table row."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_content / 'round8_drifts.md').write_text(
                "Hai Au Aviation Seaplane $160-$220 USD one-way 45 mins flight.\n"
                "Bus 109 runs every 20-30 mins from 05:45 to 23:45 via T3/T2/T1.\n"
                "Keep lodging near Ben Got strictly for Cat Ba transit stopovers.\n"
                "VPBank & TPBank ATMs: 5,000,000 VND limit; 0 VND local surcharge.\n"
                "VinBus electric shuttle network across the island is completely free of charge.\n"
                "Bamboo Airways Hybrid regional carrier operates domestic routes.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 6, f"Expected >= 6 Round 8 drifts, got: {res['drifts']}")

            (tmp_content / 'round8_drifts.md').write_text(
                "Hai Au Aviation permanently ceased Ha Long Bay seaplane tours on April 1, 2026.\n"
                "Bus 109 serves Domestic T3 only (no longer stops at T1/T2) from 05:30 to 22:30 for 15,000 VND.\n"
                "Dong Bai Ferry Terminal replaced the decommissioned Ben Got pier in March 2024.\n"
                "TPBank now charges ~3.3% on foreign cards; VPBank remains 0 VND local fee.\n"
                "External public VinBus routes in Phu Quoc transitioned to paid 20,000-50,000 VND fares.\n"
                "Note: Bamboo Airways suspended scheduled flights while Sun PhuQuoc Airways (9G) operates actively.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 8 facts triggered false positive: {clean_res}")

    def test_round9_boost_ground_truth_and_timestamp_drifts(self):
        """Regression test for Round 9 verified 2026 drifts: Con Dao CSH IATA error, Ha Long 590k overnight fee, Lan Ha 400k-500k legacy tier, Con Dao Prison 50k, Paradise Cave double-counted +25k buggy, and malformed 24h+AM/PM timestamps."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_content / 'round9_drifts.md').write_text(
                "Fly direct into Con Dao Airport (CSH) on ATR-72 aircraft.\n"
                "Ha Long Bay overnight permit costs 590,000 VND per person.\n"
                "Lan Ha Bay overnight permit costs 400,000-500,000 VND per night.\n"
                "Con Dao Prison Complex tickets cost 50,000 VND adult.\n"
                "Paradise Cave admission is 270,000 VND + 25,000 VND electric buggy.\n"
                "The express train departs at 14:30 PM and returns at 19:00 PM.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 6, f"Expected >= 6 Round 9 drifts, got: {res['drifts']}")

            (tmp_content / 'round9_drifts.md').write_text(
                "Fly direct into Con Dao Airport (VCS) on Vietjet C909 or VASCO ATR-72.\n"
                "Ha Long Bay Route 2 overnight permit costs 610,000 VND (550k bay + 60k port fee).\n"
                "Lan Ha Bay overnight permit costs 400,000 VND (1-night) or 600,000 VND (2-night) under Res 47/2025.\n"
                "Con Dao Prison Complex tickets cost 60,000 VND adult. Phu Quoc Prison is free with optional 50,000 VND audio guide.\n"
                "Paradise Cave admission is 270,000 VND inclusive of electric buggy.\n"
                "The express train departs at 14:30 and returns at 19:00 (or 7:00 PM).\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 9 facts triggered false positive: {clean_res}")

    def test_round10_review_ground_truth_and_typo_drifts(self):
        """Regression test for Round 10 verified 2026 drifts: 87 Ma May 10k adult, Nho Que 120k, Ha Giang permit 150k, Tuan Chau 40k port fee, pre-Decree 168 1M-2M fine, and corrupted toponyms."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_content / 'round10_drifts.md').write_text(
                "Visit Heritage House at 87 Phố Mã Mây (10,000 VND / $0.40).\n"
                "Nho Que River boat tickets cost 120,000 VND per adult.\n"
                "Dong Van border permit costs 150,000 VND per person.\n"
                "Tuan Chau port terminal fee is 40,000 VND per passenger.\n"
                "Riding without a valid driving license carries fines of 1,000,000 to 2,000,000 VND.\n"
                "Explore Bãiài and Đoàn Văn karst valleys.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 6, f"Expected >= 6 Round 10 drifts, got: {res['drifts']}")

            (tmp_content / 'round10_drifts.md').write_text(
                "Visit Heritage House at 87 Phố Mã Mây (20,000 VND adult; 10,000 VND student/senior).\n"
                "Nho Que River boat tickets cost 150,000 VND per adult inclusive of shuttle.\n"
                "Dong Van border permit costs $10 USD (~250,000 VND) per person.\n"
                "Tuan Chau port terminal fee is 60,000 VND per passenger.\n"
                "Under Decree 168/2024/ND-CP, riding without a valid driving license carries fines of 2,000,000 to 4,000,000 VND (<=125cc) or 6,000,000 to 8,000,000 VND (>125cc).\n"
                "Explore Bãi Dài and Đồng Văn karst valleys.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 10 facts triggered false positive: {clean_res}")

    def test_round11_deep_audit_and_live_db_parity_drifts(self):
        """Regression test for Round 11 verified 2026 drifts: CXI Chu Lai, dismantled Kong set, Citibank ATMs, Asia Park, Bus 109 T2, 13 visa nations, Cat Ba 80k, Bai Tu Long 40k/290k, Perfume Pagoda 220k, Dinh An 14k/36k, Hoa Lo 18:00, Muong Hoa 150k/180k, Pongour 40k, Hanoi Bus 07/58/107, HCMC Bus 13 7k/15k, Lao Cai Bus 01 50k/70k, Da Nang Bus 14, Sa Ky 178k, Pleiku-Mang Den 4h, and Tu San diacritic 120k."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_inc / 'guide-photo-dispatch.php').write_text(
                "<?php\n$n = 'Motorboat passages through Tu Sản Canyon cost 120,000–150,000 VND per person.';\n"
                "$t = '14,000 VND Lien Khuong Expressway toll';\n"
                "$m = '4 hrs north of Pleiku via QL24';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round11_drifts.md').write_text(
                "Sa Ky Port sits 45 km from Chu Lai Airport - CXI; ferry 178,000 VND one-way.\n"
                "Route 2 stops at Vu Lam Palace and the Kong film set.\n"
                "Withdraw VND at Citibank or HSBC ATMs.\n"
                "Helio Night Market sits near Asia Park in Da Nang.\n"
                "Bus 109 runs every 20 minutes from International Terminal 2 to Ben Thanh.\n"
                "Resolutions 44/NQ-CP and 229/NQ-CP grants 45 days visa-free for 13 nations.\n"
                "National Park main gate (Ngu Lam peak hike): 80,000 VND; Trung Trang Cave: 80,000 VND.\n"
                "Halong International Port Surcharge: 40,000 VND; overnight pass 290,000 VND.\n"
                "Perfume Pagoda (Chua Huong): boat ride on Yen Stream + cable car round-trip costs 220,000 VND.\n"
                "Lien Khuong – Prenn toll expressway (where cars pay a 36,000 VND toll).\n"
                "Visit Hoa Lo Prison (50,000 VND, 16:45 to 18:00).\n"
                "Muong Hoa rice terraces (150,000 VND) and Muong Hoa mountain railway (180,000 VND).\n"
                "Pongour Waterfall (50 km south of Da Lat, 40,000 VND entry).\n"
                "Take Bus 107 (9,000 VND), bus #07 from Cau Giay Station for 8,000 VND, or bus #58 at Long Bien for 9,000 VND.\n"
                "Board bus #13 from 23/9 Park to Cu Chi station (7,000 VND).\n"
                "Mountain bus (50,000 VND via Bus #01) up the pass.\n"
                "Public Bus 14 Fare: 30,000 VND.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 20, f"Expected >= 20 Round 11 drifts, got {len(res['drifts'])}: {res['drifts']}")

            (tmp_inc / 'guide-photo-dispatch.php').write_text(
                "<?php\n$n = 'Motorboat passages through Tu Sản Canyon cost 150,000 VND per person.';\n"
                "$t = '30,000 VND Dinh An Expressway ETC toll';\n"
                "$m = '2.5 hrs northeast of Pleiku via QL14 & QL24';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round11_drifts.md').write_text(
                "Sa Ky Port sits 45 km from Chu Lai Airport (VCL); Eco ferry 180,000 VND + 20,000 VND port fee.\n"
                "Route 2 visits Vu Lam Royal Palace (the Kong: Skull Island film set was dismantled in 2019).\n"
                "Citibank exited Vietnam retail banking to UOB in 2023; use VPBank or HSBC ATMs.\n"
                "Helio Night Market sits near Da Nang Downtown (rebranded from Asia Park in June 2024).\n"
                "Bus 109 departs Domestic Terminal T3 (05:30-22:30, 15,000 VND).\n"
                "Resolutions 44/NQ-CP and 229/NQ-CP grant 45 days visa-free for 24 nations.\n"
                "Cat Ba National Park central route (Ngu Lam Peak + Trung Trang Cave): 120,000 VND adult.\n"
                "Ha Long International Port fee is 60,000 VND; Route 2 overnight pass is 550,000 VND (2D1N).\n"
                "Perfume Pagoda entry + boat combo is 230,000 VND; round-trip cable car is 260,000 VND.\n"
                "Lien Khuong - Prenn toll expressway Group 1 car ETC toll is 30,000 VND.\n"
                "Visit Hoa Lo Prison (50,000 VND, 15:30 to 16:45 before its 17:00 closing).\n"
                "Muong Hoa Valley official checkpoint entry is 75,000 VND; Muong Hoa funicular is 200,000 VND RT.\n"
                "Pongour Waterfall (50 km south of Da Lat, 20,000 VND entry).\n"
                "Take Bus 107 (20,000 VND), bus #07 from Cau Giay (12,000 VND), or bus #58 from Long Bien (15,000 VND).\n"
                "Board bus #13 from 23/9 Park to Cu Chi Bus Station (10,000 VND) + bus #79 (7,000 VND).\n"
                "Take Public Bus #01 (26,000-28,000 VND) or shared van (70,000-100,000 VND) up QL4D.\n"
                "FUTA Public Bus Route 02 Fare: 30,000 VND.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 11 facts triggered false positive: {clean_res}")

    def test_round12_adversarial_review_drifts(self):
        """Regression test for Round 12 adversarial review drifts: Bai Dinh 60k/100k buggy & 50k stupa, Hanoi Bus 47A 15k, Hanoi VinBus 7-9k & E10 9-15k, Ky Co 90k/100k+40k/150k/170k, Tra Su 190k/100k+120k, Ha Giang permit 230k, Dong Bai ferry 20k, Sun World Cat Ba diacritic 100k-150k, Tam Coc 390k/couple, Cu Chi Ben Duoc 90k, GreenlinesDP 360k, Thien Canh Son 100k voucher, FastGo, SQN1, Da Nang Yellow Bus 1, inverted SE1/SE3 rail routes, Bamboo/VASCO Con Dao, and dead 404/502 external links."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_inc / 'guide-photo-dispatch.php').write_text(
                "<?php\n$n = 'Quy Nhơn Eo Gió costs 25,000 VND, and Kỳ Co Beach costs 100,000 VND.';\n"
                "$m = 'Kỳ Co Beach costs 100,000 VND + 40,000 VND headland shuttle.';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round12_drifts.md').write_text(
                "Bai Dinh Pagoda Complex: 60,000 VND round-trip buggy and stupa lift 50,000 VND.\n"
                "Take City Bus #47A (Long Bien - Bat Trang, 15,000 VND).\n"
                "Hanoi VinBus electric routes 7,000-9,000 VND; VinBus E10 costs 9,000-15,000 VND.\n"
                "Visit Ky Co and Eo Gio (entry 90,000 VND) or Ky Co Cove (170,000 VND).\n"
                "Tra Su Cajuput Forest boat combo 190,000 VND (or 100,000 VND entrance + 120,000 VND).\n"
                "Border Area Travel Permit under Decree 34/2014/ND-CP; cost is 230,000 VND.\n"
                "From Đồng Bài, cross by ferry (25 minutes, 20,000 VND per foot passenger).\n"
                "Ride the Sun World Cát Bà Cable Car from Cát Hải Station to Phù Long Station in 10 minutes for 100,000 VND to 150,000 VND.\n"
                "Tam Coc river route (390,000 VND per couple).\n"
                "Cu Chi Tunnels (Ben Duoc - Authentic): 70 km northwest; entrance fee 90,000 VND.\n"
                "Greenlines DP hydrofoil from Bach Dang Pier (ticket 360,000 VND one-way).\n"
                "Thien Canh Son Cave Admission: 100,000 VND entry voucher.\n"
                "Book GrabCar & FastGo from Noi Bai.\n"
                "The branch train SQN1 terminates at Ga Quy Nhon in town.\n"
                "Da Nang to Hoi An Yellow Bus Route 1: 30,000 VND.\n"
                "Take the overnight train to Lao Cai (SE1/SP3) or Train SE3 south to HCMC (8.5 hrs) and north to Da Nang.\n"
                "Con Dao Archipelago flights from SGN cost 1,800,000-2,400,000 VND on Bamboo / VASCO.\n"
                "Check https://noibaiairport.vn/en/public-transportations-nid1.html and https://dulichquynhon.binhdinh.gov.vn/en/baikyco.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 18, f"Expected >= 18 Round 12 drifts, got {len(res['drifts'])}: {res['drifts']}")

            (tmp_inc / 'guide-photo-dispatch.php').write_text(
                "<?php\n$n = 'Quy Nhơn Eo Gió costs 25,000 VND, and Kỳ Co Beach overland access costs 100,000–120,000 VND entry plus 90,000–100,000 VND mandatory round-trip headland shuttle.';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round12_drifts.md').write_text(
                "Bai Dinh Pagoda Complex: 150,000 VND adult round-trip buggy (100,000 VND child 1-1.3m) and Bao Thap stupa lift 60,000 VND.\n"
                "Take City Bus #47A (Long Bien - Bat Trang, 10,000 VND under Decision 5290/QD-UBND).\n"
                "Hanoi VinBus electric routes 12,000-20,000 VND; VinBus E10 costs 20,000 VND.\n"
                "Visit Eo Gio (25,000 VND) and Ky Co Beach (100,000-120,000 VND entry + 90,000-100,000 VND mandatory round-trip shuttle).\n"
                "Tra Su Cajuput Forest costs 120,000 VND entry + 80,000 VND motorboat = 200,000 VND (+70,000 VND optional sampan).\n"
                "Border Area Travel Permit under Decree 34/2014/ND-CP costs $10 USD (~250,000-260,000 VND).\n"
                "From Đồng Bài, cross by ferry (25 minutes, 12,000 VND per foot passenger).\n"
                "Ride the Sun World Cát Bà Cable Car from Cát Hải Station to Phù Long Station in 10 minutes for 70,000 VND one-way.\n"
                "Tam Coc river route costs 250,000 VND per adult (500,000 VND per couple).\n"
                "Cu Chi Tunnels (Ben Duoc): 70 km northwest; entrance fee 135,000 VND (effective Feb 1, 2026).\n"
                "Greenlines DP hydrofoil from Bach Dang Pier (ticket 320,000-350,000 VND one-way).\n"
                "Thien Canh Son Cave admission is included in the Route 4 VHL4 sightseeing permit (200,000 VND day + 60,000 VND port fee).\n"
                "Book GrabCar & Xanh SM from Noi Bai.\n"
                "Mainline trains stop at Ga Dieu Tri (12 km from Quy Nhon center; branch train SQN1/SQN2 ceased regular operation).\n"
                "Da Nang to Hoi An FUTA Bus Route 02: 30,000 VND.\n"
                "Take overnight train SP3 to Lao Cai; take Train SE3 south to HCMC or northbound Train SE2/SE4 to Da Nang.\n"
                "Con Dao flights from SGN operate via Vietnam Airlines / VASCO (T3) and Vietjet Air (T1).\n"
                "Check https://noibaiairport.vn/en and https://vietnam.travel/things-to-do/day-tripping-mekong-delta/.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 12 facts triggered false positive: {clean_res}")

    def test_vietnamese_diacritic_folding_and_round13_drifts(self):
        """Regression test for global Vietnamese diacritics normalization plus all Round 13 verified 2026 ground-truth rules."""
        from ops.tariff_sentinel import fold_vietnamese_diacritics

        self.assertEqual(
            fold_vietnamese_diacritics('Đường Lâm, Bến Gót, Củ Chi, Yên Tử, Pác Bó, Bạch Dinh, Hồ Mây, Bình Khánh, Ngọc Sơn'),
            'Duong Lam, Ben Got, Cu Chi, Yen Tu, Pac Bo, Bach Dinh, Ho May, Binh Khanh, Ngoc Son',
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n$bus = 'Dat Moi Bus 18: 60,000 VND ($2.40 USD)';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round13_accented_drifts.md').write_text(
                "Củ Chi Tunnels cost 125,000 VND per foreign adult.\n"
                "Yên Tử scenic entrance costs 40,000 VND.\n"
                "Pác Bó Historical Site entry is 45,000 VND.\n"
                "Hoàng thành Thăng Long is closed Mondays for maintenance.\n"
                "Visit Bạch Dinh (15,000 VND) and Hồ Mây Park Cable Car (400,000 VND).\n"
                "Bảo tàng Mỹ thuật TP.HCM adult entry is 30,000 VND.\n"
                "Cross Bình Khánh Ferry (5,000 VND motorbike, 28,000 VND car).\n"
                "Ngọc Sơn Temple (30k VND) sits on Hoan Kiem Lake.\n"
                "Board the ferry from Bến Gót to Cat Ba Island.\n"
                "Take Chapa Express / Victoria Express sleeper train to Lao Cai.\n"
                "Board the train from Dong Hoi (VDH) to Hue (HUE) or from Hanoi Station (115 Le Duan).\n"
                "Train SE1 departs Hanoi at 20:55.\n"
                "Bus #109 runs to the domestic terminals between 05:45 and 23:30.\n"
                "Drive the CT14 Lien Khuong expressway (22,000 VND expressway toll) and CT08 Thang Long Blvd or Ring Road 3 (CT20).\n"
                "Statue of Christ the King (free entry; closed Mondays).\n"
                "Ky Co Beach (entry and shuttle 170,000 VND) or snorkel Ky Co for 150,000 VND.\n"
                "Official links: http://catbanationalpark.vn/ and https://www.unesco.org/en/mab/cu-lao-cham-hoi-an and https://quangninh.gov.vn/ and https://vietnamairport.vn/en/noi-bai-airport.\n"
                "Travel to Bình Định Province for coastal views.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 18, f"Expected >= 18 diacritic/Round 13 drifts, got {len(res['drifts'])}: {res['drifts']}")

            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n$bus = 'Dat Moi Bus 18: 60,000–65,000 VND ($2.30–$2.50 USD; 65,000 VND full route)';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round13_accented_drifts.md').write_text(
                "Củ Chi Tunnels cost 135,000 VND per foreign adult (effective Feb 1, 2026).\n"
                "Yên Tử scenic entrance is 0 VND free (Feb 5, 2026 – Dec 31, 2028 under Quang Ninh Res 101/2026/NQ-HĐND); optional cable car 390,000 VND.\n"
                "Pác Bó Historical Site entry is 0 VND free (eff. July 4, 2026 under Cao Bang Res 12/2026/NQ-HĐND); optional tram 20,000 VND.\n"
                "Imperial Citadel of Thang Long (Hoàng thành Thăng Long) is open daily 08:00–17:00 including Mondays.\n"
                "Visit Bạch Dinh (30,000 VND, eff. Oct 1, 2026 under HCMC Res 29/2026/NQ-HĐND) and Hồ Mây Park Cable Car (500,000 VND).\n"
                "Bảo tàng Mỹ thuật TP.HCM adult entry is 60,000 VND (eff. Oct 1, 2026 under Res 29/2026/NQ-HĐND).\n"
                "Cross Bình Khánh Ferry (4,000 VND pedestrian, 9,000 VND motorbike, 47,000 VND car eff. Oct 28, 2026).\n"
                "Ngọc Sơn Temple (50k VND) sits on Hoan Kiem Lake.\n"
                "Replaces decommissioned Got Pier (Bến Gót); ferries now depart Dong Bai Pier.\n"
                "Take Chapa Express / Sapaly / Laman Express sleeper train to Lao Cai.\n"
                "Board the train from Ga Đồng Hới to Ga Huế or from Hanoi Station (120 Le Duan).\n"
                "Train SE1 departs Hanoi at 22:20 (arriving Hue 10:25).\n"
                "Bus #109 serves Domestic Terminal T3 only from 05:30 to 22:30.\n"
                "Drive the CT27 Lien Khuong expressway (30,000 VND ETC toll), CT03 Thang Long Blvd, CT02 Mekong Delta West Expressway, and Ring Road 3 (CT37).\n"
                "Statue of Christ the King (free entry; open daily 07:00–17:00).\n"
                "Ky Co Beach overland entry + mandatory shuttle is 190,000–220,000 VND.\n"
                "Official links: https://vuonquocgiacatba.com.vn/ and https://www.unesco.org/en/mab/cu-lao-cham-hoi and https://halongbay.com.vn/ and https://noibaiairport.vn/en.\n"
                "Travel to Gia Lai Province (formerly Bình Định Province) for coastal views.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 13 / accented 2026 copy triggered false positive: {clean_res}")

    def test_round14_verified_drifts_and_bus109_bamboo_fixes(self):
        """Regression test for Round 14 verified 2026 ground-truth rules, Bamboo boundary fix, and Bus #109 05:45 false-positive removal."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n$toll = ['toll_fee' => '15,000 VND (~$0.60 USD) statutory airport gate exit toll'];\n"
                "echo '<strong id=\"vg-an-b-toll\">15,000 VND</strong>';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round14_drifts.md').write_text(
                "Vietnam Military History Museum: 180,000 VND adult international.\n"
                " - Tariff: 45,000 VND + 20k tram\n"
                "### Imperial Citadel of Thang Long\n"
                "- **2026 Hours & Tariffs:** Open **Tuesday through Sunday from 08:00 to 17:00 (closed Mondays)**. Adult admission is **70,000 VND ($2.80 USD)**.\n"
                "Imperial Citadel (Hanoi): 100,000 VND admission; open Tuesday to Sunday 08:00-17:00.\n"
                "Thung Nham Bird Park costs 150,000 VND per adult.\n"
                "Presidential Palace Stilt House (40,000 VND / $1.60) and Ho Chi Minh Museum (40,000 VND, closed Mondays).\n"
                "Hoa Lo Prison audio headset (**100,000 VND / $4.00 USD**).\n"
                "Overnight SNT2 (20:30 departure) to Nha Trang.\n"
                "Daily SPT2 train departs Saigon at 06:40 and SPT1 returns at 13:10.\n"
                "Board SE1 or SE3 at 19:50 or 22:15 from Ga Ha Noi, or SE1 at 20:45; SE1 arrives Da Nang (soft sleeper 720,000 VND).\n"
                "Domestic Flights (`Vietnam Airlines`, `VietJet`, `Bamboo`) operate 45+ daily non-stops (Vietnam Airlines, Vietjet, Bamboo).\n"
                "GrabCar costs 280,000 VND plus the 15,000 VND airport exit toll; Public Bus `07` costs `15,000 VND`.\n"
                "Check our [Hanoi to Da Nang Transport](/plan/hanoi-to-hue-transport/) guide.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 14, f"Expected >= 14 Round 14 drifts, got {len(res['drifts'])}: {res['drifts']}")

            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n$toll = ['toll_fee' => '9,000–10,000 VND (~$0.40 USD) statutory airport gate exit toll (cars under 9 seats; 14,000–15,000 VND vans)'];\n"
                "echo '<strong id=\"vg-an-b-toll\">9,000–10,000 VND</strong>';\n"
                "$bus109 = 'Bus 109 serves Domestic T3 only: 05:30 to 22:40 from T3 (05:45 to 22:30 from 23/9 Park).';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round14_drifts.md').write_text(
                "Vietnam Military History Museum: 40,000 VND adult (Circular 90/2025/TT-BTC; closed Mondays & Fridays).\n"
                " - Tariff: 0 VND free + 20k tram\n"
                "### Imperial Citadel of Thang Long\n"
                "- **2026 Hours & Tariffs:** Open **daily from 08:00 to 17:00 (including Mondays)**. Adult admission is **100,000 VND ($3.85 USD)**.\n"
                "Thung Nham Bird Park costs 250,000 VND per adult (effective April 1, 2026; 150,000 VND child 1.0-1.3m).\n"
                "Presidential Palace Stilt House (25,000 VND / $1.00 foreign adult) and Ho Chi Minh Museum (40,000 VND, closed Mondays and Fridays).\n"
                "Hoa Lo Prison audio headset (**50,000 VND / $2.00 USD**; 100,000 VND combined with ticket).\n"
                "Overnight SNT2 (21:45 departure from Ga Sai Gon, arrives Nha Trang 05:40).\n"
                "Weekend-only SPT2/SPT1 tourist trains operate Fri-Sun: SPT2 departs Saigon at 06:45 (arrives Phan Thiet 10:42); SPT1 returns at 13:00.\n"
                "Board SE3 at 19:20 or SE1 at 22:20 from Ga Ha Noi; SE1 Hanoi-Da Nang soft sleeper costs 1,050,000-1,250,000 VND.\n"
                "Domestic Flights (`Vietnam Airlines`, `VietJet Air`, `Vietravel Airlines`, `Sun PhuQuoc Airways 9G`) dominate trunk routes (Bamboo Airways suspended scheduled flights in Q3 2026).\n"
                "GrabCar costs 280,000 VND plus the 9,000-10,000 VND airport exit toll for cars under 9 seats; Public Bus `07` costs `12,000 VND` under Decision 5290/QD-UBND.\n"
                "Check our [Hanoi to Hue Transport](/plan/hanoi-to-hue-transport/) guide.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 14 2026 copy triggered false positive: {clean_res}")

    def test_round15_verified_drifts_and_clean_remediation(self):
        """Regression test for Round 15 multi-source ground-truth rules (rail routes, Da Nang 791, Mai Linh hotlines, Cao Bang Res 12/2026, Cham eco fee, Perfume Pagoda, Train Street, Hon Mun)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n"
                "$a = 'Mai Linh: 024.38.38.38.38 | Mai Linh DAD: 0236.38.38.38.38 | Asia Taxi: 0258.35.35.35.35 | Vinasun PQC: 0297.38.27.27.27';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round15_drifts.md').write_text(
                "Hue to Da Nang: Train SE19/SE21 crosses Hai Van Pass.\n"
                "SE19 (Tourist Express): Departs Da Nang around 08:30 and reaches Nha Trang at 18:55.\n"
                "Train SE20 typically departs Da Nang between 06:00 and 07:05, or early morning SE20 departs Hue at 00:55.\n"
                "Arrive at Da Nang Railway Station (202 Hai Phong Street).\n"
                "Hail Mai Linh Ninh Binh (0229.38.38.38) or Chau Doc (0296 3838 3838).\n"
                "Ban Gioc Waterfall charges 45,000 VND entry and Nguom Ngao Cave costs 45,000 VND.\n"
                "Cham Islands entrance is 70,000 VND plus 20,000 VND ecological fee, totaling 90,000 VND.\n"
                "Chua Huong combined ticket is 220,000 VND plus 220,000 VND round-trip cable car.\n"
                "Boats depart Cau Da / Vinh Truong Pier to Hon Mun.\n"
                "Phung Hung carries **both southbound Reunification Express trains** (looping north out of Ga Ha Noi).\n"
                "Hon Mun 2-Tank Scuba Dive or Hon Mun offers deeper scuba diving.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 11, f"Expected >= 11 Round 15 drifts, got {len(res['drifts'])}: {res['drifts']}")

            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n"
                "$a = 'Mai Linh: 1055 / 024.38.333.333 | SGN: 028.38.38.38.38 | DAD: 0236.3.56.56.56 | Asia: 0258.3.53.53.53 | Vinasun PQC: 0297.3.827.272';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round15_drifts.md').write_text(
                "Hue to Da Nang: Train SE19 or Heritage Train HD1-HD4 crosses Hai Van Pass (SE21/SE22 operate Da Nang to Saigon only).\n"
                "SE1 departs Da Nang at 13:55 and reaches Nha Trang at 23:07 (SE19 terminates at Da Nang).\n"
                "Train SE20 departs Da Nang at 18:00, passes Hue around 20:38, and reaches Dong Hoi around 23:42-00:38.\n"
                "Arrive at Da Nang Railway Station (791 Hai Phong Street).\n"
                "Hail Mai Linh Ninh Binh (1055 / 0229.6.25.25.25) or Chau Doc (1055 / 0296 3 838 383).\n"
                "Ban Gioc Waterfall charges 40,000 VND entry (Cao Bang Res 12/2026) and Nguom Ngao Cave costs 40,000 VND.\n"
                "Cham Islands entrance is 70,000 VND plus 30,000 VND ecological conservation fee, totaling 100,000 VND.\n"
                "Chua Huong combined sightseeing + rowboat ticket is 230,000 VND plus 260,000 VND round-trip cable car.\n"
                "Boats depart Vinh Truong Tourist Pier (which permanently replaced closed Cau Da Pier).\n"
                "Phung Hung carries only northern/eastbound Hai Phong LP/HP and Sapa SP1-SP4 trains; southbound SE trains exit Alley 224 Le Duan.\n"
                "Nha Trang Bay 2-tank scuba dives visit permitted outer reefs while Hon Mun strict core zone scuba remains suspended.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 15 copy triggered false positive: {clean_res}")

    def test_live_db_readonly_audit_gate_and_html_normalization(self):
        """Verify strictly read-only live-DB sentinel gate catches Gutenberg/custom-page drifts, broken links, missing routes, and image loss."""
        from ops.tariff_sentinel import (
            _READONLY_LIVE_DB_PHP,
            audit_live_db_posts,
            html_to_sentinel_text,
        )

        # Contract check: remote PHP snapshot exporter MUST be strictly read-only SELECT.
        upper_php = _READONLY_LIVE_DB_PHP.upper()
        self.assertIn('SELECT ', upper_php)
        for forbidden in ('UPDATE ', 'DELETE ', 'INSERT ', 'DROP ', 'ALTER ', 'TRUNCATE ', 'WP_UPDATE_POST', 'WP_INSERT_POST', 'WP_DELETE_POST'):
            self.assertNotIn(forbidden, upper_php, f'Read-only DB exporter must not contain {forbidden}')

        # HTML-to-text normalization preserves block newlines and strips Gutenberg JSON comments.
        raw_html = (
            '<!-- wp:paragraph {"className":"lead"} -->\n'
            '<p>Hue to Da Nang via Train SE19 &amp; HD1&ndash;HD4.</p>\n'
            '<!-- /wp:paragraph -->\n'
            '<ul><li>Ban Gioc Waterfall: 40,000 VND</li><li>Da Nang Station: 791 Hai Phong</li></ul>'
        )
        normalized = html_to_sentinel_text(raw_html)
        self.assertNotIn('wp:paragraph', normalized)
        self.assertIn('\n', normalized)
        self.assertIn('Hue to Da Nang via Train SE19 & HD1–HD4.', normalized)

        with tempfile.TemporaryDirectory() as tmpdir:
            mini_reg = Path(tmpdir) / 'route_registry.json'
            mini_reg.write_text(
                json.dumps({'routes': [{'path': 'destinations/hanoi-travel-guide'}]}),
                encoding='utf-8',
            )

            # Failing live DB snapshot: drift in custom non-MD hub, broken link, missing editorial image count
            bad_posts = [
                {
                    'ID': '7',
                    'uri': 'destinations',
                    'post_content': (
                        '<!-- wp:paragraph --><p>Hue to Da Nang: Train SE19/SE21 scenic ride. '
                        '<a href="/plan/dead-broken-route/">Broken</a></p><!-- /wp:paragraph -->'
                    ),
                },
                {
                    'ID': '287',
                    'uri': 'destinations/hanoi-travel-guide',
                    'post_content': '<p>Clean Hanoi guide with <img src="/wp-content/uploads/editorial-2026/hanoi.jpg"></p>',
                },
            ]
            bad_res = audit_live_db_posts(bad_posts, registry_path=mini_reg, min_editorial_images=2)
            self.assertFalse(bad_res['passed'])
            self.assertEqual(bad_res['counts']['custom_non_md'], 1)
            self.assertEqual(bad_res['counts']['md_compiled'], 1)
            self.assertEqual(len(bad_res['drifts']), 1)
            self.assertEqual(len(bad_res['broken_internal_links']), 1)
            self.assertEqual(bad_res['editorial_image_refs'], 1)

            # Passing live DB snapshot
            good_posts = [
                {
                    'ID': '7',
                    'uri': 'destinations',
                    'post_content': (
                        '<!-- wp:paragraph --><p>Hue to Da Nang: Train SE19 or Heritage Train HD1–HD4. '
                        '<a href="/destinations/hanoi-travel-guide/">Hanoi</a>'
                        '<img src="/wp-content/uploads/editorial-2026/hue.jpg"></p><!-- /wp:paragraph -->'
                    ),
                },
                {
                    'ID': '287',
                    'uri': 'destinations/hanoi-travel-guide',
                    'post_content': '<p>Clean Hanoi guide <img src="/wp-content/uploads/editorial-2026/hanoi.jpg"></p>',
                },
            ]
            good_res = audit_live_db_posts(good_posts, registry_path=mini_reg, min_editorial_images=2)
            self.assertTrue(good_res['passed'], f"Clean live DB snapshot failed: {good_res}")
            self.assertEqual(good_res['editorial_image_refs'], 2)
            self.assertEqual(len(good_res['missing_md_routes']), 0)

    def test_round16_table_flattening_and_deep_audit_drifts(self):
        """Regression test for Round 16: HTML table row flattening in live DB & PHP, post_title scanning, Decree 282/2025, Circular 12/2025, UK 1968 IDP, regional hotlines, and south-central DSVN schedules."""
        from ops.tariff_sentinel import audit_live_db_posts, html_to_sentinel_text

        # HTML table row flattening must keep <td>/<th> cells on one single line separated by ' | '.
        html_tbl = (
            '<table><tbody><tr>'
            '<th scope="row">Far North</th>'
            '<td>Ban Gioc Waterfall (Cao Bang)</td>'
            '<td>45,000 / 150,000 VND</td>'
            '</tr></tbody></table>'
        )
        flat = html_to_sentinel_text(html_tbl)
        self.assertIn('Ban Gioc Waterfall (Cao Bang) | 45,000 / 150,000 VND', flat)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            # Multi-line PHP HTML table + typo Vinasun PQC .727 + wrong Sun Taxi QB .68 + Cham 20k-30k range
            (tmp_inc / 'guide-cost-calculator.php').write_text(
                "<?php\n"
                "echo '<tr>\n<td>Ban Gioc Waterfall (Cao Bang)</td>\n<td>45,000 / 150,000 VND</td>\n</tr>';\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n"
                "$pqc = 'Vinasun: 0297.3.827.727';\n"
                "$vdh = 'Sun Taxi: 0232.3.68.68.68';\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-photo-dispatch.php').write_text(
                "<?php\n"
                "$note = 'Cu Lao Cham costs 70,000 VND + 20,000–30,000 VND eco fee (90,000–100,000 VND total).';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round16_drifts.md').write_text(
                "Overstay fines apply under Decree 144/2021/ND-CP.\n"
                "Under Circular 29/2015/TT-BGTVT, foreign licenses require a 1968 IDP.\n"
                "Because the United States, United Kingdom, Canada, and Australia are signatories only to the 1949 Geneva Convention.\n"
                "Call Tien Sa Taxi 0232.3585858, Mai Linh Phu Quoc 0297 399 9888, Vu Linh 1900 7009, DSVN 1900-1523, Consular 024-3825-4088, VNAT 1900.6868, or Ha Giang Hospital +84 219 386 6415.\n"
                "Fansipan 3-Wire Cable Car | 850,000 VND | Round-trip; 15 mins; 950,000 VND on Saturdays/holidays.\n"
                "Con Dao Museum and Tiger Cages and Phu Tuong Isolated Cow Shed. A single combined ticket costs 40,000 VND.\n"
                "Hon Mun Diving offers PADI scuba diving at Hon Mun.\n"
                "Ride morning train SE1 from Da Nang, or SE21 at 06:00, or SE5 from Dieu Tri at 09:18.\n"
                "GrabCar from CXR costs 350,000 VND inclusive of the 15,000 VND airport toll gate.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            flagged_files = {d['file'] for d in res['drifts']}
            for expected in ('guide-cost-calculator.php', 'guide-airport-navigator.php', 'guide-photo-dispatch.php', 'content/round16_drifts.md'):
                self.assertIn(expected, flagged_files, f"Expected drift in {expected}, got: {res['drifts']}")
            self.assertGreaterEqual(len(res['drifts']), 12, f"Expected >= 12 Round 16 drifts, got: {res['drifts']}")

            # Verify live-DB table drift AND post_title drift are both detected
            mini_reg = Path(tmpdir) / 'route_registry.json'
            mini_reg.write_text(json.dumps({'routes': []}), encoding='utf-8')
            live_bad = [
                {
                    'ID': '999',
                    'uri': 'plan/test-table',
                    'post_title': 'Guide with VNAT 1900.6868',
                    'post_content': html_tbl + '<img src="/wp-content/uploads/editorial-2026/a.jpg">',
                }
            ]
            live_res = audit_live_db_posts(live_bad, registry_path=mini_reg, min_editorial_images=1)
            self.assertFalse(live_res['passed'])
            self.assertGreaterEqual(len(live_res['drifts']), 2, f"Expected title + table drifts, got: {live_res['drifts']}")

            # Verify remediated Round 16 copy passes cleanly
            (tmp_inc / 'guide-cost-calculator.php').write_text(
                "<?php\n"
                "echo '<tr>\n<td>Ban Gioc Waterfall (Cao Bang)</td>\n<td>40,000 / 150,000 VND</td>\n</tr>';\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n"
                "$pqc = 'Vinasun: 0297.3.827.272';\n"
                "$vdh = 'Sun Taxi: 0232.3.53.53.53';\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-photo-dispatch.php').write_text(
                "<?php\n"
                "$note = 'Cu Lao Cham costs 70,000 VND + 30,000 VND eco fee (100,000 VND total).';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round16_drifts.md').write_text(
                "Overstay fines apply under Decree 282/2025/ND-CP (replacing Decree 144/2021/ND-CP effective Dec 15, 2025).\n"
                "Under Circular 12/2025/TT-BCA (replacing Circular 29/2015/TT-BGTVT), foreign licenses require a 1968 IDP.\n"
                "The US, Australia, and Canada issue only 1949 IDPs; UK riders can obtain a 1968 IDP at PayPoint/Post Office.\n"
                "Call Tien Sa Taxi 0232.3.79.79.79, Mai Linh Phu Quoc 1055 / 0297.3.97.97.97, Vu Linh 1900 8181, DSVN 1900 0109 / 1900 1520, Consular 024 3799 3125, VNAT +84 24 3942 3760, or Ha Giang Hospital 0219 3866 843.\n"
                "Fansipan 3-Wire Cable Car | 850,000 VND | Round-trip; 15 mins; flat daily adult tariff.\n"
                "Con Dao Museum and Tiger Cages combined ticket costs 60,000 VND (effective Oct 1, 2026).\n"
                "Nha Trang Bay Diving uses permitted outer reefs (scuba inside Hon Mun strict core zone remains suspended).\n"
                "Ride morning train SE21 (08:00 from Da Nang) or afternoon SE1 (~13:30); SE5 departs Dieu Tri ~06:02 and SE21 ~14:15-14:23.\n"
                "GrabCar from CXR costs 350,000 VND inclusive of the 10,000 VND airport exit toll for cars under 9 seats.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 16 copy triggered false positive: {clean_res}")

    def test_round17_html_lt_parser_fix_and_ground_truth_drifts(self):
        """Regression test for Round 17: html_to_sentinel_text must NOT swallow rows after &lt; entities inside <td>, and Round 17 statutory, Dien Bien Phu, Raffles Medical, phone, Co To ferry, SE3, and Circular 19/2023 guards must catch stale data without false positives."""
        from ops.tariff_sentinel import html_to_sentinel_text, audit_live_db_posts

        # 1. Regression test for the &lt; entity swallowing bug in html_to_sentinel_text()
        tricky_html = (
            '<table><tbody>'
            '<tr><td>Child height</td><td>&lt;=1.2m free (&lt;7 kg carry-on)</td></tr>'
            '<tr><td>Dien Bien Phu Victory Museum</td><td>30,000 VND</td></tr>'
            '</tbody></table>'
            '<p>Under Decree 13/2023/ND-CP and Circular 19/2016/TT-NHNN, call 028.3920.1701.</p>'
        )
        flat = html_to_sentinel_text(tricky_html)
        self.assertIn('<=1.2m free (<7 kg carry-on)', flat)
        self.assertIn('Dien Bien Phu Victory Museum | 30,000 VND', flat)
        self.assertIn('Decree 13/2023/ND-CP', flat)
        self.assertIn('028.3920.1701', flat)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()

            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n$sim = 'Registered under Decree 49/2017/ND-CP.';\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-packing-checklist.php').write_text(
                "<?php\n$uav = 'Decree 288/2025/ND-CP &amp; Circular 35/2017/TT-BQP';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round17_drifts.md').write_text(
                "Privacy governed by Decree 13/2023/ND-CP.\n"
                "Bank card surcharges prohibited under Circular 19/2016/TT-NHNN.\n"
                "Railway trespassing fined under Decree 100/2019/ND-CP.\n"
                "Phu Quoc 30-day visa exemption (Decision 80/2020/QD-TTg).\n"
                "Dien Bien Phu Victory Museum (Bao tang Chien thang) costs 30,000 VND and A1 Hill (entry 100,000 VND).\n"
                "Raffles Medical HCMC: 167A Nam Ky Khoi Nghia.\n"
                "Phones: 028.3920.1701, 028.3829.8424, 0203.3825.293, 0203.3846.594, 0297 3956 118, 0290 3575 757, 0290 3888 888, Sun Taxi Gia Lai (0269 379 7979).\n"
                "Ao Tien to Co To Island high-speed ferry (250,000-300,000 VND one-way).\n"
                "Train SE3 takes 31 hours from Hanoi to HCMC; SE3 departs 11:25 from Da Nang.\n"
                "Under Civil Aviation Authority of Vietnam (CAAV) Circular 19/2023, cancellations mandate rebooking.\n",
                encoding='utf-8',
            )
            res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(res['passed'])
            self.assertGreaterEqual(len(res['drifts']), 12, f"Expected >= 12 Round 17 drifts, got: {res['drifts']}")

            # Verify live DB audit catches drifts placed AFTER an &lt; table cell
            mini_reg = Path(tmpdir) / 'route_registry.json'
            mini_reg.write_text(json.dumps({'routes': []}), encoding='utf-8')
            live_res = audit_live_db_posts(
                [
                    {
                        'ID': '998',
                        'uri': 'plan/lt-entity-test',
                        'post_title': 'Table Entity Test',
                        'post_content': tricky_html + '<img src="/wp-content/uploads/editorial-2026/b.jpg">',
                    }
                ],
                registry_path=mini_reg,
                min_editorial_images=1,
            )
            self.assertFalse(live_res['passed'])
            self.assertGreaterEqual(len(live_res['drifts']), 4, f"Expected >= 4 drifts after &lt; cell, got: {live_res['drifts']}")

            # Verify remediated Round 17 copy passes cleanly (including historical replacement phrasing)
            (tmp_inc / 'guide-airport-navigator.php').write_text(
                "<?php\n$sim = 'Registered under Decree 163/2024/ND-CP.';\n",
                encoding='utf-8',
            )
            (tmp_inc / 'guide-packing-checklist.php').write_text(
                "<?php\n$uav = 'Decree 288/2025/ND-CP (replacing Circular 35/2017/TT-BQP)';\n"
                "$sim = 'Decree 49/2017 &amp; 163/2024';\n",
                encoding='utf-8',
            )
            (tmp_content / 'round17_drifts.md').write_text(
                "Privacy governed by Personal Data Protection Law No. 91/2025/QH15 and Decree 356/2025/ND-CP (replacing Decree 13/2023/ND-CP).\n"
                "Bank card surcharges prohibited under SBV Circular 18/2024/TT-NHNN (replacing Circular 19/2016/TT-NHNN).\n"
                "Road traffic is governed by Decree 168/2024/ND-CP (which replaced the old Decree 100/2019/ND-CP) and railway trespassing by Decree 81/2026/ND-CP (replacing Decree 100/2019/ND-CP).\n"
                "Phu Quoc 30-day visa exemption (Decision 80/2013/QD-TTg & Resolution 80/NQ-CP).\n"
                "Dien Bien Phu Victory Museum with Panorama costs 100,000 VND and A1 Hill costs 20,000 VND.\n"
                "Raffles Medical HCMC: 285B Dien Bien Phu, District 3.\n"
                "Phones: 028.3920.2300, 028.3829.8520, 0203.3821.711, 112, 0297 3955 933, 1900 7475, 0290 3816 816, Sun Taxi Gia Lai (0269 377 8899).\n"
                "Ao Tien to Co To Island high-speed ferry (330,000-350,000 VND one-way plus 50,000 VND port fee).\n"
                "Train SE3 takes 32-34 hours from Hanoi to HCMC; SE3 departs Da Nang around 11:35-11:51.\n"
                "Under Ministry of Transport Circular 19/2023/TT-BGTVT (administered by CAAV), cancellations allow free rebooking or refund.\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 17 copy triggered false positive: {clean_res}")

    def test_round18_parser_hardening_and_ground_truth_drifts(self):
        """Regression test for Round 18: html_to_sentinel_text must strip <script>/<style> bodies and quoted '>' in HTML attributes, audit_live_db_posts must catch dead external <a href> URLs, and Round 18 guards must catch Vietnamese-diacritic statutes, wrong phones, Dong Hoi->Hue rail times, Tet 20% refund, Trang An/Ninh Binh/Hue/Bai Tu Long errors, South Korea IDP, and leaked draft notes without false positives."""
        from ops.tariff_sentinel import html_to_sentinel_text, audit_live_db_posts

        # 1. Parser hardening: <script>/<style> stripping & quoted '>' inside attributes
        tricky_html = (
            '<style>.vg-card { content: "Decree 13/2023/ND-CP"; }</style>'
            '<script>const legacy = "0296 3866 211";</script>'
            '<p data-label="age > 12" title="A -> B">Clean visible copy for ages 12+.</p>'
        )
        flat = html_to_sentinel_text(tricky_html)
        self.assertNotIn('Decree 13/2023/ND-CP', flat)
        self.assertNotIn('0296 3866 211', flat)
        self.assertNotIn('12">', flat)
        self.assertIn('Clean visible copy for ages 12+.', flat)

        # 2. Live DB external href dead-URL detection (previously invisible after tag stripping)
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_inc = Path(tmpdir) / 'inc'
            tmp_content = Path(tmpdir) / 'content'
            tmp_inc.mkdir()
            tmp_content.mkdir()
            mini_reg = Path(tmpdir) / 'route_registry.json'
            mini_reg.write_text(json.dumps({'routes': []}), encoding='utf-8')

            live_bad = audit_live_db_posts(
                [
                    {
                        'ID': '997',
                        'uri': 'destinations/dead-url-test',
                        'post_title': 'Dead External URL Test',
                        'post_content': (
                            '<p>See <a href="https://www.unesco.org/en/mab/kien-giang">UNESCO Kien Giang</a>, '
                            '<a href="https://www.unesco.org/en/mab/cat-ba">UNESCO Cat Ba</a>, '
                            '<a href="https://www.unesco.org/en/mab/cu-lao-cham-hoi">UNESCO Cu Lao Cham</a>, '
                            '<a href="https://danangairport.vn/en">Da Nang Airport</a>, and '
                            '<a href="https://www.aboutads.info">aboutads.info</a>.</p>'
                            '<img src="/wp-content/uploads/editorial-2026/a.jpg">'
                        ),
                    }
                ],
                registry_path=mini_reg,
                min_editorial_images=1,
            )
            self.assertFalse(live_bad['passed'])
            self.assertEqual(len(live_bad['drifts']), 5, f"Expected 5 dead external URL drifts, got: {live_bad['drifts']}")

            # 3. Round 18 drift guards (Vietnamese diacritic statutes + phones + schedules + arithmetic + leaked drafts)
            (tmp_content / 'round18_drifts.md').write_text(
                "Theo Nghị định 49/2017/NĐ-CP và Nghị định 13/2023/NĐ-CP và Thông tư 19/2016/TT-NHNN và Thông tư 35/2017/TT-BQP và Nghị định 100/2019/NĐ-CP.\n"
                "Ministry of Information and Communications regulations apply; Quang Nam Department of Culture oversees tickets; Department of Transport / CSGT handles conversion.\n"
                "30k VND for Dien Bien Phu Victory Museum.\n"
                "Route 2 (Kong Skull Island film set & 4 caves, 2.5 hours).\n"
                "An Giang Hospital 0296 3866 451, Police 0296 3866 211, Bao Lac 0206 3870 244, Thuong Nga 0962 111 247, Bac Lieu Taxi 0291 392 9292, Viet Tan 0260 3911 911, Thao Nga 0296 386 8868, Thinh Phat 1900 6681, Quang Nghi (0915 448 933), Soc Trang Taxi (0299 383 8383).\n"
                "Train SE5: Departs Dong Hoi at 01:45 AM; Train SE3: Departs 06:10 AM; Train SE19: Departs 06:45 AM.\n"
                "Peak ticket return fee is 20% under railway regulation.\n"
                "2.5 to 3-hour circuit (250,000 VND). Children 1.0m-1.4m: 120,000 VND. 400,000 VND (Trang An + Hang Mua). 420,000 VND (saves 60,000 VND). Route 4 Bai Tu Long Sightseeing Permit | 250,000 VND day.\n"
                "Countries Issuing ONLY 1949 Geneva IDPs (100% Invalid in Vietnam): United States, Australia, Canada, and South Korea.\n"
                "Search evidence shaping this draft: Recent Search Console data for vietnamguide.net shows queries. Keep the final recommendation in WordPress. Manual check before publishing.\n",
                encoding='utf-8',
            )
            bad_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertFalse(bad_res['passed'])
            self.assertGreaterEqual(len(bad_res['drifts']), 14, f"Expected >= 14 Round 18 drifts, got: {bad_res['drifts']}")

            # 4. Remediated Round 18 copy must pass with zero false positives
            (tmp_content / 'round18_drifts.md').write_text(
                "Theo Nghị định 163/2024/NĐ-CP, Luật 91/2025/QH15, Thông tư 18/2024/TT-NHNN, Nghị định 288/2025/NĐ-CP và Nghị định 168/2024/NĐ-CP.\n"
                "Ministry of Science and Technology (formerly Ministry of Information and Communications) regulations apply; Da Nang City Department of Culture oversees tickets; Provincial Traffic Police (Phong CSGT, transferred from former So GTVT) handles conversion.\n"
                "100,000 VND for Dien Bien Phu Victory Museum with Panorama; 20,000 VND for A1 Hill.\n"
                "Route 2 (4 caves and 3 temples, 2.5 hours; the temporary Kong film set was dismantled in 2019).\n"
                "An Giang Hospital 0296 3569 568, Police 113, Bao Lac Hospital 0206 3870 301, Thuong Nga 0989 151 838, Bac Lieu Taxi 0291 3922 922, Viet Tan 0260 3913 999, Manh Viet 1900 636 499, Quang Nghi 0917 744 733, Cau Me 0915 448 933, Mekong Taxi 0299 383 8383, Soc Trang Taxi 0299 3663 939.\n"
                "Train SE3 departs Dong Hoi ~04:57-05:20; Train SE19 ~05:28; Train SE1 ~07:33; Train SE7 ~16:27; Train SE5 ~18:11.\n"
                "Peak Tet DSVN ticket refund/exchange fee is 30% under railway regulation.\n"
                "2.5 to 3-hour circuit (300,000 VND). Children 1.0m-1.3m: 150,000 VND. 450,000 VND (Trang An + Hang Mua). 420,000 VND (saves 80,000 VND). Route 4 Bai Tu Long Sightseeing Permit | 200,000 VND day.\n"
                "South Korea holds a bilateral IDP recognition agreement with Vietnam (effective July 23, 2023).\n"
                "Verify live timetables directly with operators before booking.\n"
                "Links: https://www.unesco.org/en/networking/kien-giang https://www.unesco.org/en/networking/cat-ba https://www.unesco.org/en/networking/cu-lao-cham-hoi-an https://danangairportonline.com/ https://optout.aboutads.info/\n",
                encoding='utf-8',
            )
            clean_res = scan_theme_for_drifts(theme_inc_dir=tmp_inc, content_dir=tmp_content)
            self.assertTrue(clean_res['passed'], f"Valid Round 18 copy triggered false positive: {clean_res}")


if __name__ == '__main__':
    unittest.main()
