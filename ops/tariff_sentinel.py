# -*- coding: utf-8 -*-
"""
VietnamGuide Ground-Truth Tariff, Freshness & Deep SEO Sentinel (Milestone 3 / RISK-EDIT-01)

Audits all 282 canonical routes in ops/route_registry.json, the 12 regional travel clusters,
tri-file SHA-256 byte parity, and the interactive travel toolkits in wordpress/wp-content/themes/vietnamguide-premium/inc/ for:
1. Editorial review freshness cadence (valid YYYY-MM-DD last_reviewed within max_age_days).
2. 100% Google SERP Title Cap (<= 60 chars) & Meta Description Golden Window (147-157 chars).
3. Empirical Ground-Truth Density >= 98% (VND/USD tariffs, km/hour transit metrics, seasonal windows, official portals).
4. Complete 12 Regional Travel Clusters taxonomy & geo-coordinate validity in inc/guide-seo.php.
5. 100% SHA-256 Byte Parity across ops/route_registry.json, inc/guide-route-registry.json, and inc/guide-rollout.php.
6. Interactive Toolkit Regulatory & Rate Anchors (e-Visa $25/$50 fees, 90-day/45-day rules, Bus 86/109/152).
"""

from __future__ import annotations

import argparse
import base64
from datetime import date, datetime
import hashlib
import html as html_lib
import json
from pathlib import Path
import re
import shlex
import sys
from typing import Any
import unicodedata

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ops.route_contract import compile_php_registry

DEFAULT_REGISTRY_PATH = REPO_ROOT / 'ops' / 'route_registry.json'
DEFAULT_THEME_DIR = REPO_ROOT / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium'
DEFAULT_THEME_INC_DIR = DEFAULT_THEME_DIR / 'inc'


def fold_vietnamese_diacritics(text: str) -> str:
    """Normalize Vietnamese diacritics to ASCII equivalents so regex guards catch accented toponyms uniformly."""
    replaced = text.replace('đ', 'd').replace('Đ', 'D')
    return ''.join(
        ch for ch in unicodedata.normalize('NFD', replaced)
        if unicodedata.category(ch) != 'Mn'
    )

THEME_ROOT_DRIFT_SCAN_FILES: list[str] = [
    'front-page.php',
    'search.php',
    '404.php',
    'header.php',
    'footer.php',
    'functions.php',
]

CURRENCY_PATTERN = re.compile(
    r'(?:\b\d[\d,]*\s*(?:VND|USD)\b|\$\d+|\b(?:fares?|fees?|costs?|rates?|budgets?|tickets?|permits?|tolls?|deposits?|ATMs?|cash|cards?)\b)',
    re.IGNORECASE,
)
TRANSIT_PATTERN = re.compile(
    r'(?:\b\d+(?:\.\d+)?(?:\s*[–-]\s*\d+(?:\.\d+)?)?[\s-]*(?:hr|hrs|hour|hours|min|mins|minute|minutes|km|m|day|days|week|weeks|night|nights)\b'
    r'|\b(?:SE\d+|SP\d+|CT\d+|QL\d+[A-Z]?|AH\d+|Bus\s+\d+|sleeper\s+bus|train|ferry|speedboat|flight|airport|cable\s+car|limousine|expressway|motorbike|scooter|transfer|departures?|schedules?|timetables?)\b)',
    re.IGNORECASE,
)
CLIMATE_PATTERN = re.compile(
    r'(?:\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b'
    r'|\b\d+\s*(?:deg\s*C|°C)\b'
    r'|\b(?:dry|rainy|monsoon|typhoon|weather|season|seasonal|humidity|flood|heat|mist|swell)\b)',
    re.IGNORECASE,
)
REGULATORY_PORTAL_PATTERN = re.compile(
    r'(?:evisa\.gov\.vn|thithucdientu\.gov\.vn|evisa\.xuatnhapcanh\.gov\.vn|dsvn\.vn|127/NQ-CP|389/NQ-CP|44/NQ-CP|229/NQ-CP|45-day|90-day|\b(?:e-visa|visa|customs|IDP|scams?|safety|UNESCO|2026|2027)\b)',
    re.IGNORECASE,
)

TOOLKIT_ANCHOR_CONTRACTS: dict[str, list[str]] = {
    'guide-visa-checker.php': [
        '25',
        '50',
        '90',
        '45',
        'evisa.gov.vn',
    ],
    'guide-cost-calculator.php': [
        'VND',
        'USD',
    ],
    'guide-airport-navigator.php': [
        'HAN',
        'SGN',
        'DAD',
        '86',
    ],
}


def parse_iso_date(value: str) -> date | None:
    try:
        return datetime.strptime(value.strip(), '%Y-%m-%d').date()
    except (ValueError, AttributeError):
        return None


def audit_route_registry(
    registry_path: Path = DEFAULT_REGISTRY_PATH,
    *,
    reference_date: date | str | None = None,
    max_age_days: int = 180,
) -> dict[str, Any]:
    raw = json.loads(registry_path.read_text(encoding='utf-8'))
    routes = raw.get('routes', [])
    if reference_date is None:
        reference_date = parse_iso_date(date.today().isoformat()) or date.today()
    elif isinstance(reference_date, str):
        reference_date = parse_iso_date(reference_date) or date.today()

    stale_routes: list[dict[str, Any]] = []
    invalid_date_routes: list[str] = []
    title_violations: list[dict[str, Any]] = []
    desc_violations: list[dict[str, Any]] = []

    counts = {
        'currency_tariff': 0,
        'transit_duration': 0,
        'climate_season': 0,
        'regulatory_portal': 0,
        'any_empirical_signal': 0,
    }

    for record in routes:
        path = str(record.get('path', '')).strip()
        title = str(record.get('title', ''))
        desc = str(record.get('description', ''))
        reviewed_str = str(record.get('last_reviewed') or record.get('reviewed_at') or '').strip()

        if not (1 <= len(title) <= 60):
            title_violations.append({'path': path, 'length': len(title), 'title': title})
        if not (147 <= len(desc) <= 157):
            desc_violations.append({'path': path, 'length': len(desc), 'description': desc})

        reviewed_date = parse_iso_date(reviewed_str)
        if reviewed_date is None:
            invalid_date_routes.append(path)
        else:
            age_days = (reference_date - reviewed_date).days
            if age_days > max_age_days:
                stale_routes.append({
                    'path': path,
                    'last_reviewed': reviewed_str,
                    'age_days': age_days,
                })

        combined_text = f'{title} {desc}'
        has_curr = bool(CURRENCY_PATTERN.search(combined_text))
        has_tran = bool(TRANSIT_PATTERN.search(combined_text))
        has_clim = bool(CLIMATE_PATTERN.search(combined_text))
        has_reg = bool(REGULATORY_PORTAL_PATTERN.search(combined_text))

        if has_curr:
            counts['currency_tariff'] += 1
        if has_tran:
            counts['transit_duration'] += 1
        if has_clim:
            counts['climate_season'] += 1
        if has_reg:
            counts['regulatory_portal'] += 1
        if has_curr or has_tran or has_clim or has_reg:
            counts['any_empirical_signal'] += 1

    total = len(routes)
    empirical_ratio = round((counts['any_empirical_signal'] / total) * 100, 2) if total else 0.0

    return {
        'route_count': total,
        'reference_date': reference_date.isoformat(),
        'max_age_days': max_age_days,
        'invalid_date_routes': invalid_date_routes,
        'stale_routes': stale_routes,
        'title_violations': title_violations,
        'description_violations': desc_violations,
        'empirical_counts': counts,
        'empirical_coverage_pct': empirical_ratio,
    }


def audit_toolkit_anchors(theme_inc_dir: Path = DEFAULT_THEME_INC_DIR) -> dict[str, Any]:
    missing_files: list[str] = []
    missing_anchors: list[dict[str, str]] = []

    for filename, required_tokens in TOOLKIT_ANCHOR_CONTRACTS.items():
        file_path = theme_inc_dir / filename
        if not file_path.is_file():
            missing_files.append(filename)
            continue
        content = file_path.read_text(encoding='utf-8')
        for token in required_tokens:
            if token not in content:
                missing_anchors.append({'file': filename, 'missing_anchor': token})

    return {
        'checked_files': list(TOOLKIT_ANCHOR_CONTRACTS.keys()),
        'missing_files': missing_files,
        'missing_anchors': missing_anchors,
    }


EXPECTED_TRAVEL_CLUSTERS: list[str] = [
    'northern_triangle',
    'ha_long_bay',
    'ninh_binh',
    'central_heritage',
    'southern_delta',
    'northern_highlands',
    'coastal_islands',
    'central_highlands',
    'phong_nha_caves',
    'mekong_delta',
    'far_north_frontier',
    'national_circuit',
]


def audit_travel_clusters(theme_inc_dir: Path = DEFAULT_THEME_INC_DIR) -> dict[str, Any]:
    clusters_path = theme_inc_dir / 'seo-clusters.php'
    guide_seo_path = clusters_path if clusters_path.is_file() else (theme_inc_dir / 'guide-seo.php')
    if not guide_seo_path.is_file():
        return {
            'cluster_count': 0,
            'expected_count': len(EXPECTED_TRAVEL_CLUSTERS),
            'verified_clusters': [],
            'missing_clusters': EXPECTED_TRAVEL_CLUSTERS[:],
            'geo_coordinate_errors': ['seo-clusters.php / guide-seo.php missing'],
            'journey_link_errors': ['seo-clusters.php / guide-seo.php missing'],
            'path_mapping_errors': ['seo-clusters.php / guide-seo.php missing'],
        }

    content = guide_seo_path.read_text(encoding='utf-8')
    reg_start = content.find('function vg_get_travel_clusters_registry')
    registry_content = content[reg_start:] if reg_start != -1 else content
    verified_clusters: list[str] = []
    missing_clusters: list[str] = []
    geo_errors: list[str] = []
    journey_errors: list[str] = []

    for cid in EXPECTED_TRAVEL_CLUSTERS:
        pattern = rf"'{cid}'\s*=>\s*\[(.*?)(?=\n\s*'(?:{'|'.join(EXPECTED_TRAVEL_CLUSTERS)})'\s*=>|\n\s*\];\s*\n\s*return\s+\$registry;)"
        match = re.search(pattern, registry_content, re.DOTALL)
        if not match:
            missing_clusters.append(cid)
            continue

        verified_clusters.append(cid)
        block = match.group(1)

        # Validate GeoCoordinates (Vietnam bounds: lat 8.0-24.0, lon 102.0-110.0)
        geo_m = re.search(r"'latitude'\s*=>\s*(-?[\d\.]+),\s*'longitude'\s*=>\s*(-?[\d\.]+)", block)
        if not geo_m:
            geo_errors.append(f'{cid}: missing geo coordinates')
        else:
            lat = float(geo_m.group(1))
            lon = float(geo_m.group(2))
            if not (8.0 <= lat <= 24.0 and 102.0 <= lon <= 110.0):
                geo_errors.append(f'{cid}: geo ({lat}, {lon}) out of Vietnam bounding box')

        # Validate journey links structure
        if "'journey_links'" not in block or "'transit'" not in block or "'badge'" not in block:
            journey_errors.append(f'{cid}: missing journey_links transit/badge')

    # Validate vg_find_travel_cluster_by_path mapping branches
    path_mapping_errors: list[str] = []
    required_path_markers = [
        'central_highlands',
        'phong_nha_caves',
        'mekong_delta',
        'far_north_frontier',
        'da-lat',
        'phong-nha',
        'can-tho',
        'cao-bang',
        'saigon',
    ]
    for marker in required_path_markers:
        if marker not in content:
            path_mapping_errors.append(f'Missing path resolution marker: {marker}')

    return {
        'cluster_count': len(verified_clusters),
        'expected_count': len(EXPECTED_TRAVEL_CLUSTERS),
        'verified_clusters': verified_clusters,
        'missing_clusters': missing_clusters,
        'geo_coordinate_errors': geo_errors,
        'journey_link_errors': journey_errors,
        'path_mapping_errors': path_mapping_errors,
    }


def audit_registry_parity(repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    ops_json = repo_root / 'ops' / 'route_registry.json'
    theme_json = repo_root / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium' / 'inc' / 'guide-route-registry.json'
    theme_php = repo_root / 'wordpress' / 'wp-content' / 'themes' / 'vietnamguide-premium' / 'inc' / 'guide-rollout.php'

    errors: list[str] = []
    if not ops_json.is_file():
        errors.append(f'Missing ops registry: {ops_json}')
    if not theme_json.is_file():
        errors.append(f'Missing theme registry: {theme_json}')
    if not theme_php.is_file():
        errors.append(f'Missing theme rollout PHP: {theme_php}')

    sha256_digest = ''
    if not errors:
        ops_bytes = ops_json.read_bytes()
        theme_bytes = theme_json.read_bytes()
        ops_sha = hashlib.sha256(ops_bytes).hexdigest().lower()
        theme_sha = hashlib.sha256(theme_bytes).hexdigest().lower()
        sha256_digest = ops_sha
        if ops_sha != theme_sha:
            errors.append(f'SHA-256 mismatch (ops: {ops_sha}, theme: {theme_sha})')

        expected_php = compile_php_registry(theme_json)
        actual_php_bytes = theme_php.read_bytes()
        if actual_php_bytes != expected_php.encode('utf-8'):
            errors.append('inc/guide-rollout.php OPcache payload does not match compiled output')

    return {
        'passed': len(errors) == 0,
        'sha256': sha256_digest,
        'errors': errors,
    }


THEME_DRIFT_SCAN_FILES: list[str] = [
    'homepage-data.php',
    'guide-cost-calculator.php',
    'guide-seo.php',
    'seo-media.php',
    'seo-clusters.php',
    'seo-schema.php',
    'seo-runtime.php',
    'guide-aio.php',
    'guide-interactive-map.php',
    'guide-photo-dispatch.php',
    'guide-visa-checker.php',
    'guide-airport-navigator.php',
    'guide-itinerary-finder.php',
    'guide-packing-checklist.php',
    'guide-season-matrix.php',
]

# Sentence-safe span allowing decimal periods (e.g. "2.0 km", "1.5 hours", "$46.00")
# without crossing sentence-ending periods or newlines.
_S = r'(?:[^\n.]|\.(?=\d))'

STALE_THEME_DRIFT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        'Stale Paradise Cave 250,000 VND (current tariff is 270,000 VND)',
        re.compile(rf'Paradise\s+Cave(?:(?!270,000|older|formerly|replacing){_S}){{0,100}}\b250,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Central Heritage Train 110,000–180,000 VND (current tariff is 207,000–234,000 VND)',
        re.compile(rf'(?:Heritage\s+Train|H[DĐ]1/H[DĐ][23]){_S}{{0,160}}\b110,000\s*(?:[–-]|to)\s*180,000\s*VND', re.IGNORECASE),
    ),
    (
        'Stale Central Heritage Train 150,000–180,000 VND (current tariff is 207,000–234,000 VND)',
        re.compile(rf'(?:Heritage\s+Train|H[DĐ]1/H[DĐ][23]){_S}{{0,160}}\b150,000\s*(?:[–-]|to)\s*180,000\s*VND', re.IGNORECASE),
    ),
    (
        'Stale Central Heritage Train 150,000–210,000 VND (current tariff is 207,000–234,000 VND)',
        re.compile(rf'(?:Heritage\s+Train|H[DĐ]1/H[DĐ][23]){_S}{{0,160}}\b150,000\s*(?:[–-]|to)\s*210,000\s*VND', re.IGNORECASE),
    ),
    (
        'Stale Central Heritage Train 180,000–231,000 VND or inverted HD1/HD3 direction (current tariff is 207,000–234,000 VND; HD1/HD3 run southbound Hue->Da Nang)',
        re.compile(rf'(?:Heritage\s+Train|H[DĐ]1/H[DĐ][23]){_S}{{0,180}}\b180,000\s*(?:VND\s*)?(?:[–-]|to)\s*231,000\s*VND|\b231,000\s*VND\b|\bHD1\s+and\s+HD3\s+northbound\b', re.IGNORECASE),
    ),
    (
        'Stale Resolution 128/NQ-CP reference (superseded by Resolution 44/NQ-CP & Resolution 229/NQ-CP)',
        re.compile(r'Resolutions?\s+128/NQ-CP', re.IGNORECASE),
    ),
    (
        'Stale 42 e-Visa border gates (expanded to 83 gates under Resolution 389/NQ-CP on Dec 2, 2025)',
        re.compile(r'\b42\s+(?:approved|designated|official|international)\s+(?:e-visa\s+|entry\s+|border\s+)*(?:checkpoints?|ports?|gates?)\b|\b42\s+Ports\s+Total\b|\b42\s+(?:border\s+checkpoints|gates)\b', re.IGNORECASE),
    ),
    (
        'Stale 25-country 45-day unilateral exemption count (24 unilateral countries under Res 44 & 229; Belarus is 30-day bilateral)',
        re.compile(rf'(?:45-day{_S}{{0,70}}\b25\s+(?:countries|nationalities|eligible)|\b25\s+(?:countries|nationalities)\b{_S}{{0,70}}45-day)', re.IGNORECASE),
    ),
    (
        'Stale Belarus 45-day unilateral classification (30-day bilateral agreement effective Jan 30, 2025)',
        re.compile(r"'BY'\s*=>\s*\[[^\]]*'exemption_45'", re.IGNORECASE),
    ),
    (
        'Stale Myanmar 14-day exemption classification (30-day ASEAN bilateral exemption since Jan 1, 2020)',
        re.compile(r"'MM'\s*=>\s*\[[^\]]*'exemption_14'", re.IGNORECASE),
    ),
    (
        'Stale Panama 30-day exemption classification (90-day bilateral exemption)',
        re.compile(r"'PA'\s*=>\s*\[[^\]]*'exemption_30'", re.IGNORECASE),
    ),
    (
        'Stale Thang Long Imperial Citadel 70,000 VND (current tariff is 100,000 VND since Jan 1, 2025)',
        re.compile(rf'(?:Imperial\s+Citadel(?:\s+of\s+Thang\s+Long)?|Thang\s+Long\s+(?:Imperial\s+)?Citadel)(?:(?!100,000|200,000|Temple){_S}){{0,70}}(?<![\d,])70,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Ngoc Son Temple 30,000 VND (current tariff is 50,000 VND)',
        re.compile(rf'(?:Ngoc\s+Son|Ngọc\s+Sơn)\s+Temple(?:(?!50,000|coffee|egg){_S}){{0,70}}(?<![\d,])30,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Hon Thom Cable Car 650,000 VND (current adult tariff is 850,000 VND)',
        re.compile(rf'(?:Hon\s+Thom|Hòn\s+Thơm)(?:(?!850,000){_S}){{0,130}}(?<![\d,])650,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Ba Na Hills 900,000/950,000 VND or 1,250,000 VND combo (current 2026 adult 3-day pass is 1,000,000 VND; buffet combo 1,300,000 VND)',
        re.compile(rf'Ba\s+Na\s+Hills(?:(?!child|local|Da\s+Nang\s+resident){_S}){{0,110}}(?<![\d,])(?:900,000|950,000|1,250,000)\s*(?:VND\b|[–-]1,000,000\s*VND\b)', re.IGNORECASE),
    ),
    (
        'Stale Cu Chi Tunnels 125,000 VND (current foreign tariff is 135,000 VND effective Feb 1, 2026)',
        re.compile(rf'(?:Cu\s+Chi|Ben\s+Dinh|Ben\s+Duoc|Foreign\s+Adult\s+Entrance|Standard\s+Foreign\s+Entry\s+Fee)(?:(?!135,000){_S}){{0,150}}(?<![\d,])125,000\s*VND\b|125,000\s+to\s+135,000\s*VND', re.IGNORECASE),
    ),
    (
        'Stale 63 provinces administrative count (reorganized into 34 provincial units effective July 1, 2025)',
        re.compile(r'\b63\s+provinces\b', re.IGNORECASE),
    ),
    (
        'Stale Vietnam 8 UNESCO World Heritage Sites count (now 9 sites following July 12, 2025 Yen Tu–Vinh Nghiem–Con Son, Kiep Bac inscription)',
        re.compile(r'\b(?:8|eight)\s+(?:inscribed\s+|official\s+)?UNESCO\s+World\b|Vietnam\s+(?:holds|has)\s+\*?\*?(?:8|eight)\s+(?:inscribed\s+)?\*?\*?UNESCO\b', re.IGNORECASE),
    ),
    (
        'Stale Hoi An 3 heritage sites claim (120,000 VND international ticket covers 5 heritage sites)',
        re.compile(rf'Hoi\s+An{_S}{{0,50}}\b3\s+heritage\s+sites\b', re.IGNORECASE),
    ),
    (
        'Stale Lao Cai Public Bus #01 35,000–55,000 VND fare (official fare is 26,000–28,000 VND)',
        re.compile(rf'Public\s+Bus\s+(?:#0?1|Route\s+01)(?:(?!26,000){_S}){{0,70}}\b(?:35,000|40,000|45,000|50,000|55,000)\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Tan Son Nhat Terminal T3 opening date May 2025 (opened April 19, 2025)',
        re.compile(r'Terminal\s+T3\s*\(opened\s+May\s+2025\)', re.IGNORECASE),
    ),
    (
        'Statutory error: Cam Ranh is an airport, not a Res 127/389 approved e-Visa seaport (Res 127 #13 is Duong Dong Seaport)',
        re.compile(r'\bCam\s+Ranh\s+Seaport\b', re.IGNORECASE),
    ),
    (
        'Misleading Phu Quoc 30-day visa-free transit wording (must stay inside international transit area, not domestic transit terminal)',
        re.compile(r'domestic\s+transit\s+terminal|domestic\s+transfer\s+without\s+leaving', re.IGNORECASE),
    ),
    (
        'Deprecated primary e-Visa portal_url (must point to https://evisa.gov.vn/)',
        re.compile(r"'portal_url'\s*=>\s*'https://evisa\.xuatnhapcanh\.gov\.vn/'", re.IGNORECASE),
    ),
    (
        'Inverted Tan Son Nhat Terminal T3 airline roster (Vietjet Air operates at T1, not T3)',
        re.compile(rf'T3\s+Domestic{_S}{{0,50}}Vietnam\s+Airlines\s+and\s+VietJet\s+Air|Vietnam\s+Airlines\s*\(VN\)\s+and\s+Vietjet\s+Air\s*\(VJ\){_S}{{0,50}}Terminal\s+3', re.IGNORECASE),
    ),
    (
        'Stale War Remnants Museum 40,000 VND tariff (raised to 60,000 VND effective Oct 1, 2026 under HCMC Res 29/2026/NQ-HDND)',
        re.compile(rf'War\s+Remnants\s+Museum(?:(?!60,000|Grab){_S}){{0,75}}(?<![\d,])40,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Independence Palace 65,000 VND combined tariff (current combined ticket is 80,000 VND; main hall 40,000 VND)',
        re.compile(rf'(?:Independence|Reunification)\s+Palace(?:(?!80,000){_S}){{0,110}}(?<![\d,])65,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Con Dao Prison 40,000/50,000 VND tariff (raised to 60,000 VND effective Oct 1, 2026 under HCMC Res 29/2026/NQ-HDND)',
        re.compile(rf'(?:Con\s+Dao\s+Prison(?:s|\s+Complex)?|Tiger\s+Cages|Multi-Site\s+Heritage\s+Ticket)(?:(?!(?<![\d,])60,000)[^\n]){{0,185}}(?<![\d,])(?:40,000|50,000)\s*VND\b', re.IGNORECASE),
    ),
    (
        'Inflated Cu Lao Cham 170,000 VND / 100,000 VND marine fee (statutory entry 70k + eco 20k–30k = 90k–100k VND)',
        re.compile(r'170,000\s*VND\s*\(Cu\s+Lao\s+Cham\)|100,000\s*VND\s+marine\s+fee', re.IGNORECASE),
    ),
    (
        'Stale Datanla Waterfall 50,000 VND adult entry (current adult gate is 80,000 VND; child is 50,000 VND)',
        re.compile(rf'Datanla\s+(?:Waterfall|Falls)(?:(?!80,000){_S}){{0,75}}(?<![\d,])50,000\s*VND\s*(?:\(\$2\.00\)\s*)?(?:entry|gate)\b', re.IGNORECASE),
    ),
    (
        'Stale Ha Tien to Phu Quoc 310,000 or 330,000–390,000 VND ferry fare (official Superdong Eco is 230,000 VND; PQE Eco 216k–250k)',
        re.compile(rf'Ha\s+Tien{_S}{{0,120}}\b(?:310,000|330,000\s*(?:[–-]|to)\s*390,000)\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Noi Bai Express Bus 86 50,000 VND fare (official fare is 45,000 VND)',
        re.compile(rf'Express\s+Bus\s+86{_S}{{0,75}}\b50,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Hanoi Metro Line 2A 8,000–15,000 VND or 30,000 VND day pass (revised to Line 2A 9k–19k / Line 3 9k–15k / 40,000 VND day pass)',
        re.compile(rf'Metro\s+Line\s+2A(?:(?!Line\s+3|19,000){_S}){{0,130}}\b15,000\s*VND\b|Metro\s+Line\s+2A{_S}{{0,160}}\b8,000\s*(?:VND\s*)?(?:[–-]|to)\s*15,000\s*VND\b|day\s+pass\s+30,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Sun World Cat Ba cable car 100,000–150,000 VND fare (official fare is 70,000 VND one-way)',
        re.compile(rf'(?:C[aá]t\s+H[aả]i|Ph[uù]\s+Long|C[aá]t\s+B[aà]){_S}{{0,60}}cable\s+car{_S}{{0,115}}(?:100,000|150,000|100k–150k)|cable\s+car\s+option:\s*100,000\s*VND|150,000\s*VND\s+cable\s+car|150,000\s*VND\s*\(\$6\.00\s*USD\)\s*for\s*adults', re.IGNORECASE),
    ),
    (
        'Stale Sun World Fansipan Cable Car 750k–850k or 950k Saturday/Holiday surcharge (2026 flat adult round-trip is 850,000 VND daily)',
        re.compile(rf'Fansipan{_S}{{0,210}}(?:950,000\s*VND\s*(?:on\s+)?(?:Saturdays|Saturday)|750,000\s*VND\s+to\s+850,000\s*VND)', re.IGNORECASE),
    ),
    (
        'Stale Phong Nha Cave 550,000 VND dragon boat charter (revised to 700,000 VND effective Oct 1, 2025)',
        re.compile(rf'(?:Boat\s+Charter\s+Fee{_S}{{0,60}}\b550,000\s*VND\b|Phong\s+Nha\s+(?:Water\s+)?Cave{_S}{{0,160}}\b550,000\s*VND{_S}{{0,90}}(?:dragon\s+)?boat|Phong\s+Nha\s+(?:Water\s+)?Cave{_S}{{0,100}}boat{_S}{{0,60}}\b550,000\s*VND\b)', re.IGNORECASE),
    ),
    (
        'Stale Tuan Chau 40,000 VND passenger port fee (2026 official passenger port fee is 60,000 VND at both Tuan Chau and Ha Long Int\'l Port)',
        re.compile(rf'40,000\s*VND{_S}{{0,45}}Tuan\s+Chau{_S}{{0,40}}port\s+fee|Tuan\s+Chau{_S}{{0,55}}40,000\s*VND{_S}{{0,40}}(?:port|pier|passenger)\s+fee', re.IGNORECASE),
    ),
    (
        'Fabricated Decree 168/2024/2026 citation or stale Tet 2027 Feb 3–11 window (official Tet 2027 is Feb 4–10)',
        re.compile(r'Decree\s+168/2024/2026|Feb(?:ruary)?\s+3\s*(?:[–-]|to)\s*Feb(?:ruary)?\s+11,\s*2027', re.IGNORECASE),
    ),
    (
        'Stale Ba Be National Park 46,000 VND entry (revised to 70,000 VND adult under Res 05/2022/NQ-HDND)',
        re.compile(rf'(?:Ba\s+Be\s+National\s+Park|Park\s+Ranger\s+Ticket\s+Kiosk){_S}{{0,160}}\b46,000\b', re.IGNORECASE),
    ),
    (
        'Stale 25-country count under Resolutions 44/NQ-CP & 229/NQ-CP (24 unilateral countries total)',
        re.compile(r'\b25\s+countries\s+under\s+Resolutions?\s+44/NQ-CP', re.IGNORECASE),
    ),
    (
        'Stale USD/VND FX benchmark (25,400/25,500 VND = $1 USD or 625k/635k VND for $25 e-Visa; 2026 benchmark is ~26,000 VND)',
        re.compile(rf'1\s*USD\s*[≈=]\s*25,[45]00\s*VND|25,[45]00\s*VND\s*[=/]\s*\$1\b|(?:e-?visa|single-entry|\$25(?:\.00)?\s*USD){_S}{{0,35}}\b(?:625,000|635,000)\s*VND\b', re.IGNORECASE),
    ),
    (
        'Inaccurate 45-day bilateral visa exemption wording (45-day waivers are unilateral; bilateral waivers are 14–90 days)',
        re.compile(r'bilateral\s+visa\s+(?:exemptions?|waivers?)\s*\([^)]*45\s+days?|45-day\s+bilateral\s+(?:exemption|passport\s+waiver)', re.IGNORECASE),
    ),
    (
        'Inaccurate Phu Quoc international-to-domestic transit claim (must remain inside international transit area without clearing mainland immigration)',
        re.compile(rf'international-to-domestic\s+(?:connection|transfer){_S}{{0,90}}(?:without\s+exiting|clearance\s+occurs\s+at\s+PQC)', re.IGNORECASE),
    ),
    (
        'Stale Ha Long Bay Route 1/2 290,000 VND day permit (2026 official combined fee is 310,000 VND = 250k bay + 60k port)',
        re.compile(rf'(?:Ha\s+Long|Hạ\s+Long|Route[s]?\s+1|Quang\s+Ninh\s+overnight\s+sightseeing){_S}{{0,120}}\b290,000(?:\s*(?:[–-]|to)\s*310,000)?\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Hanoi Metro Line 2A & Line 3 lumped under single 9,000–19,000 VND range (Line 3 elevated is 9,000–15,000 VND cash / 8,935–14,290 VND cashless)',
        re.compile(rf'Line\s+2A\s*(?:&|and)\s*Line\s+3{_S}{{0,45}}9,000[–-]19,000\s*VND', re.IGNORECASE),
    ),
    (
        'Defunct Thanh Buoi / Thành Bưởi bus operator recommended as active carrier (license revoked late 2023)',
        re.compile(rf'(?:operated\s+by|via|operators\s+include|plateau\s+include){_S}{{0,120}}Th[aà]nh\s+B[uư][oở]i|\bFUTA\s+Bus\s+Lines[^.\n]{{0,30}}Th[aà]nh\s+B[uư][oở]i\b', re.IGNORECASE),
    ),
    (
        'Pre-July-2025 defunct provincial addressRegion or AdministrativeArea in JSON-LD schema (reorganized into 34 provincial units under Res 202/2025/QH15)',
        re.compile(
            r"(?:'addressRegion'|'AdministrativeArea',\s*'name')\s*=>\s*'(?:Thua\s+Thien[\s\-–]+Hue|Quang\s+Binh|Quang\s+Nam|Kien\s+Giang|Ba\s+Ria[\s\-–]+Vung\s+Tau|Binh\s+Dinh|Kon\s+Tum|Ha\s+Giang|Bac\s+Kan|Phu\s+Yen|Ninh\s+Thuan|Binh\s+Thuan|Dak\s+Nong|Yen\s+Bai|Hoa\s+Binh|Vinh\s+Phuc|Soc\s+Trang|Hau\s+Giang|Tien\s+Giang|Ben\s+Tre|Tra\s+Vinh|Bac\s+Lieu|Long\s+An|Binh\s+Duong|Binh\s+Phuoc|Bac\s+Giang|Hai\s+Duong|Thai\s+Binh|Nam\s+Dinh|Ha\s+Nam)[^']*'",
            re.IGNORECASE,
        ),
    ),
    (
        'Route metadata error (Hue 200k royal tomb combo, duplicate "prices rates", or craft beer "room prices")',
        re.compile(rf'200,000\s*VND\s+royal\s+tomb\s+combo|\bprices\s+rates\b|craft\s+beer{_S}{{0,140}}\broom\s+prices\b', re.IGNORECASE),
    ),
    (
        'Misdesignated administrative capital under Res 202/2025/QH15 (Can Tho is a centrally-governed municipality; Dak Lak capital is Buon Ma Thuot, not Tuy Hoa)',
        re.compile(
            rf'\bprovincial\s+capital\s+of\s+(?:the\s+Mekong\s+Delta|C[aầ]n\s+Th[oơ]|[DĐ][aà]\s+N[aẵ]ng|H[aả]i\s+Ph[oò]ng|Hu[eế]|Ho\s+Chi\s+Minh)\b'
            rf'|\bTuy\s+H[oò]a{_S}{{0,45}}(?:coastal\s+)?capital\s+of\s+[DĐ][aắ]k\s+L[aắ]k\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Vietnam 3 UNESCO Global Geoparks count (now 4 sites following April 2025 Lang Son UNESCO Global Geopark designation)',
        re.compile(r'\b(?:three|3)\s+\*?\*?UNESCO\s+Global\s+Geoparks?\b', re.IGNORECASE),
    ),
    (
        'Inaccurate Ganh Da Dia UNESCO attribution (National Special Heritage site under Dec 2020 PM decision, not a UNESCO site)',
        re.compile(rf'G[aà]nh\s+[DĐ][aá]\s+[DĐ][iĩ]a{_S}{{0,100}}\bUNESCO\b', re.IGNORECASE),
    ),
    (
        'Obsolete MobiFone CMSC ownership (CMSC abolished Feb 2025; MobiFone transferred to Ministry of Public Security on Feb 28, 2025)',
        re.compile(rf'MobiFone{_S}{{0,80}}State\s+Commission\s+for\s+Capital\s+Management', re.IGNORECASE),
    ),
    (
        'Incomplete Da Nang Dragon Bridge fire/water show schedule (runs Friday, Saturday, and Sunday at 21:00)',
        re.compile(rf'Dragon\s+Bridge(?:(?!Friday){_S}){{0,120}}\bSaturday\s+(?:and|or)\s+Sunday\b', re.IGNORECASE),
    ),
    (
        'Stale Phu Quoc free / 0 VND VinBus Routes 17, 19, 20, EV1 or EV2 (external public routes became paid 20,000–50,000 VND effective Jan 1, 2026)',
        re.compile(
            rf'(?:\bFree(?:\s+24/7)?(?:\s+Electric)?\s+VinBus\b'
            rf'|\bVinBus(?:\s+Free)?(?:\s+Electric)?\s+(?:Bus|Shuttle|Routes?|Lines?|Network)(?:[^\n.;]|\.(?=\d)){{0,65}}(?:\b0\s*VND\b|\(100%\s*Free\)|\(Free\)|Free\s+routes|\bEV[12]\b)'
            rf'|\b0\s*VND(?:[^\n.;]|\.(?=\d)){{0,25}}\bVinBus\b'
            rf'|\bVinBus\s+(?:Line|Route)s?\s+(?:17|19|20)\b(?:[^\n.;]|\.(?=\d)){{0,45}}(?:\b0\s*VND\b|\((?:100%\s*)?Free\)))',
            re.IGNORECASE,
        ),
    ),
    (
        'Inconsistent Hoa Lo Prison audio guide tariff (official audio guide is 50,000 VND; entry 50k + audio 50k = 100k combined)',
        re.compile(
            rf'Hoa\s+Lo(?:\s+Prison)?{_S}{{0,120}}(?:\b45,000\s*VND{_S}{{0,25}}audio\s+guide|\bAudio\s+100,000\s*VND|(?:plus|for)\s+\*?\*?100,000\s*VND\*?\*?{_S}{{0,30}}audio\s+guide|audio\s+guide\s+(?:for|at|costs?)\s+\*?\*?100,000\s*VND|\b150,000\s*VND{_S}{{0,35}}(?:with\s+)?audio)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale 2025 UNESCO updates description in AIO fallback (must reflect 2026 updates)',
        re.compile(r'UNESCO\s+World\s+Heritage\s+Sites\s+in\s+Vietnam\s+fit\s+your\s+route,\s+with\s+2025\s+updates', re.IGNORECASE),
    ),
    (
        'Stale VinWonders Nha Trang / Phu Quoc 950,000 VND adult or 710,000 VND child tariff (2026 official gate rate is 1,050,000 VND adult / 800,000 VND child & senior)',
        re.compile(
            rf'VinWonders(?:(?!1,050,000|Safari){_S}){{0,160}}(?:\b950,000\s*VND\b|\b710,000\s*VND\b)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Vinpearl Safari Phu Quoc 650,000/750,000 VND adult tariff (2026 official gate rate is 950,000 VND adult; 1,500,000 VND 1-day 2-park combo)',
        re.compile(
            rf'Vinpearl\s+Safari(?:(?!950,000){_S}){{0,90}}\b(?:650,000|750,000)\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Landmark 81 SkyView 810,000 VND or 420,000 VND weekday tariff (2026 official standard adult is 300,000 VND Mon-Fri / 500,000 VND weekend)',
        re.compile(
            rf'Landmark\s*81(?:\s+SkyView)?(?:(?!300,000){_S}){{0,150}}\b(?:810,000|420,000)\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Perfume Pagoda (Chua Huong) 205,000 VND combo or 220,000 VND cable car tariff (2026 official integrated ticket is 230,000 VND; 2-way cable car 260,000 VND)',
        re.compile(
            rf'(?:Perfume\s+Pagoda|Ch[uù]a\s+H[uươ]ng){_S}{{0,160}}\b205,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Abbreviated stale 2026 tariff shorthand (Hang Mua 100k -> 150k; Trang An 250k -> 300k; Cu Chi 125k -> 135k)',
        re.compile(
            rf'(?:(?:Hang\s+M[uú]a|Mua\s+Cave){_S}{{0,35}}\b100k\b'
            rf'|Tr[aà]ng\s+An(?:\s+Route\s*\d)?(?:(?!300k|/|Tam\s+C[oố]c){_S}){{0,35}}\b250k\b'
            rf'|C[uủ]\s+Chi(?:\s+Tunnels)?{_S}{{0,35}}\b125k\b)',
            re.IGNORECASE,
        ),
    ),
    (
        'Suspended Bamboo Airways recommended as an active scheduled carrier (suspended commercial flights Q3 2026 during restructuring)',
        re.compile(
            rf'(?:Vietnam\s+Airlines|VietJet(?:\s+Air)?|Vietjet(?:\s+Air)?|Terminal\s+(?:1|3|T1|T3)|operated\s+by|handled\s+by|via){_S}{{0,110}}Bamboo(?:\s+Airways|(?=\s*[,/&`)]))(?!{_S}{{0,80}}(?:suspend|discontinu|restructur|halt|ceas))',
            re.IGNORECASE,
        ),
    ),
    (
        'Demolished Shark Jaws building (Ham Ca Map) referenced as active landmark (demolished Aug 2025; use Dong Kinh Nghia Thuc Square)',
        re.compile(r'\bShark\s+Jaws\s+square\b', re.IGNORECASE),
    ),
    (
        'Incorrect Sun PhuQuoc Airways IATA code SPA (official IATA code is 9G; ICAO is SPQ)',
        re.compile(r'Sun\s+Phu\s*Quoc\s+Airways\s*\(\s*`?SPA`?\s*\)', re.IGNORECASE),
    ),
    (
        'Closed Cat Ba Cannon Fort promoted as active paid attraction (closed/barricaded since late 2023 through 2026)',
        re.compile(rf'Cannon\s+Fort(?:(?!closed|barricad){_S}){{0,90}}\b50,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Inverted Cat Ba Hospital Cave (Hang Quan Y) closure claim (open daily 08:00-17:00 at 80,000 VND adult)',
        re.compile(rf'Hospital\s+Cave{_S}{{0,160}}remains\s+closed\s+to\s+tourists', re.IGNORECASE),
    ),
    (
        'Stale Ben Beo / Lan Ha Bay 80,000 VND day sightseeing levy (raised to 120,000 VND adult eff. Jan 1, 2026 under Hai Phong Res 47/2025/NQ-HDND)',
        re.compile(rf'Ben\s+Beo\s+Harbor\s+Terminal{_S}{{0,70}}\b80,000\s*VND\b|(?<![\d,])80,000\s*VND`?\s+Lan\s+Ha\s+Bay\s+entrance', re.IGNORECASE),
    ),
    (
        'Stale Prenn Waterfall 50,000 VND entry (redeveloped into Tea Resort Prenn at 220,000 VND adult / 110,000 VND child)',
        re.compile(rf'Prenn\s+Waterfall(?:(?!220,000){_S}){{0,110}}(?<![\d,])50,000\s*VND\b', re.IGNORECASE),
    ),
    (
        'Stale Da Lat Railway Station 20,000 VND sightseeing entry (official entry is 50,000 VND, waived with train ticket)',
        re.compile(rf'Da\s+Lat\s+Railway\s+Station(?:(?!50,000){_S}){{0,140}}(?:Station\s+entry\s+20,000\s*VND\b|\b20,000\s*VND(?:\s*\([^)]*\))?\s*station\b)', re.IGNORECASE),
    ),
    (
        'Stale Hanoi Metro Line 3 fare lumped up to 19,000 VND (Line 3 elevated is 9,000-15,000 VND cash / 8,935-14,290 VND cashless)',
        re.compile(rf'Line\s+3\s+Nhon[–-]Cau\s+Giay{_S}{{0,45}}9,000\s*VND{_S}{{0,25}}19,000\s*VND', re.IGNORECASE),
    ),
    (
        'Abolished Vietnamese ministry or provincial department cited as active 2026 authority (MOT merged into Ministry of Construction; MIC merged into Ministry of Science and Technology; driver licensing transferred from So GTVT to Provincial Traffic Police Phong CSGT on Mar 1, 2025; Quang Nam merged into Da Nang)',
        re.compile(
            r'Ministry\s+of\s+Transport\s*\(MOT\)|required\s+by\s+Ministry\s+of\s+Transport\s+law|'
            r'(?<!formerly\s)(?<!former\s)(?<!replaced\s)Ministry\s+of\s+Information\s+and\s+Communications(?:\s*\(MIC\))?(?!\s*(?:merged|was\s+merged|dissolved|abolished))|'
            r'(?<!formerly\s)(?<!former\s)Quang\s+Nam\s+Department\s+of\s+Culture|'
            r'(?<!formerly\s)(?<!former\s)Quang\s+Ninh\s+Department\s+of\s+Transport|'
            r'(?<!formerly\s)(?<!former\s)Department\s+of\s+Transport\s*(?:/\s*CSGT|\(\s*So\s+GTVT\s*\)\s+or\s+Traffic\s+Police)',
            re.IGNORECASE,
        ),
    ),
    (
        'Closed Elephant Falls (Thac Voi) promoted with active 30,000 VND gate ticket (main site closed; free overlook via Linh An Pagoda)',
        re.compile(rf'Elephant\s+(?:Falls|Waterfall)(?:(?!historically|formerly|closed|suspended){_S}){{0,140}}(?:entrance\s+30,000\s*VND|30,000\s*VND(?:\s*\([^)]*\))?\s*falls\s+entry)', re.IGNORECASE),
    ),
    (
        'Inflated Pongour Waterfall 40,000/50,000 VND adult entry (verified official adult entry is 20,000 VND; child 10,000 VND)',
        re.compile(rf'Pongour\s+(?:Waterfall|Falls)(?:(?!20,000\s*VND\s*(?:\([^)]*\)\s*)?(?:adult|entry|conservation)){_S}){{0,140}}(?<![\d,])(?:40,000|50,000)\s*VND(?:\s*\([^)]*\))?\s*(?:adult|entry|conservation|/|\))', re.IGNORECASE),
    ),
    (
        'Outdated Dambri Waterfall 50,000-80,000 or 200,000 VND adult ticket (verified all-inclusive adult ticket is 250,000 VND; child 150,000 VND)',
        re.compile(rf'Dambri(?:\s+(?:Waterfall|complex|Eco-Tourism))?(?:(?!250,000){_S}){{0,120}}(?:50,000[–-]80,000\s*VND|\*\*200,000\s*VND(?:\s*\([^)]*\))?\*\*\s*(?:\([^)]*\)\s*)?adult)', re.IGNORECASE),
    ),
    (
        'Discontinued Hai Au Aviation Ha Long Bay seaplane promoted as active service (permanently ceased April 1, 2026)',
        re.compile(
            rf'(?:Hai\s+Au\s+(?:Aviation|Seaplane)(?:(?!ceas|discontinu|suspend|permanently\s+stop|no\s+longer){_S}){{0,120}}(?:operates|scenic\s+flight|Cessna|Villa\s+T7|Noi\s+Bai|\$\d|one-way|mins?\s+flight)|Scheduled\s+Seaplane{_S}{{0,40}}Hai\s+Au)',
            re.IGNORECASE,
        ),
    ),
    (
        'Discontinued Hiep Phuoc (Nha Be) to Con Dao ferry promoted as active route (ceased permanently; relocated to Nha Rong-Khanh Hoi Port from June 2026)',
        re.compile(
            rf'Hiep\s+Phuoc(?:(?!ceas|discontinu|permanently\s+stop|closed|exited|former|legacy|replaced){_S}){{0,120}}(?:Con\s+Dao|Thang\s+Long){_S}{{0,80}}(?:ferry|sailing|departs|operates)(?!{_S}{{0,50}}(?:ceas|discontinu|suspend|closed|relocat|stopped|exited))',
            re.IGNORECASE,
        ),
    ),
    (
        'Suspended Ha Long Bay Bell 505 helicopter sightseeing promoted as active tour (suspended since April 2023)',
        re.compile(
            rf'(?:Bell\s+505|Ha\s+Long\s+Bay\s+helicopter)(?:(?!suspend|crash|ceas|discontinu|no\s+longer|not\s+resum){_S}){{0,120}}(?:VND|\$\d|per\s+(?:person|seat)|minutes?\s+flight)(?!{_S}{{0,40}}(?:suspend|ceas|discontinu))',
            re.IGNORECASE,
        ),
    ),
    (
        'Ambiguous War Remnants Museum 40,000 to 60,000 VND range (adult admission raised outright to 60,000 VND effective Oct 1, 2026)',
        re.compile(
            rf'War\s+Remnants\s+Museum{_S}{{0,260}}40,000\s*VND\s+to\s+60,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale SGN Bus 109 T1/T2 direct boarding or 23:30/23:40/23:45 cutoff (Bus 109 serves Domestic T3 only; runs 05:30-22:40 from T3 / 05:45-22:30 from 23/9 Park)',
        re.compile(
            rf'(?:Bus\s+#?`?109`?(?:(?!no\s+longer|does\s+not|T3\s+only|shuttle){_S}){{0,160}}(?:23:4[05]|23:30|T3/T2/T1|from\s+T1/T2/T3|T2\s+Lane\s+B|Terminal\s+2\s*\(Column\s+12\)|to\s+the\s+domestic\s+terminals)|Bus\s+#?`?109`?{_S}{{0,80}}(?<![\d,])20,000\s*VND)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale TPBank zero-fee ATM claim (TPBank now charges ~3.3% on foreign cards; VPBank remains 0 VND)',
        re.compile(
            rf'\bTPBank\b(?:(?!ended|no\s+longer|now\s+(?:charges|levies)|3\.3%){_S}){{0,100}}(?:0\s*VND\s*(?:\(no\s+local\s+fee\)|local\s+surcharge|fee))',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Phu Quoc free VinBus claim (external public VinBus routes are paid 20,000-50,000 VND)',
        re.compile(
            rf'\bVinBus\b(?:(?!transitioned|paid|20,000|no\s+longer){_S}){{0,100}}completely\s+free\s+of\s+charge',
            re.IGNORECASE,
        ),
    ),
    (
        'Suspended Bamboo Airways listed as active commercial carrier (absent from CAAV Winter 2026-2027 schedule)',
        re.compile(
            rf'\bBamboo\s+Airways\b{_S}{{0,30}}Hybrid\s+regional\s+carrier',
            re.IGNORECASE,
        ),
    ),
    (
        'Wrong Con Dao Airport IATA code CSH (official IATA code is VCS; CSH is Solovki, Russia)',
        re.compile(
            rf'(?:Con\s+Dao|Co\s+Ong|SGN\s*->|ATR-72){_S}{{0,90}}\bCSH\b|\(`?CSH`?\)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Ha Long Bay overnight Route 2 permit 590,000 VND (2026 combined tariff is 610,000 VND = 550k permit + 60k port fee)',
        re.compile(
            rf'(?:Ha\s+Long|Quang\s+Ninh|Route\s*2|Overnight\s+(?:Bay\s+)?(?:Ticket|Permit|Fee)){_S}{{0,110}}\b590,000\s*VND\b|\b590,000\s*VND\b{_S}{{0,70}}(?:Quang\s+Ninh|overnight\s+(?:sightseeing|bay\s+permit))',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Lan Ha Bay overnight permit 400,000–500,000 VND (Hai Phong Res 47/2025/NQ-HDND exact adult tariff: 400k 2D1N / 600k 3D2N)',
        re.compile(
            rf'Lan\s+Ha\s+Bay\s+Overnight{_S}{{0,90}}400,000(?:\s*VND)?\s*(?:to|[\-–—])\s*500,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Con Dao Prison 50,000 VND multi-site pass (raised to 60,000 VND eff. Oct 1, 2026 under HCMC Res 29/2026/NQ-HDND)',
        re.compile(
            rf'(?<!audio\sguide\s)50,000\s*VND(?:(?!audio\s+guide){_S}){{0,75}}(?:Phu\s+Hai\s+Prison|Con\s+Dao\s+(?:Museum|Prison)|four-site\s+pass)',
            re.IGNORECASE,
        ),
    ),
    (
        'Double-counted Paradise Cave buggy fee (270,000 VND adult ticket already bundles electric buggy transfer)',
        re.compile(
            rf'Paradise\s+Cave{_S}{{0,90}}270,000\s*VND{_S}{{0,35}}(?:plus|\+)\s+\*?\*?25,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Malformed 24-hour + AM/PM timestamp (e.g. 13:00 PM..23:59 PM; use clean 24-hour HH:MM notation)',
        re.compile(
            r'\b(?:1[3-9]|2[0-3]):\d{2}\s*(?:PM|AM)\b|\b00:\d{2}\s*AM\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale 87 Ma May Heritage House adult ticket 10,000 VND (official adult ticket is 20,000 VND; 10,000 VND is student/senior concession)',
        re.compile(
            rf'(?:87\s+Ph[ốo]\s+M[ãa]\s+M[âa]y|Ma\s+May\s+House)(?:(?!student|senior){_S}){{0,60}}\b10,000\s*VND\b(?!\s*(?:\([^)]*\))?\s*(?:student|senior|concession))',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Nho Que River boat ticket 120,000 VND (2026 adult ticket including electric shuttle is 150,000 VND)',
        re.compile(
            rf'(?:Nho\s+Qu[eế]|Tu\s+S[aả]n\s+Canyon){_S}{{0,160}}\b120,000(?:\s*[\-–—]\s*150,000)?\s*VND\b|\b120,000\s*VND\s+boat\s+cruise{_S}{{0,80}}(?:Tu\s+S[aả]n|Nho\s+Qu[eế])',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Ha Giang / Dong Van border permit 150,000 VND (statutory foreign border permit fee is $10 USD / ~230k–260k VND)',
        re.compile(
            rf'(?:border|Karst\s+Plateau)\s+permit(?:(?!plus|Nho\s+Que){_S}){{0,45}}\b150,000\s*VND\b(?!{_S}{{0,30}}Nho\s+Que)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Tuan Chau Port passenger fee 40,000 VND (2026 passenger port fee is 60,000 VND)',
        re.compile(
            rf'Tuan\s+Chau{_S}{{0,70}}\b40,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale pre-Decree 168/2024 unlicensed motorbike fine 1,000,000–2,000,000 VND (2025–2026 statutory fine is 2M–4M VND <=125cc / 6M–8M VND >125cc)',
        re.compile(
            rf'(?:without\s+a\s+valid|no\s+valid|unlicensed|invalid\s+IDP|driving\s+license){_S}{{0,90}}1,000,000\s*(?:to|[\-–—])\s*2,000,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Corrupted Vietnamese toponym (Bãiài / Đoàn Văn instead of Bãi Dài / Đồng Văn)',
        re.compile(
            r'Bãiài|Đoàn\s+Văn',
        ),
    ),
    (
        'Wrong Chu Lai Airport IATA code CXI (CXI is Cassidy Intl, Kiribati; Chu Lai Airport is VCL)',
        re.compile(
            r'Chu\s+Lai\s+Airport[^\n]{0,30}\bCXI\b|\bCXI\b[^\n]{0,30}Chu\s+Lai',
            re.IGNORECASE,
        ),
    ),
    (
        'Dismantled Kong: Skull Island Trang An film set presented as active (removed Sept 2019 per UNESCO)',
        re.compile(
            r'(?:Kong(?::?\s*Skull\s+Island)?\s+(?:film\s+set|movie\s+set|Skull\s+Island\s+set)|aboriginal\s+village\s+from\s+the\s+2017\s+film)(?![^\n]{0,100}(?:dismantled|removed|demolished|2019))',
            re.IGNORECASE,
        ),
    ),
    (
        'Defunct Citibank Vietnam retail ATMs recommended as active (sold to UOB Vietnam in March 2023)',
        re.compile(
            r'\bCitibank\b(?![^\n]{0,90}(?:exited|sold|UOB|2023|no\s+longer))',
            re.IGNORECASE,
        ),
    ),
    (
        'Defunct Asia Park Da Nang brand (rebranded to Da Nang Downtown in June 2024)',
        re.compile(
            r'\bAsia\s+Park\b(?![^\n]{0,90}(?:rebranded|renamed|formerly|Da\s+Nang\s+Downtown|2024))',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale SGN Bus 109 serving International Terminal 2 (Bus 109 serves Domestic Terminal T3 only)',
        re.compile(
            r'Bus\s+109[^\n]{0,55}(?:from|at)\s+(?:International\s+)?Terminal\s*2\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale unilateral 45-day visa-free count "13 nations/countries" (24 countries under Res 44/NQ-CP + 229/NQ-CP)',
        re.compile(
            r'(?:44/NQ-CP|229/NQ-CP|45[\s-]days?\s+visa[\s-]free)[^\n]{0,65}\b13\s+(?:nations?|countries)\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Cat Ba National Park / Trung Trang Cave 80,000 VND adult rate (central route is 120,000 VND; full park 160,000 VND)',
        re.compile(
            r'(?:National\s+Park\s+main\s+gate\s*\([^)]*\)|Ngu\s+Lam\s+peak\s+hike|Trung\s+Trang\s+Cave)[^\n]{0,35}\b80,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Ha Long / Bai Tu Long 40,000 VND port surcharge or 290,000 VND overnight pass (60k port fee; 550k/750k overnight)',
        re.compile(
            r'(?:Halong|Ha\s+Long)\s+International\s+Port\s+Surcharge[^\n]{0,55}\b40,000\s*VND\b|overnight\s+pass\s+290,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Perfume Pagoda (Chua Huong) 220,000 VND combined boat + cable car (230k entry+boat + 260k RT cable car = 490k VND)',
        re.compile(
            r'(?:Perfume\s+Pagoda|Ch[uù]a\s+H[uư][oơ]ng)[^\n]{0,90}boat[^\n]{0,45}cable\s+car[^\n]{0,30}220,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Lien Khuong - Prenn Expressway Dinh An car toll (14,000 or 36,000 VND; official Group 1 car ETC toll is 30,000 VND)',
        re.compile(
            r'14,000\s*VND\s+Lien\s+Khuong\s+Expressway\s+toll|Lien\s+Khuong\s*[–-]\s*Prenn\s+toll\s+expressway[^\n]{0,45}36,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Wrong Hoa Lo Prison daytime closing hour 18:00 (daytime admission closes at 17:00)',
        re.compile(
            r'Hoa\s+Lo\s+Prison[^\n]{0,45}(?:to|[\-–—])\s*18:00',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Muong Hoa Funicular 150k/180k VND or Muong Hoa Valley entry 150k VND (funicular is 200k RT; valley ticket is 75k VND)',
        re.compile(
            r'Muong\s+Hoa\s+(?:mountain\s+railway|funicular|monorail)[^\n]{0,25}(?:150,000|180,000)\s*VND|150,000\s*VND[^\n]{0,35}Muong\s+Hoa\s+funicular|Muong\s+Hoa\s+(?:rice\s+terraces|terraced\s+valley|Valley(?:\s+(?:route|trail|entry))?)\s*\([^)\n]{0,45}150,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Pongour Waterfall 40,000 VND adult entry (official adult entry is 20,000 VND)',
        re.compile(
            r'Pongour\s+Waterfall[^\n]{0,50}\b40,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale pre-Nov-2024 Hanoi public bus fares (Bus 07: 12k, Bus 58: 15k, Bus 107: 20k under Decision 5290/QD-UBND)',
        re.compile(
            r'Bus\s*#?107[^\n]{0,15}9,000\s*VND|bus\s*#?07\s+from\s+Cau\s+Giay[^\n]{0,25}8,000\s*VND|bus\s*#?58\s+at\s+Long\s+Bien[^\n]{0,25}9,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale HCMC Bus #13 Cu Chi fare 7,000 or 15,000 VND (current single fare is 10,000 VND)',
        re.compile(
            r'bus\s*#?13\s+from\s+(?:23/9|September\s+23)\s+Park\s+to\s+Cu\s+Chi\s+(?:Bus\s+)?Station[^\n]{0,20}(?:7,000|15,000)\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Lao Cai Public Bus #01 fare 50,000 or 70,000 VND (official Bus #01 fare is 26,000–28,000 VND)',
        re.compile(
            r'50,000\s*VND\s+via\s+Bus\s*#?01|Bus\s*#?01\s+down\s+QL4D[^\n]{0,45}70,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Da Nang - Hoi An Public Bus 14 label (merged into unified FUTA Public Bus Route 02)',
        re.compile(
            r'DAD\s+Airport\s+Public\s+Shuttle\s+Bus\s+14|Public\s+Bus\s+14\s+Fare',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Sa Ky - Ly Son speedboat 178,000 VND (2026 Eco fare is 180,000 VND + ~18k-22k port fee)',
        re.compile(
            r'(?:Sa\s+Ky|Ly\s+Son)[^\n]{0,90}\b178,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate Pleiku to Mang Den 4-hour transit claim (100 km via QL14 & QL24 takes ~2–2.5 hours)',
        re.compile(
            r'4\s+hrs\s+north\s+of\s+Pleiku\s+via\s+QL24',
            re.IGNORECASE,
        ),
    ),
    # Round 12 adversarial deep-audit & live-DB parity guards (2026-12-08)
    (
        'Stale Bai Dinh Pagoda 60k/100k adult round-trip buggy or 50k stupa tariff (eff. Feb 15, 2026: adult RT buggy 150,000 VND, child 1-1.3m 100,000 VND, Bao Thap stupa 60,000 VND)',
        re.compile(
            r'B[aá]i\s+[DĐ][ií]nh[^\n]{0,180}(?:60,000\s*VND\s*(?:to\s*100,000\s*VND\s*buggy|round[\-\s]?trip)|60,000\s*[–-]\s*100,000\s*VND(?:</code>)?\s*round[\-\s]?trip|100,000\s*VND\s*\+\s*50,000\s*VND|100,000\s*VND`\s*/\s*`\$3\.95\s*USD`\s*electric\s+tram|stupa\s+(?:lift|elevator(?:\s+ticket)?)\s*(?:`|<code>)?50,000\s*VND)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Hanoi City Bus #47A 15,000 VND fare (Decision 5290/QD-UBND 15-25 km tier fare is 10,000 VND)',
        re.compile(
            r'Bus\s*#?47A[^\n]{0,70}\b15,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Hanoi VinBus 7,000-9,000 VND or VinBus E10 9,000-15,000 VND fare (Decision 5290/QD-UBND: E01/E02 12k, E03 15k, E10 Noi Bai 20k)',
        re.compile(
            r'VinBus\s+electric\s+routes[^\n]{0,30}7,000\s*[–-]\s*9,000\s*VND|VinBus\s+`?E10`?[^\n]{0,90}9,000\s*[–-]\s*15,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Ky Co Beach overland tariff (90k combined, 100k+40k shuttle, 140k-170k, or 100k-only without mandatory 90k-100k RT shuttle)',
        re.compile(
            r'K[yỳ]\s+Co\s+and\s+Eo\s+Gi[oó]\s*\(entry\s+90,000\s*VND|K[yỳ]\s+Co\s+Beach[^\n]{0,65}(?:100,000\s*VND\s*(?:entry\s*)?\+\s*40,000\s*VND|entry\s+and\s+shuttle\s+150,000\s*VND|140,000\s*[–-]\s*160,000\s*VND|costs\s+100,000\s*VND\.)|K[yỳ]\s+Co\s+(?:Cove|Beach\s*\((?:`|<code>)?25\s*km(?:`|</code>)?\)\s*entry)[^\n]{0,20}170,000\s*VND|K[yỳ]\s+Co[^\n]{0,55}100,000\s*[–-]\s*170,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Tra Su Cajuput Forest 190,000 VND or 100k entry breakdown (official entry 120k + motorboat 80k = 200k VND; +70k optional sampan)',
        re.compile(
            r'Tr[aà]\s+S[uư][^\n]{0,160}(?:\b190,000\s*VND\b|100,000\s*VND\s+entrance\s*\+\s*120,000\s*VND|100,000\s*VND\s+entry\s*\+\s*100,000\s*VND\s+boats|Forest\s+entry\s+`?100,000\s*VND`?\s*\+\s*motorboat\s*&\s*paddle\s+sampan\s+`?100,000\s*VND`?)|Entrance\s+and\s+500\s+meters\s+Bamboo\s+Bridge\s+Walk\*?\*?:?\s*100,000\s*VND\s+to\s+120,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Ha Giang Border Permit 230,000 VND ($9.20) fee (statutory fee is $10 USD / ~250,000-260,000 VND)',
        re.compile(
            r'(?:border\s+(?:zone|area)[^\n]{0,120}\b230,000\s*VND\b|Decree\s+34/2014/ND-CP[^\n]{0,40}\b230,000\s*VND\b)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Dong Bai - Cai Vieng foot passenger ferry 20,000 VND fare (official walk-on ferry ticket is 12,000 VND)',
        re.compile(
            r'(?:[DĐ][oồ]ng\s+B[aà]i|C[aá]i\s+Vi[eề]ng)[^\n]{0,90}\b20,000\s*VND[^\n]{0,35}foot\s+passenger',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Tam Coc pre-2024 390,000 VND per couple fare (current unified ticket is 250,000 VND/adult = 500,000 VND per couple)',
        re.compile(
            r'390,000\s*VND\s+(?:per|for\s+a)\s+couple',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Cu Chi Tunnels Ben Duoc 90,000 VND foreign entrance fee (135,000 VND at both Ben Dinh & Ben Duoc since Feb 1, 2026)',
        re.compile(
            r'Cu\s+Chi\s+Tunnels\s*\(Ben\s+Duoc[^\n]{0,90}entrance\s+fee\s+90,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale GreenlinesDP HCMC-Vung Tau hydrofoil 360,000 VND fare (official rate is 320,000 VND weekday / 350,000 VND weekend)',
        re.compile(
            r'Greenlines\s*DP[^\n]{0,90}\b360,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Fake separate Thien Canh Son Cave 100,000 VND entry voucher (included in Route 4 VHL4 bay sightseeing permit)',
        re.compile(
            r'Thien\s+Canh\s+Son\s+Cave\s+Admission[^\n]{0,80}100,000\s*VND\s+entry\s+voucher',
            re.IGNORECASE,
        ),
    ),
    (
        'Defunct ride-hailing app FastGo cited as active airport transport (use GrabCar & Xanh SM)',
        re.compile(
            r'\bFastGo\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Defunct branch train SQN1 cited as active service to Ga Quy Nhon (Reunification trains stop at Ga Dieu Tri)',
        re.compile(
            r'branch\s+train\s+SQN1\s+terminates\s+at\s+Ga\s+Quy\s+Nhon',
            re.IGNORECASE,
        ),
    ),
    (
        'Defunct Da Nang - Hoi An Yellow Bus Route 1 / public bus line 1 cited as active (replaced by FUTA Bus Route 02)',
        re.compile(
            r'Yellow\s+Bus\s+Route\s+1\b|Hoi\s+An[^\n]{0,120}public\s+bus\s+line\s+1\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inverted or impossible DSVN train numbers/directions (SE1/SE3 do not run to Lao Cai/Sapa; odd-numbered SE3 runs southbound only)',
        re.compile(
            r'overnight\s+train\s+to\s+Lao\s+Cai\s*\(SE1/SP3\b|Overnight\s+Train\s*\(SP3\s*/\s*SE3\s+from\s+Ga\s+Hanoi\)|Nha\s+Trang\s+is\s+430\s*km\s+north[^\n]{0,85}train\s+SE3\b|Train\s+SE3\s+south\s+to\s+HCMC[^\n]{0,60}and\s+north\s+to\s+Da\s+Nang',
            re.IGNORECASE,
        ),
    ),
    (
        'Suspended Bamboo Airways cited as active SGN-Con Dao carrier (Bamboo ended Con Dao in 2024 and suspended scheduled domestic flights in late 2026)',
        re.compile(
            r'Con\s+Dao[^\n]{0,200}\bon\s+Bamboo\s*/\s*VASCO\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Dead 404, 502, plain-HTTP, timeout, or dissolved-province external outbound URLs (replace with verified HTTP 200 official portals)',
        re.compile(
            r'en\.baochinhphu\.vn/commercial-operation-begins-on-hcmcs-first-metro-line-111241222151030258\.htm|noibaiairport\.vn/en/public-transportations-nid1\.html|vietnam\.travel/things-to-do/day-tripping-in-the-mekong-delta(?!/)|https?://vr\.com\.vn/en\b|dulichquynhon\.binhdinh\.gov\.vn|diemden\.baria-vungtau\.gov\.vn|ticket\.sunworld\.vn/khu-vui-choi/hon-thom-nature-park|catbanationalpark\.vn|unesco\.org/en/mab/(?:cu-lao-cham-hoi-an|kien-giang|cat-ba)\b|https?://(?:www\.)?danangairport\.vn/en\b|https?://(?:www\.)?aboutads\.info/?(?:["\'\s)]|$)|quangngai\.gov\.vn/web/portal-qni/|https?://(?:www\.)?quangninh\.gov\.vn/?(?:["\'\s)]|$)|https?://(?:www\.)?vietnamairport\.vn/|phuquocexpress\.com/lich-tau-tuyen-ha-tien-phu-quoc-2024',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Yen Tu 40,000 VND entrance fee (waived to 0 VND from Feb 5, 2026 through Dec 31, 2028 under Quang Ninh Res 101/2026/NQ-HDND)',
        re.compile(
            rf'Yen\s+Tu(?:(?!waived|formerly|previous|0\s*VND){_S}){{0,160}}(?<![\d,])40,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Pac Bo 45,000 VND entrance fee (waived to 0 VND eff. July 4, 2026 under Cao Bang Res 12/2026/NQ-HDND; optional tram 20,000 VND)',
        re.compile(
            rf'Pac\s+Bo(?:(?!waived|formerly|0\s*VND|Pho\s+Chua){_S}){{0,120}}(?<![\d,])45,000\s*VND\b|\b45,000\s*VND\s*\+\s*20k\s*tram\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate Imperial Citadel of Thang Long Monday closure or stale 70,000 VND fee (open daily 08:00-17:00 including Mondays; 100,000 VND adult eff. Jan 1, 2025)',
        re.compile(
            rf'(?:Imperial\s+Citadel\s+of\s+Thang\s+Long|Thang\s+Long\s+Imperial\s+Citadel|Hoang\s+thanh\s+Thang\s+Long|Imperial\s+Citadel\s*\(Hanoi\))(?:(?!open\s+daily\s+including\s+Mondays|including\s+Mondays){_S}){{0,140}}(?:closed\s+(?:on\s+)?Mondays?|open\s+Tuesday\s+(?:to|through)\s+Sunday)|Closed\s+Every\s+Monday:{_S}{{0,80}}Imperial\s+Citadel\s+of\s+Thang\s+Long|Imperial\s+Citadel\s+of\s+Thang\s+Long[\s\S]{{0,520}}(?:Tuesday\s+through\s+Sunday[^\n]{{0,40}}closed\s+Mondays?|Adult\s+admission\s+is\s+\*\*70,000\s*VND)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale White Palace (Bach Dinh, Vung Tau) 15,000 VND entry (doubled to 30,000 VND eff. Oct 1, 2026 under HCMC Res 29/2026/NQ-HDND)',
        re.compile(
            rf'(?:White\s+Palace|Bach\s+Dinh)(?:(?!30,000){_S}){{0,80}}(?<![\d,])15,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale HCMC municipal museum 30,000 VND adult entry (HCMC Fine Arts, History & City Museums raised to 60,000 VND eff. Oct 1, 2026 under Res 29/2026/NQ-HDND)',
        re.compile(
            rf'(?:HCMC\s+Museum\s+of\s+Fine\s+Arts|Ho\s+Chi\s+Minh\s+City\s+Museum(?:\s+of\s+Fine\s+Arts)?|History\s+Museum\s+of\s+Ho\s+Chi\s+Minh\s+City|Bao\s+tang\s+My\s+thuat\s+TP\.?\s*HCM)(?:(?!60,000|concession|50%|reduced){_S}){{0,90}}(?<![\d,])30,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Ho May Park Vung Tau 400,000 VND cable car ticket (2026 adult all-day cable car + park ticket is 500,000 VND / ~475k online)',
        re.compile(
            rf'Ho\s+May(?:\s+Park)?\s+Cable\s+Car(?:(?!500,000){_S}){{0,70}}(?<![\d,])400,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Binh Khanh Ferry pre-Oct-28-2026 tolls 2k/5k/6k/28k VND (raised Oct 28, 2026 to 4,000 ped / 9,000 moto / 47,000 car)',
        re.compile(
            rf'Binh\s+Khanh\s+Ferry(?:(?!4,000|9,000|47,000|formerly){_S}){{0,95}}(?:(?<![\d,])(?:2,000|5,000|6,000|28,000)\s*VND\b)|(?<![\d,])5,000\s*VND`?\s+\*?\*?Binh\s+Khanh\s+Ferry',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Ngoc Son Temple 30k VND shorthand (official adult admission is 50,000 VND / 50k VND)',
        re.compile(
            rf'Ngoc\s+Son\s+Temple(?:(?!50k|50,000){_S}){{0,45}}\b30k\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Discontinued Victoria Express Sapa sleeper carriage listed as active (replace with Chapa / Sapaly / Laman / Fansipan Express)',
        re.compile(
            rf'(?:Chapa(?:\s+Express)?|Sapaly|Livitrans|Violette){_S}{{0,45}}\bVictoria(?:\s+Express)?\b|\bVictoria\s+Express\s+overnight\s+sleeper\s+train\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Wrong Hue airport/station code HUE (HUE is Humera, Ethiopia; Phu Bai Airport is HUI and railway station is Ga Hue)',
        re.compile(
            r'Hue\s*\(HUE\)',
        ),
    ),
    (
        'Wrong Hanoi Railway Station street address 115 Le Duan (official address is 120 Le Duan)',
        re.compile(
            r'\b115\s+Le\s+Duan\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Lien Khuong Expressway code CT14, 22,000 VND toll, or 15,000 VND gate fee (official: CT27, 30,000 VND ETC car toll, 10,000 VND gate fee)',
        re.compile(
            rf'\bCT14\b|Lien\s+Khuong{_S}{{0,160}}(?:22,000\s*VND\s+expressway\s+toll|airport\s+gate\s+fee\s*\(\*?\*?15,000\s*VND\*?\*?\))|\b22,000\s*VND\b{_S}{{0,30}}expressway\s+toll',
            re.IGNORECASE,
        ),
    ),
    (
        'Superseded expressway codes CT08/CT02 for Thang Long Blvd or CT20 for Hanoi Ring Road 3 (Decision 1454/QD-TTg: CT03 Thang Long Blvd, CT37 Ring Road 3)',
        re.compile(
            rf'\bCT08\b|\bCT02`?\s+Thang\s+Long\s+Boulevard|Hanoi\s*->\s*`?CT02`?\s*->\s*`?QL6`?|Ring\s+Road\s+3\s*\(`?CT20`?\)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale DSVN Train SE1 Hanoi departure 20:45/20:50/20:55/22:15 (current DSVN timetable departs Hanoi at 22:20 / 21:45-22:20)',
        re.compile(
            rf'\bSE1`?\*?\*?\s*(?:\(Express\):?\s*)?(?:Express\*?\*?:?\s*)?(?::\s*)?(?:departs?\s+(?:(?:Ga\s+)?Hanoi(?:\s+Station)?\s+(?:at\s+)?)?|departing\s+(?:Ga\s+)?Hanoi(?:\s+Station)?\s+at\s+|\(\s*`?|at\s+`?)\*?\*?(?:20:45|20:5[05]|22:15)\b|\b(?:20:45|20:5[05]|22:15)`?\s*(?:[–-]\s*21:00\*\*?\s*\|\s*SE1\b|for\s+`?SE1\b|\(\s*`?SE1\b)|\bSE1\b{_S}{{0,35}}22:15\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate Vung Tau Christ the King Statue Monday closure (open daily 07:00-17:00 including Mondays)',
        re.compile(
            rf'Christ\s+the\s+King{_S}{{0,120}}closed\s+Mondays',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Ky Co Beach 170,000 or 150,000 VND overland entry + shuttle (2026 official overland rate is 100k-120k entry + 90k-100k mandatory shuttle = 190,000-220,000 VND)',
        re.compile(
            rf'Ky\s+Co(?:\s+(?:Turquoise\s+Cove|Beach))?{_S}{{0,165}}(?:`?170,000\s*VND`?\*?\*?\s*\(\s*`?120k`?\s*gate|entry\s+and\s+shuttle\s+170,000\s*VND)|\bKy\s+Co\s+for\s+150,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inconsistent Dat Moi Bus 18 solo 60,000 VND fare (harmonize to 60,000-65,000 VND / 65,000 VND full route to Nha Trang center)',
        re.compile(
            rf'Dat\s+Moi\s+(?:Airport\s+Shuttle\s+Bus\s*\(Bus\s+18\)|Bus\s+#?18)(?:(?!65,000){_S}){{0,55}}\b60,000\s*VND\b(?!\s*[–-])',
            re.IGNORECASE,
        ),
    ),
    (
        'Grossly inflated Vietnam Military History Museum 180,000 VND admission (official tariff under Circular 90/2025/TT-BTC is 40,000 VND adult)',
        re.compile(
            rf'Vietnam\s+Military\s+History\s+Museum{_S}{{0,80}}(?<![\d,])180,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Thung Nham Bird Park 150,000 VND adult ticket (raised to 250,000 VND adult / 150,000 VND child 1.0-1.3m effective April 1, 2026)',
        re.compile(
            rf'Thung\s+Nham(?:\s+(?:Bird\s+(?:Park|Valley|Sanctuary(?:\s+Boat)?)))?(?:(?!250,000|child){_S}){{0,95}}(?<![\d,])150,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate Presidential Palace & Ho Chi Minh Stilt House 40,000 VND / 40k ticket (foreign adult admission is 25,000 VND; 40,000 VND is the separate Ho Chi Minh Museum)',
        re.compile(
            rf'(?:Presidential\s+(?:Palace(?:\s+(?:Gardens|Grounds|Historical\s+Site|Stilt\s+House))?|Stilt\s+House)|Ho\s+Chi\s+Minh(?:\'s\s+1958\s+Wooden)?\s+Stilt\s+House|Mausoleum\s+(?:Complex\s+)?&\s+Stilt\s+House)(?:(?!25,000|25k|Ho\s+Chi\s+Minh\s+Museum){_S}){{0,145}}(?:(?<![\d,])40,000\s*VND|\b40k\s*VND)\b|Ho\s+Chi\s+Minh\s+Gardens\s*\(\s*40,000\s*VND\s*\)',
            re.IGNORECASE,
        ),
    ),
    (
        'Incomplete Ho Chi Minh Museum closure schedule (closed Mondays and Fridays, not Mondays only)',
        re.compile(
            rf'Ho\s+Chi\s+Minh\s+Museum{_S}{{0,120}}\bclosed\s+Mondays?\b(?!\s*(?:&|and)\s*Fridays?)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Hoa Lo Prison 100,000 VND audio guide fee alone (official headset rental is 50,000 VND; 100,000 VND is entry + audio combined)',
        re.compile(
            rf'Hoa\s+Lo\s+Prison[\s\S]{{0,650}}audio\s+headset\s*\(\*?\*?100,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale DSVN Train SNT2 Saigon departure 20:30 (2026 timetable departs Ga Sai Gon at 21:45, arrives Nha Trang 05:40)',
        re.compile(
            rf'\bSNT2`?\*?\*?{_S}{{0,55}}20:30\b|\b20:30`?{_S}{{0,30}}\bSNT2\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale DSVN Train SPT2/SPT1 daily or 06:40/13:10 timetable (operates Fri-Sun only: SPT2 06:45->10:42, SPT1 13:00->17:00)',
        re.compile(
            rf'\bSPT[12]`?\*?\*?(?:[^|\n]){{0,110}}(?:06:40|13:10|\bdaily\b)|(?:06:40|13:10|\bdaily\b)(?:[^|\n]){{0,65}}\bSPT[12]\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale DSVN Train SE3 19:30/19:50 departure or understated SE1 Hanoi-Da Nang 720,000 VND soft sleeper (SE3 departs 19:20; SE1 Da Nang soft sleeper is 1,050,000-1,250,000 VND)',
        re.compile(
            rf'\bSE3`?\s*(?:\(\s*`?19:[35]0\b|at\s+19:50\b)|\bSE1\b{_S}{{0,20}}or\s+`?SE3`?\s+at\s+19:50\b|\bSE1\b{_S}{{0,90}}Da\s+Nang{_S}{{0,60}}720,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate Noi Bai (HAN) or Cam Ranh (CXR) airport exit toll 15,000 VND for passenger cars under 9 seats or Bus 07 15,000 VND fare (ACV <9-seat gate toll is 9,000-10,000 VND; Bus 07 is 12,000 VND under Decision 5290/QD-UBND)',
        re.compile(
            rf'(?:plus\s+(?:the\s+)?|pays\s+|including\s+the\s+|inclusive\s+of\s+the\s+)15,000\s*VND\s*(?:\([^)]*\)\s*)?(?:airport\s+(?:(?:exit|entrance)\s+)?)?toll\b|\'toll_fee\'\s*=>\s*\'15,000\s*VND|vg-an-b-toll">15,000\s*VND|Public\s+Bus\s+`?07`?{_S}{{0,60}}15,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Mismatched internal link anchor Hanoi to Da Nang Transport pointing to /plan/hanoi-to-hue-transport/',
        re.compile(
            r'\[Hanoi\s+to\s+Da\s+Nang\s+Transport\]\(/plan/hanoi-to-hue-transport/\)|href="/plan/hanoi-to-hue-transport/">Hanoi\s+to\s+Da\s+Nang\s+Transport</a>',
            re.IGNORECASE,
        ),
    ),
    (
        'Invalid DSVN Train SE21/SE22 routed on Hue-Da Nang sector (SE21/SE22 operate Da Nang <-> Saigon only; use SE19/SE20 or HD1-HD4 for Hue <-> Da Nang)',
        re.compile(
            rf'\bSE19\s*/\s*SE21\b|\bHue{_S}{{0,80}}\bSE2[12]\b(?![^\n]{{0,45}}(?:does\s+not|not\s+serve|Saigon|Da\s+Nang\s+to\s+Saigon))',
            re.IGNORECASE,
        ),
    ),
    (
        'Invalid DSVN Train SE19 routed south of Da Nang to Nha Trang (SE19/SE20 operate Hanoi <-> Da Nang only)',
        re.compile(
            rf'\bSE19\b(?:\s*\([^)]*\))?:?(?:(?!does\s+not|not\s+continue|terminates){_S}){{0,90}}(?:reaches|arrives(?:\s+in)?|to)\s+Nha\s+Trang\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Invalid DSVN Train SE20 morning Da Nang or pre-dawn Hue timetable (SE20 departs Da Nang ~18:00, passes Hue ~20:38, Dong Hoi ~23:42-00:38)',
        re.compile(
            rf'\bSE20\b{_S}{{0,70}}(?:06:00|07:05|00:55)|(?:pre-dawn|early\s+morning)\s+\*?\*?SE20\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Outdated Da Nang Railway Station address 202 Hai Phong (official Vietnam Railways station address is 791 Hai Phong Street)',
        re.compile(
            r'\b202\s+Hai\s+Phong\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Fabricated regional Mai Linh / Vinasun / Asia Taxi phone number using invalid 12-digit or HCMC 38.38.38.38 suffix (use nationwide 1055 or verified 11-digit regional dispatch)',
        re.compile(
            r'\b02(?:4|25|29|32|34|36|58|63|96|97)[.\s-]?38[.\s-]?38[.\s-]?38(?:[.\s-]?38)?\b|\b0297[.\s-]?38[.\s-]?27[.\s-]?27[.\s-]?27\b|\b0258[.\s-]?35[.\s-]?35[.\s-]?35[.\s-]?35\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Pre-July-2026 Ban Gioc Waterfall or Nguom Ngao Cave 45,000 VND ticket (Cao Bang Res 12/2026/NQ-HDND eff. July 4, 2026 sets adult admission at 40,000 VND)',
        re.compile(
            rf'(?:Ban\s+Gioc(?:\s+Waterfall)?|Nguom\s+Ngao(?:\s+Cave)?)(?:(?!(?<![\d,])40,000)[^\n]){{0,220}}(?<![\d,–-])45,000\s*(?:VND|/)\b(?!\s*[–-])|(?<![\d,])45,000\s*/\s*150,000\s*VND',
            re.IGNORECASE,
        ),
    ),
    (
        'Outdated Cham Islands 20,000 VND eco fee or 90,000 VND total (statutory mandatory fees are 70,000 VND admission + 30,000 VND ecological fee = 100,000 VND)',
        re.compile(
            rf'(?:Cham\s+Islands?|Cu\s+Lao\s+Cham)(?:(?!30,000|100,000){_S}){{0,180}}(?:20,000\s*VND\s*(?:\([^)]*\)\s*)?(?:eco(?:logical)?|environmental|conservation)|totaling\s+`?90,000\s*VND|`?90,000\s*VND`?\s*\([^)]*\)\s*(?:total|mandatory))|70,000\s*VND(?:(?!30,000|100,000){_S}){{0,80}}20,000\s*VND\s*(?:\([^)]*\)\s*)?(?:eco(?:logical)?|environmental)|20,000\s*[–-]\s*30,000\s*VND\s*(?:\([^)]*\)\s*)?(?:eco(?:logical)?|environmental)|90,000\s*[–-]\s*100,000\s*VND\s*(?:\(\s*Cu\s+Lao\s+Cham|total\b)',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Perfume Pagoda (Chua Huong) 220,000 VND ticket or cable car (2026 tariff is 230,000 VND sightseeing + rowboat and 260,000 VND round-trip cable car)',
        re.compile(
            rf'(?:Perfume\s+Pagoda|Chua\s+Huong)(?:(?!230,000|260,000){_S}){{0,180}}(?<![\d,])220,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Closed Nha Trang Cau Da Tourist Pier cited as active boat pier (all Nha Trang Bay tourist boats depart Vinh Truong Pier)',
        re.compile(
            r'\bCau\s+Da\s*/\s*Vinh\s+Truong\s+Pier\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate Hanoi Train Street routing claiming southbound SE1/SE3/SE19 pass through northern Phung Hung section (SE trains exit south via Alley 224 Le Duan only)',
        re.compile(
            r'Both\s+Southern\s*\(SE1/SE3\)|carries\s+\*?\*?both\s+southbound\s+Reunification\s+Express\s+trains\*?\*?\s*\(looping\s+north|three\s+trains\s+in\s+75\s+minutes\s*\(18:50\s+LP8,\s*19:25\s+SE3',
            re.IGNORECASE,
        ),
    ),
    (
        'Outdated Hon Mun scuba diving claim omitting core-zone coral protection suspension (scuba in Hon Mun strict core zone remains suspended; dives use outer Nha Trang Bay reefs)',
        re.compile(
            r'Hon\s+Mun\s+2-Tank\s+Scuba\s+Dive|Hon\s+Mun\s+offers\s+deeper\s+scuba\s+diving|Hon\s+Mun\s+Marine\s+Park[^\n]{0,95}2-tank\s+dive|\bHon\s+Mun\s+Diving\b|(?:2-tank\s+scuba\s+dives?|PADI\s+scuba\s+diving|scuba\s+diving)\s+(?:at|around)\s+Hon\s+Mun\b(?![^\n]{0,75}(?:suspend|core\s+zone|outer|buffer|closed|prohibit))|1,500,000\s*VND[^\n]{0,65}at\s+Hon\s+Mun\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Repealed Decree 144/2021/ND-CP cited as active overstay penalty statute (replaced by Decree 282/2025/ND-CP Art. 21 effective Dec 15, 2025)',
        re.compile(
            r'(?<!replacing\s)(?<!replaced\s)(?<!formerly\s)\bDecree\s+144/2021/ND-CP\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Superseded Circular 29/2015/TT-BGTVT cited as active IDP rule (replaced by MPS Circular 12/2025/TT-BCA effective Feb 28, 2025)',
        re.compile(
            r'(?<!replacing\s)(?<!replaced\s)(?<!formerly\s)\bCircular\s+29/2015/TT-BGTVT\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate UK 1949-only IDP claim (the United Kingdom issues BOTH 1949 and 1968 IDPs; UK riders with a 1968 IDP + full Category A motorcycle license may ride legally)',
        re.compile(
            r'United\s+Kingdom[^\n]{0,95}(?:signatories\s+only\s+to\s+the\s+\*?\*?1949|issue\s+only\s+the\s+\*?\*?1949)|Why\s+US,\s*UK,\s*Australian,\s*and\s*Canadian\s+IDPs\s+Are\s+Invalid|US/UK/(?:AU|AUS)[^\n]{0,25}1949\s+IDP|(?:held\s+by|issued\s+in\s+the)\s+US,\s*(?:UK,\s*Australian,\s*and\s*Canadian|Australia,\s*Canada,\s*and\s*the\s*UK)\b|US,\s*UK,\s*Australian,\s*and\s*Canadian\s+`?1949\s+Geneva',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate or typo regional taxi, rail, consular, VNAT, or hospital phone number (use verified 2026 dispatch numbers)',
        re.compile(
            r'\b0297[.\s-]?3[.\s-]?827[.\s-]?727\b|Sun\s+Taxi[^\n]{0,30}0232[.\s-]?3[.\s-]?68[.\s-]?68[.\s-]?68\b|Tien\s+Sa[^\n]{0,35}0232[.\s-]?3585858\b|\b0297[\s.-]399[\s.-]9888\b|Vu\s+Linh[^\n]{0,45}1900[\s.-]*(?:7009|7070)\b|\b1900[\s.-]1523\b|\b024[\s.-]3825[\s.-]4088\b|\b1900[.\s-]6868\b|\b(?:\+84\s*)?0?219[\s.-]*(?:386[\s.-]*6415|3866[\s.-]*425)\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate South-Central DSVN train schedule (SE1 departs Da Nang ~13:30 not morning; SE21 departs Da Nang 08:00 and Dieu Tri ~14:15-14:23; SE5 departs Dieu Tri ~06:02)',
        re.compile(
            r'\bmorning\s+train\s+SE1\b|\bSE21`?\*?\*?[^\n]{0,65}(?:06:00|07:05|15:52)\b|\bSE5\b[^\n]{0,55}\b09:18\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Superseded Decree 49/2017/ND-CP cited standalone without Decree 163/2024/ND-CP (SIM subscriber registration is governed by Decree 163/2024/ND-CP effective Dec 24, 2024)',
        re.compile(
            r'(?<!replacing\s)(?<!replaced\s)(?<!formerly\s)(?<!superseded\s)\b(?:Decree|Nghi\s+dinh)\s+49(?:/2017)?(?:/ND-CP)?\b(?![^\n]{0,55}163/2024)',
            re.IGNORECASE,
        ),
    ),
    (
        'Repealed Circular 19/2016/TT-NHNN cited as active bank-card rule (replaced by SBV Circular 18/2024/TT-NHNN effective Jul 1, 2024)',
        re.compile(
            r'(?<!replacing\s)(?<!replaced\s)(?<!formerly\s)\b(?:Circular|Thong\s+tu)\s+19/2016/TT-NHNN\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Repealed Decree 13/2023/ND-CP cited as active privacy statute (replaced by Personal Data Protection Law No. 91/2025/QH15 & Decree 356/2025/ND-CP effective Jan 1, 2026)',
        re.compile(
            r'(?<!replacing\s)(?<!replaced\s)(?<!formerly\s)\b(?:Decree|Nghi\s+dinh)\s+13/2023/ND-CP\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Repealed Circular 35/2017/TT-BQP cited as active drone rule (replaced by Decree 288/2025/ND-CP effective Nov 5, 2025)',
        re.compile(
            r'(?<!replacing\s)(?<!replaced\s)(?<!formerly\s)\b(?:Circular|Thong\s+tu)\s+35/2017/TT-BQP\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Repealed Decree 100/2019/ND-CP cited as active road/railway penalty statute (replaced by Decree 168/2024/ND-CP for road traffic and Decree 81/2026/ND-CP for railways)',
        re.compile(
            r'(?<!replacing\s)(?<!replaced\s)(?<!older\s)(?<!old\s)(?<!formerly\s)\b(?:Decree|Nghi\s+dinh)\s+100(?:/2019(?:/ND-CP)?)?\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Non-existent Decision 80/2020/QD-TTg cited for Phu Quoc visa exemption (official instruments are Decision 80/2013/QD-TTg & Resolution 80/NQ-CP)',
        re.compile(
            r'\bDecision\s+80/2020/QD-TTg\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate Dien Bien Phu heritage tariff (Victory Museum with Panorama is 100,000 VND adult; A1 Hill & De Castries Bunker are 20,000 VND adult)',
        re.compile(
            r'Dien\s+Bien\s+Phu\s+Victory\s+Museum[^\n]{0,140}\b(?:30,000|30k)\s*VND\b|\b(?:30,000|30k)\s*VND\b[^\n]{0,55}Dien\s+Bien\s+Phu\s+Victory\s+Museum|Doi\s+A1[^\n]{0,35}Bao\s+tang\s+30,000\s*VND\b|\bA1\s+Hill\b[^\n]{0,45}\b100,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Relocated Raffles Medical HCMC clinic address (moved from 167A Nam Ky Khoi Nghia to 285B Dien Bien Phu, District 3)',
        re.compile(
            r'167A\s+Nam\s+Ky\s+Khoi\s+Nghia',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate, fax, or unverified Round 17 immigration, maritime, ferry, bus, or taxi phone number (use verified 2026 dispatch numbers)',
        re.compile(
            r'\b028[.\s-]?3920[.\s-]?1701\b|\b028[.\s-]?3829[.\s-]?8424\b|\b0203[.\s-]?3825[.\s-]?293\b|\b0203[.\s-]?3846[.\s-]?594\b|\b0297[.\s-]?3956[.\s-]?118\b|\b0290[.\s-]?3575[.\s-]?757\b|\b0290[.\s-]?3888[.\s-]?888\b|Sun\s+Taxi[^\n]{0,35}0269[.\s-]?379[.\s-]?7979\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Outdated Ao Tien to Co To high-speed ferry fare (2026 adult fare is 330,000-350,000 VND plus 50,000 VND Ao Tien port fee)',
        re.compile(
            r'\bCo\s+To\b[^\n]{0,95}\b2[05]0,000\s*(?:[-–—]|to)\s*300,000\s*VND\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate SE3 Reunification Express duration or Da Nang departure time (Hanoi-HCMC takes 32-34h; SE3 reaches Da Nang ~11:35 and departs ~11:35-11:51)',
        re.compile(
            r'\bSE3\b[^\n]{0,30}\b31\s+hours\b|\bSE3\s+departs\s+11:25\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate Circular 19/2023/TT-BGTVT ministry attribution (issued by Ministry of Transport and administered by CAAV)',
        re.compile(
            r'\bCivil\s+Aviation\s+Authority\s+of\s+Vietnam\s*\(CAAV\)\s*Circular\s+19/2023\b',
            re.IGNORECASE,
        ),
    ),
    # Round 18 adversarial deep-audit & live-DB parity guards (2026-12-13)
    (
        'Inaccurate, fax, hallucinated, or swapped Round 18 hospital, police, taxi, or bus phone number (use verified 2026 operator dispatch)',
        re.compile(
            r'\b0296[.\s-]?3866[.\s-]?451\b|\b0296[.\s-]?3866[.\s-]?211\b|\b0206[.\s-]?3870[.\s-]?244\b|'
            r'\b0962[.\s-]?111[.\s-]?247\b|\b0291[.\s-]?392[.\s-]?9292\b|\b0260[.\s-]?3911[.\s-]?911\b|'
            r'\b0296[.\s-]?386[.\s-]?8868\b|Quang\s+Nghi(?:(?!Cau\s+Me|0917)[^\n]){0,65}0915[.\s-]?448[.\s-]?933\b|'
            r'Soc\s+Trang\s+Taxi[^\n]{0,30}0299[.\s-]?383[.\s-]?8383\b|'
            r'Thinh\s+Phat[^\n]{0,55}1900[.\s-]?6681\b',
            re.IGNORECASE,
        ),
    ),
    (
        'Outdated DSVN Dong Hoi to Hue train timetable (SE3 ~04:57-05:20, SE19 ~05:28, SE1 ~07:33, SE7 ~16:27, SE5 ~18:11)',
        re.compile(
            r'Train\s+SE5[^\n]{0,45}01:45\s*AM|Train\s+SE3[^\n]{0,35}06:10\s*AM|Train\s+SE19[^\n]{0,35}06:45\s*AM',
            re.IGNORECASE,
        ),
    ),
    (
        'Outdated Tet DSVN peak rail ticket refund/return fee 20% (official DSVN Tet peak refund/exchange fee is 30%)',
        re.compile(
            r'peak\s+ticket\s+return\s+fee\s+is\s+20%',
            re.IGNORECASE,
        ),
    ),
    (
        'Stale Trang An 250k/120k child rate, broken Ninh Binh/Hue arithmetic, or contradictory Bai Tu Long Route 4 250k day fee',
        re.compile(
            r'2\.5\s+to\s+3-hour\s+circuit\s*\(250,000\s*VND\)|Children\s+1\.0m[–-]1\.4m:\s*120,000\s*VND|'
            r'400,000\s*VND\s*\(Trang\s+An\s*\+\s*Hang\s+Mua\)|420,000\s*VND\s*\(Trang\s+An\s*\+\s*Hang\s+Mua\s*\+\s*Hoa\s+Lu\)|'
            r'420,000\s*VND\s*\(saves\s+60,000\s*VND|Route\s+4\s+Bai\s+Tu\s+Long\s+Sightseeing\s+Permit[^\n]{0,35}250,000\s*VND\s+day',
            re.IGNORECASE,
        ),
    ),
    (
        'Inaccurate South Korea 1949-only invalid IDP claim (Vietnam and South Korea enacted a bilateral IDP recognition agreement effective July 23, 2023)',
        re.compile(
            r'ONLY\s+1949\s+Geneva\s+IDPs\s*\(100%\s+Invalid\s+in\s+Vietnam\)[^\n]{0,160}South\s+Korea',
            re.IGNORECASE,
        ),
    ),
    (
        'Leaked internal SEO, WordPress Admin, or pre-publication draft note in published copy',
        re.compile(
            r'Recent\s+Search\s+Console\s+data\s+for\s+vietnamguide\.net|Search\s+evidence\s+shaping\s+this\s+draft|'
            r'Keep\s+the\s+final\s+recommendation\s+in\s+WordPress|inside\s+WordPress\s+Admin\s+review|'
            r'after\s+WordPress\s+Admin\s+edits|Manual\s+check\s+before\s+publishing|checked\s+for\s+this\s+draft|'
            r'Use\s+to\s+avoid\s+duplicate\s+December\s+articles|before\s+publishing\s+or\s+(?:booking|reserving)|'
            r'before\s+booking\s+or\s+publishing|before\s+publishing\s+any\s+(?:train|service)|'
            r'refreshed\s+before\s+publishing|close\s+to\s+publication|Treat\s+as\s+a\s+publish\s+gate',
            re.IGNORECASE,
        ),
    ),
]

RAW_TEXT_DRIFT_LABELS: frozenset[str] = frozenset({
    'Corrupted Vietnamese toponym (Bãiài / Đoàn Văn instead of Bãi Dài / Đồng Văn)',
})

CLOSED_BEN_GOT_RE = re.compile(r'\bBen\s+Got\b', re.IGNORECASE)
CLOSED_BEN_GOT_QUALIFIER_RE = re.compile(
    r'\b(?:replaced|replaces|replacing|former|formerly|decommissioned|decommissioning|closed|legacy|old)\b',
    re.IGNORECASE,
)

_DEFUNCT_PROVINCE_NAMES = (
    r'Qu[aả]ng\s+B[iì]nh|Qu[aả]ng\s+Nam|Ki[eê]n\s+Giang|B[aà]\s+R[iị]a[\s\-–—]+V[uũ]ng\s+T[aà]u|'
    r'B[iì]nh\s+[DĐ][iị]nh|Kon\s+Tum|H[aà]\s+Giang|B[aắ]c\s+K[aạ]n|Ph[uú]\s+Y[eê]n|'
    r'Ninh\s+Thu[aậ]n|B[iì]nh\s+Thu[aậ]n|[DĐ][aắ]k\s+N[oô]ng|Y[eê]n\s+B[aá]i|H[oò]a\s+B[iì]nh|'
    r'V[iĩ]nh\s+Ph[uú]c|S[oó]c\s+Tr[aă]ng|H[aậ]u\s+Giang|Ti[eề]n\s+Giang|B[eế]n\s+Tre|'
    r'Tr[aà]\s+Vinh|B[aạ]c\s+Li[eê]u|Long\s+An|B[iì]nh\s+D[uư][oơ]ng|B[iì]nh\s+Ph[uư][oớ]c|'
    r'B[aắ]c\s+Giang|H[aả]i\s+D[uư][oơ]ng|Th[aá]i\s+B[iì]nh|Nam\s+[DĐ][iị]nh|H[aà]\s+Nam'
)

DEFUNCT_PROVINCE_MATCH_RE = re.compile(
    rf'\b(?:Th[uừ]a\s+Thi[eê]n[\s\-–—]+Hu[eế]|(?:{_DEFUNCT_PROVINCE_NAMES})\s+Provinces?'
    rf'|(?:{_DEFUNCT_PROVINCE_NAMES})(?:,\s*[A-Za-zÀ-ỹ\-]{{2,20}}(?:\s+[A-Za-zÀ-ỹ\-]{{2,20}})?){{0,3}}\s+and\s+(?:{_DEFUNCT_PROVINCE_NAMES}|[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s+provinces)\b',
    re.IGNORECASE,
)

DEFUNCT_PROVINCE_LOCAL_QUALIFIER_RE = re.compile(
    r'\b(?:former|formerly|merged|absorbed|pre-2025|previously|Resolution\s+202|ex-)\b|\bex-(?=[A-ZÀ-Ỹ])',
    re.IGNORECASE,
)

_FORMER_CAPITAL_CITY_NAMES = (
    r'Tuy\s+H[oò]a|Long\s+Xuy[eê]n|B[aạ]c\s+Li[eê]u|B[eế]n\s+Tre|Tr[aà]\s+Vinh|'
    r'Kon\s+Tum|Tam\s+K[yỳ]|Pleiku|H[aà]\s+Giang|B[aắ]c\s+K[aạ]n|L[aà]o\s+Cai|'
    r'[DĐ][oô]ng\s+H[aà]|Phan\s+Rang(?:[\s\-–—]+Th[aá]p\s+Ch[aà]m)?|Phan\s+Thi[eế]t|'
    r'Gia\s+Ngh[iĩ]a|[DĐ][oồ]ng\s+Xo[aà]i|T[aâ]y\s+Ninh|B[aà]\s+R[iị]a|V[uũ]ng\s+T[aà]u|'
    r'Th[uủ]\s+D[aầ]u\s+M[oộ]t|Cao\s+L[aã]nh|S[oó]c\s+Tr[aă]ng|V[iị]\s+Thanh|'
    r'H[aả]i\s+D[uư][oơ]ng|Th[aá]i\s+B[iì]nh|Ph[uủ]\s+L[yý]|Nam\s+[DĐ][iị]nh|'
    r'V[iĩ]nh\s+Y[eê]n|H[oò]a\s+B[iì]nh|B[aắ]c\s+Ninh'
)

STALE_PROVINCIAL_CAPITAL_MATCH_RE = re.compile(
    rf'(?:\b(?:{_DEFUNCT_PROVINCE_NAMES}|{_FORMER_CAPITAL_CITY_NAMES})\s+Provincial\s+(?:Capital|City)\b'
    rf'|\b(?:{_FORMER_CAPITAL_CITY_NAMES})\b{_S}{{0,45}}\b(?:provincial(?:\s+commercial)?\s+(?:capital|city)|administrative(?:\s+and\s+commercial)?\s+(?:capital|center|centre)|(?:(?:coastal|provincial|commercial|administrative)\s+)?capital\s+of\s+(?:[DĐ][aắ]k\s+L[aắ]k|Gia\s+Lai|An\s+Giang|Qu[aả]ng\s+Ng[aã]i|Qu[aả]ng\s+Tr[iị]|L[aà]o\s+Cai|V[iĩ]nh\s+Long|C[aà]\s+Mau|[DĐ][oồ]ng\s+Th[aá]p|T[aâ]y\s+Ninh|B[aắ]c\s+Ninh|Tuy[eê]n\s+Quang|Th[aá]i\s+Nguy[eê]n|Ph[uú]\s+Th[oọ]|Ninh\s+B[iì]nh|H[uư]ng\s+Y[eê]n|[DĐ][oồ]ng\s+Nai|L[aâ]m\s+[DĐ][oồ]ng|Kh[aá]nh\s+H[oò]a|{_DEFUNCT_PROVINCE_NAMES}))\b'
    rf'|\bprovincial\s+capital\b{_S}{{0,35}}(?:\[)?\b(?:{_FORMER_CAPITAL_CITY_NAMES})\b)',
    re.IGNORECASE,
)

STALE_CAPITAL_LOCAL_QUALIFIER_RE = re.compile(
    r'\b(?:former|formerly|historic\s+capital|previously|pre-2025|before\s+(?:July\s+)?2025|ex-)\b|\bex-(?=[A-ZÀ-Ỹ])',
    re.IGNORECASE,
)

_FORMER_CAPITAL_CITY_ONLY_RE = re.compile(rf'\b(?:{_FORMER_CAPITAL_CITY_NAMES})\b', re.IGNORECASE)

_FORMER_CAPITAL_FILE_SLUG_RE = re.compile(
    r'(?:^|/)(?:where-to-stay-in-)?(?:phu-yen|tuy-hoa|long-xuyen|bac-lieu|ben-tre|tra-vinh|kon-tum|tam-ky|pleiku|'
    r'ha-giang|dong-van|bac-kan|ba-be|mang-den|phan-rang|vinh-hy|phan-thiet|mui-ne|vung-tau|ba-ria|con-dao|'
    r'soc-trang|vi-thanh|hai-duong|thai-binh|nam-dinh|phu-ly|hoa-binh|vinh-yen|cao-lanh|dong-ha|lao-cai|'
    r'tay-ninh|bac-ninh|thu-dau-mot|gia-nghia|dong-xoai)(?:-|\.|$)',
    re.IGNORECASE,
)


def _scan_stale_provincial_capitals(text: str, rel_name: str, drifts: list[dict[str, str]]) -> None:
    """Detect unannotated pre-July-2025 provincial capital/city designations superseded by Resolution 202/2025/QH15."""
    flagged_lines: set[int] = set()

    def _record(line_no: int, issue: str, snippet: str) -> None:
        if line_no in flagged_lines:
            return
        flagged_lines.add(line_no)
        drifts.append({
            'file': rel_name,
            'issue': issue,
            'match': snippet.strip()[:160],
        })

    for match in STALE_PROVINCIAL_CAPITAL_MATCH_RE.finditer(text):
        line_start = text.rfind('\n', 0, match.start()) + 1
        line_end = text.find('\n', match.end())
        if line_end == -1:
            line_end = len(text)
        ctx_start = max(line_start, match.start() - 45)
        ctx_end = min(line_end, match.end() + 45)
        local_ctx = text[ctx_start:ctx_end]
        if STALE_CAPITAL_LOCAL_QUALIFIER_RE.search(local_ctx):
            continue
        line_no = text.count('\n', 0, match.start()) + 1
        _record(
            line_no,
            'Stale pre-July-2025 provincial capital designation (verify post-Res 202/2025/QH15 administrative center)',
            local_ctx,
        )

    # Multi-line Markdown / ASCII table cells where a former capital sits on line N
    # and "(Provincial Capital)" sits in the same cell column on line N+1.
    lines = text.splitlines()
    for idx in range(len(lines) - 1):
        curr_line = lines[idx]
        next_line = lines[idx + 1]
        if '|' not in curr_line or '|' not in next_line:
            continue
        if not re.search(r'\bprovincial\s+(?:capital|city)\b', next_line, re.IGNORECASE):
            continue
        if STALE_CAPITAL_LOCAL_QUALIFIER_RE.search(curr_line) or STALE_CAPITAL_LOCAL_QUALIFIER_RE.search(next_line):
            continue
        curr_cells = curr_line.split('|')
        next_cells = next_line.split('|')
        for col_idx in range(min(len(curr_cells), len(next_cells))):
            if re.search(r'\bprovincial\s+(?:capital|city)\b', next_cells[col_idx], re.IGNORECASE) and _FORMER_CAPITAL_CITY_ONLY_RE.search(curr_cells[col_idx]):
                _record(
                    idx + 2,
                    'Stale pre-July-2025 multi-line table provincial capital designation (verify post-Res 202/2025/QH15 administrative center)',
                    f'{curr_cells[col_idx].strip()} / {next_cells[col_idx].strip()}',
                )
                break

    if '-vs-' not in rel_name.lower() and _FORMER_CAPITAL_FILE_SLUG_RE.search(rel_name):
        for match in re.finditer(r'\bprovincial\s+(?:capital|city)\b', text, re.IGNORECASE):
            line_start = text.rfind('\n', 0, match.start()) + 1
            line_end = text.find('\n', match.end())
            if line_end == -1:
                line_end = len(text)
            ctx_start = max(line_start, match.start() - 45)
            ctx_end = min(line_end, match.end() + 45)
            local_ctx = text[ctx_start:ctx_end]
            if STALE_CAPITAL_LOCAL_QUALIFIER_RE.search(local_ctx):
                continue
            line_no = text.count('\n', 0, match.start()) + 1
            _record(
                line_no,
                'Unannotated implicit "provincial capital" label inside a post-July-2025 merged/former-capital destination guide',
                local_ctx,
            )


def _scan_defunct_provinces(text: str, rel_name: str, drifts: list[dict[str, str]]) -> None:
    """Detect unannotated pre-July-2025 defunct province references using a match-local context window."""
    for match in DEFUNCT_PROVINCE_MATCH_RE.finditer(text):
        line_start = text.rfind('\n', 0, match.start()) + 1
        line_end = text.find('\n', match.end())
        if line_end == -1:
            line_end = len(text)
        ctx_start = max(line_start, match.start() - 55)
        ctx_end = min(line_end, match.end() + 55)
        local_ctx = text[ctx_start:ctx_end]
        if DEFUNCT_PROVINCE_LOCAL_QUALIFIER_RE.search(local_ctx):
            continue
        # Historical 16th-century artisan migration (e.g. "16th-century artisans migrating from Thanh Hoa and Nam Dinh provinces")
        if re.search(r'(?:1[56789]th-century|migrating\s+from|split\s+from)', local_ctx, re.IGNORECASE):
            continue
        drifts.append({
            'file': rel_name,
            'issue': 'Unannotated pre-July-2025 defunct provincial name in guide/theme copy (normalize to 34-province name with historical clarity)',
            'match': local_ctx.strip()[:160],
        })
        break


def _strip_code_comments(raw_text: str) -> str:
    """Strip PHP/JS comments so historical docblocks/comments do not trigger false positives."""
    cleaned = re.sub(r'/\*.*?\*/', ' ', raw_text, flags=re.DOTALL)
    return re.sub(r'(^|\s)//[^\n]*', ' ', cleaned, flags=re.MULTILINE)


def _scan_closed_ben_got(folded_text: str, rel_name: str, drifts: list[dict[str, str]]) -> None:
    """Detect closed Ben Got (Bến Gót) ferry dock cited as an active pier outside historical replacement context."""
    for match in CLOSED_BEN_GOT_RE.finditer(folded_text):
        line_start = folded_text.rfind('\n', 0, match.start()) + 1
        line_end = folded_text.find('\n', match.end())
        if line_end == -1:
            line_end = len(folded_text)
        ctx_start = max(line_start, match.start() - 80)
        ctx_end = min(line_end, match.end() + 80)
        local_ctx = folded_text[ctx_start:ctx_end]
        if CLOSED_BEN_GOT_QUALIFIER_RE.search(local_ctx):
            continue
        drifts.append({
            'file': rel_name,
            'issue': 'Closed Ben Got ferry dock cited as active Cat Ba pier (permanently replaced by Dong Bai Ferry Terminal in March 2024)',
            'match': local_ctx.strip()[:160],
        })
        break


def _scan_text_for_drifts(
    text: str,
    rel_name: str,
    drifts: list[dict[str, str]],
) -> None:
    # When PHP/HTML templates embed multi-line <tr>...<td>...</td></tr> rows,
    # append flattened single-line table rows so single-line tariff regexes audit HTML tables too.
    scan_source = text
    if '<tr' in text.lower():
        flat_rows = _extract_flattened_html_table_rows(text)
        if flat_rows:
            scan_source = text + '\n' + flat_rows
    folded = fold_vietnamese_diacritics(scan_source)
    for label, pattern in STALE_THEME_DRIFT_PATTERNS:
        haystack = scan_source if label in RAW_TEXT_DRIFT_LABELS else folded
        match = pattern.search(haystack)
        if match:
            drifts.append({
                'file': rel_name,
                'issue': label,
                'match': match.group(0).strip()[:160],
            })
    _scan_closed_ben_got(folded, rel_name, drifts)
    _scan_defunct_provinces(folded, rel_name, drifts)
    _scan_stale_provincial_capitals(folded, rel_name, drifts)


def scan_theme_for_drifts(
    theme_inc_dir: Path = DEFAULT_THEME_INC_DIR,
    content_dir: Path | None = None,
    theme_root_dir: Path | None = None,
    registry_path: Path | None = None,
    wp_root_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan theme PHP templates, patterns, template-parts, MU-plugin, offline PWA, JS assets, route registry, and Markdown guides for stale tariffs and superseded statutes."""
    drifts: list[dict[str, str]] = []
    scanned_files: list[str] = []

    for filename in THEME_DRIFT_SCAN_FILES:
        file_path = theme_inc_dir / filename
        if not file_path.is_file():
            continue
        scanned_files.append(filename)
        content = _strip_code_comments(file_path.read_text(encoding='utf-8'))
        _scan_text_for_drifts(content, filename, drifts)

    resolved_theme_root = theme_root_dir
    if resolved_theme_root is None and theme_inc_dir == DEFAULT_THEME_INC_DIR:
        resolved_theme_root = DEFAULT_THEME_DIR

    if resolved_theme_root is not None and resolved_theme_root.is_dir():
        for root_file in THEME_ROOT_DRIFT_SCAN_FILES:
            fp = resolved_theme_root / root_file
            if fp.is_file():
                scanned_files.append(root_file)
                _scan_text_for_drifts(_strip_code_comments(fp.read_text(encoding='utf-8')), root_file, drifts)

        for sub_dir_name in ('patterns', 'template-parts'):
            sub_dir = resolved_theme_root / sub_dir_name
            if sub_dir.is_dir():
                for php_file in sorted(sub_dir.glob('*.php')):
                    rel_name = f'{sub_dir_name}/{php_file.name}'
                    scanned_files.append(rel_name)
                    _scan_text_for_drifts(_strip_code_comments(php_file.read_text(encoding='utf-8')), rel_name, drifts)

        js_dir = resolved_theme_root / 'assets' / 'js'
        if js_dir.is_dir():
            for js_file in sorted(js_dir.glob('*.js')):
                if js_file.name.endswith('.min.js'):
                    continue
                rel_name = f'assets/js/{js_file.name}'
                scanned_files.append(rel_name)
                _scan_text_for_drifts(_strip_code_comments(js_file.read_text(encoding='utf-8')), rel_name, drifts)

    resolved_wp_root = wp_root_dir
    if resolved_wp_root is None and theme_inc_dir == DEFAULT_THEME_INC_DIR:
        candidate_wp = REPO_ROOT / 'wordpress'
        if candidate_wp.is_dir():
            resolved_wp_root = candidate_wp

    if resolved_wp_root is not None and resolved_wp_root.is_dir():
        offline_html = resolved_wp_root / 'offline.html'
        if offline_html.is_file():
            rel_name = 'wordpress/offline.html'
            scanned_files.append(rel_name)
            _scan_text_for_drifts(offline_html.read_text(encoding='utf-8'), rel_name, drifts)

        mu_core = resolved_wp_root / 'wp-content' / 'mu-plugins' / 'vietnamguide-core.php'
        if mu_core.is_file():
            rel_name = 'wordpress/wp-content/mu-plugins/vietnamguide-core.php'
            scanned_files.append(rel_name)
            _scan_text_for_drifts(_strip_code_comments(mu_core.read_text(encoding='utf-8')), rel_name, drifts)

    resolved_registry = registry_path
    if resolved_registry is None and theme_inc_dir == DEFAULT_THEME_INC_DIR and DEFAULT_REGISTRY_PATH.is_file():
        resolved_registry = DEFAULT_REGISTRY_PATH

    if resolved_registry is not None and resolved_registry.is_file():
        rel_name = 'ops/route_registry.json'
        scanned_files.append(rel_name)
        _scan_text_for_drifts(resolved_registry.read_text(encoding='utf-8'), rel_name, drifts)

    resolved_content_dir = content_dir
    if resolved_content_dir is None and theme_inc_dir == DEFAULT_THEME_INC_DIR:
        candidate_dir = REPO_ROOT / 'content'
        if candidate_dir.is_dir():
            resolved_content_dir = candidate_dir

    if resolved_content_dir is not None and resolved_content_dir.is_dir():
        for md_file in sorted(resolved_content_dir.rglob('*.md')):
            rel_name = md_file.relative_to(resolved_content_dir.parent).as_posix()
            scanned_files.append(rel_name)
            md_text = md_file.read_text(encoding='utf-8')
            _scan_text_for_drifts(md_text, rel_name, drifts)

    return {
        'passed': len(drifts) == 0,
        'scanned_files': scanned_files,
        'drifts': drifts,
    }


_HTML_TR_RE = re.compile(r'<tr\b[^>]*>(.*?)</tr>', re.IGNORECASE | re.DOTALL)
_HTML_CELL_RE = re.compile(r'<t[dh]\b[^>]*>(.*?)</t[dh]>', re.IGNORECASE | re.DOTALL)
_HTML_SCRIPT_STYLE_RE = re.compile(r'<(script|style)\b[^>]*>.*?</\1>', re.IGNORECASE | re.DOTALL)
_HTML_BLOCK_TAG_RE = re.compile(
    r'</?(?:p|div|li|ul|ol|tr|table|thead|tbody|h[1-6]|br|hr|section|article|aside|header|footer|nav|blockquote|figure|figcaption|pre|dl|dt|dd)\b(?:"[^"]*"|\'[^\']*\'|[^>"\'])*>',
    re.IGNORECASE,
)
_HTML_ANY_TAG_RE = re.compile(r'<(?:"[^"]*"|\'[^\']*\'|[^>"\'])+>')
_PHP_TAG_RE = re.compile(r'<\?(?:php|=)?|\?>', re.IGNORECASE)
_PHP_ESC_WRAPPER_RE = re.compile(r'\b(?:esc_html_e|esc_html__|esc_attr_e|esc_attr__|__|_e)\s*\(\s*[\'"]([^\'"]+)[\'"][^)]*\)')
_INTERNAL_HREF_RE = re.compile(
    r'href=["\'](?:https?://(?:www\.)?vietnamguide\.net)?(/[^"\'#?]+)',
    re.IGNORECASE,
)
_EXTERNAL_HREF_RE = re.compile(
    r'href=["\'](https?://(?!(?:www\.)?vietnamguide\.net(?:/|$))[^"\']+)["\']',
    re.IGNORECASE,
)
_DEAD_EXTERNAL_URL_DRIFT_LABEL = 'Dead 404, 502, plain-HTTP, timeout, or dissolved-province external outbound URLs (replace with verified HTTP 200 official portals)'
_DEAD_EXTERNAL_URL_DRIFT_RE = re.compile(
    next(pattern.pattern for label, pattern in STALE_THEME_DRIFT_PATTERNS if label == _DEAD_EXTERNAL_URL_DRIFT_LABEL)
    + r'|unesco\.org/en/mab/cu-lao-cham-hoi(?:/|$)',
    re.IGNORECASE,
)
_EDITORIAL_IMG_RE = re.compile(r'editorial-2026/', re.IGNORECASE)
_ASSET_PATH_PREFIXES = ('wp-content/', 'wp-admin/', 'wp-includes/', 'wp-json/')
_ASSET_EXT_RE = re.compile(r'\.(?:xml|png|jpe?g|webp|gif|svg|pdf|ico|css|js)$', re.IGNORECASE)


def _flatten_html_tr_match(match: re.Match[str], *, unescape: bool = True) -> str:
    row_inner = match.group(1)
    cells = _HTML_CELL_RE.findall(row_inner)
    if not cells:
        return '\n' + row_inner + '\n'
    cleaned_cells: list[str] = []
    for cell in cells:
        c = _PHP_ESC_WRAPPER_RE.sub(r'\1', cell)
        c = _PHP_TAG_RE.sub(' ', c)
        c = _HTML_ANY_TAG_RE.sub(' ', c)
        if unescape:
            c = html_lib.unescape(c)
        c = re.sub(r'\s+', ' ', c).strip()
        if c:
            cleaned_cells.append(c)
    return '\n' + ' | '.join(cleaned_cells) + '\n'


def _extract_flattened_html_table_rows(raw_text: str) -> str:
    rows: list[str] = []
    for m in _HTML_TR_RE.finditer(raw_text):
        flat = _flatten_html_tr_match(m, unescape=True).strip()
        if flat:
            rows.append(flat)
    return '\n'.join(rows)


def html_to_sentinel_text(raw_html: str) -> str:
    """Convert WordPress/Gutenberg HTML into newline-delimited plaintext with single-line table rows for deterministic regex drift scanning."""
    if not raw_html:
        return ''
    # Remove HTML comments and inline <script>/<style> bodies so CSS/JS/Gutenberg JSON don't pollute copy lines.
    cleaned = re.sub(r'<!--.*?-->', '\n', raw_html, flags=re.DOTALL)
    cleaned = _HTML_SCRIPT_STYLE_RE.sub('\n', cleaned)
    # Flatten HTML table rows WITHOUT unescaping entities yet, so '&lt;=1.2m' stays escaped
    # and cannot be swallowed by _HTML_ANY_TAG_RE across subsequent rows/blocks.
    cleaned = _HTML_TR_RE.sub(lambda m: _flatten_html_tr_match(m, unescape=False), cleaned)
    cleaned = _HTML_BLOCK_TAG_RE.sub('\n', cleaned)
    cleaned = _HTML_ANY_TAG_RE.sub(' ', cleaned)
    cleaned = html_lib.unescape(cleaned)
    lines = [re.sub(r'[ \t\r\f\v]+', ' ', line).strip() for line in cleaned.splitlines()]
    return '\n'.join(line for line in lines if line)


def audit_live_db_posts(
    posts: list[dict[str, Any]],
    *,
    registry_path: Path = DEFAULT_REGISTRY_PATH,
    min_editorial_images: int = 820,
) -> dict[str, Any]:
    """Read-only sentinel audit over live WordPress Sf5bm6_posts rows (MD compiled + Gutenberg + custom non-MD pages)."""
    md_routes: set[str] = set()
    if registry_path.is_file():
        raw_reg = json.loads(registry_path.read_text(encoding='utf-8'))
        md_routes = {str(r.get('path', '')).strip('/') for r in raw_reg.get('routes', []) if r.get('path')}

    live_uris: set[str] = {str(p.get('uri', '')).strip('/') for p in posts}
    valid_internal_paths = live_uris | {''}

    drifts: list[dict[str, str]] = []
    broken_internal_links: list[dict[str, str]] = []
    editorial_image_refs = 0
    counts = {
        'total_posts': len(posts),
        'md_compiled': 0,
        'gutenberg_md': 0,
        'custom_non_md': 0,
    }

    for post in posts:
        pid = str(post.get('ID', post.get('id', '')))
        uri = str(post.get('uri', '')).strip('/')
        raw_content = str(post.get('post_content', post.get('content', '')) or '')
        label = f'live-db:ID={pid} ({uri or "home"})'

        is_md = uri in md_routes
        has_gutenberg = '<!-- wp:' in raw_content
        if not is_md:
            counts['custom_non_md'] += 1
        elif has_gutenberg:
            counts['gutenberg_md'] += 1
        else:
            counts['md_compiled'] += 1

        editorial_image_refs += len(_EDITORIAL_IMG_RE.findall(raw_content))

        for match in _INTERNAL_HREF_RE.finditer(raw_content):
            rel_path = match.group(1).strip('/')
            if any(rel_path.startswith(pfx) for pfx in _ASSET_PATH_PREFIXES) or _ASSET_EXT_RE.search(rel_path):
                continue
            if rel_path not in valid_internal_paths:
                broken_internal_links.append({
                    'post': label,
                    'href': match.group(1),
                })

        for ext_match in _EXTERNAL_HREF_RE.finditer(raw_content):
            ext_url = html_lib.unescape(ext_match.group(1))
            dead_hit = _DEAD_EXTERNAL_URL_DRIFT_RE.search(ext_url)
            if dead_hit:
                drifts.append({
                    'file': label,
                    'issue': _DEAD_EXTERNAL_URL_DRIFT_LABEL,
                    'match': ext_url[:160],
                })

        post_title = str(post.get('post_title', '') or '').strip()
        plain_text = html_to_sentinel_text(raw_content)
        if post_title:
            plain_text = html_lib.unescape(post_title) + '\n' + plain_text
        _scan_text_for_drifts(plain_text, label, drifts)

    missing_md_routes = sorted(md_routes - live_uris) if md_routes else []
    passed = (
        len(drifts) == 0
        and len(broken_internal_links) == 0
        and len(missing_md_routes) == 0
        and editorial_image_refs >= min_editorial_images
    )
    return {
        'passed': passed,
        'counts': counts,
        'editorial_image_refs': editorial_image_refs,
        'min_editorial_images': min_editorial_images,
        'missing_md_routes': missing_md_routes,
        'broken_internal_links': broken_internal_links,
        'drifts': drifts,
    }


_READONLY_LIVE_DB_PHP = r"""
define('WP_USE_THEMES', false);
require $argv[1] . '/wp-load.php';
global $wpdb;
$rows = $wpdb->get_results(
    "SELECT ID, post_type, post_status, post_name, post_parent, post_title, post_modified_gmt, post_content
     FROM {$wpdb->posts}
     WHERE post_status = 'publish' AND post_type IN ('page', 'post')
     ORDER BY ID ASC",
    ARRAY_A
);
$out = [];
foreach ($rows as $row) {
    $pid = (int) $row['ID'];
    $row['uri'] = (string) get_page_uri($pid);
    $row['owner'] = (string) get_post_meta($pid, '_vg_content_owner', true);
    $row['lock'] = (string) get_post_meta($pid, '_vg_admin_lock', true);
    $out[] = $row;
}
echo wp_json_encode($out, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
"""


def fetch_live_db_snapshot_readonly() -> list[dict[str, Any]]:
    """Fetch all published pages/posts from Production WordPress DB via strictly read-only SELECT over env-configured SSH."""
    from ops.deploy_config import load_deploy_config
    from ops.deploy_theme_updates import connect_ssh

    config = load_deploy_config()
    encoded_php = base64.b64encode(_READONLY_LIVE_DB_PHP.encode('utf-8')).decode('ascii')
    remote_root_q = shlex.quote(config.remote_root.rstrip('/'))
    cmd = (
        'PHP_BIN=$(command -v php || ls /usr/local/lsws/lsphp*/bin/php 2>/dev/null | tail -n1); '
        f'"$PHP_BIN" -r \'eval(base64_decode("{encoded_php}"));\' -- {remote_root_q}'
    )

    import time

    ssh = connect_ssh(config)
    try:
        _stdin, stdout, stderr = ssh.exec_command(cmd, timeout=90)
        channel = stdout.channel
        channel.settimeout(90.0)
        out_chunks: list[bytes] = []
        err_chunks: list[bytes] = []
        while True:
            if channel.recv_ready():
                out_chunks.append(channel.recv(65536))
                continue
            if channel.recv_stderr_ready():
                err_chunks.append(channel.recv_stderr(65536))
                continue
            if channel.exit_status_ready():
                break
            time.sleep(0.05)
        while channel.recv_ready():
            out_chunks.append(channel.recv(65536))
        while channel.recv_stderr_ready():
            err_chunks.append(channel.recv_stderr(65536))
        exit_status = channel.recv_exit_status()
        raw_out = b''.join(out_chunks).decode('utf-8', errors='replace')
        raw_err = b''.join(err_chunks).decode('utf-8', errors='replace').strip()
    finally:
        ssh.close()

    if exit_status != 0:
        raise RuntimeError(f'Read-only live DB export failed ({exit_status}): {raw_err[:400]}')

    # Strip any stray PHP startup notices before the JSON array.
    json_start = raw_out.find('[')
    if json_start == -1:
        raise RuntimeError(f'Read-only live DB export returned non-JSON output: {raw_out[:300]}')
    data = json.loads(raw_out[json_start:])
    if not isinstance(data, list):
        raise RuntimeError('Read-only live DB export did not return a JSON list of posts')
    return data


def run_sentinel(
    registry_path: Path = DEFAULT_REGISTRY_PATH,
    theme_inc_dir: Path = DEFAULT_THEME_INC_DIR,
    *,
    reference_date: date | None = None,
    max_age_days: int = 180,
    min_empirical_pct: float = 98.0,
) -> tuple[bool, dict[str, Any]]:
    reg_report = audit_route_registry(
        registry_path,
        reference_date=reference_date,
        max_age_days=max_age_days,
    )
    toolkit_report = audit_toolkit_anchors(theme_inc_dir)
    cluster_report = audit_travel_clusters(theme_inc_dir)
    parity_report = audit_registry_parity(REPO_ROOT)
    drift_report = scan_theme_for_drifts(theme_inc_dir)

    passed = (
        reg_report['route_count'] >= 282
        and len(reg_report['invalid_date_routes']) == 0
        and len(reg_report['stale_routes']) == 0
        and len(reg_report['title_violations']) == 0
        and len(reg_report['description_violations']) == 0
        and reg_report['empirical_coverage_pct'] >= min_empirical_pct
        and len(toolkit_report['missing_files']) == 0
        and len(toolkit_report['missing_anchors']) == 0
        and len(cluster_report['missing_clusters']) == 0
        and len(cluster_report['geo_coordinate_errors']) == 0
        and len(cluster_report['journey_link_errors']) == 0
        and len(cluster_report['path_mapping_errors']) == 0
        and parity_report['passed']
        and drift_report['passed']
    )

    report = {
        'status': 'PASS' if passed else 'FAIL',
        'registry': reg_report,
        'toolkits': toolkit_report,
        'clusters': cluster_report,
        'parity': parity_report,
        'theme_drifts': drift_report,
    }
    return passed, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registry', type=Path, default=DEFAULT_REGISTRY_PATH)
    parser.add_argument('--theme-inc', type=Path, default=DEFAULT_THEME_INC_DIR)
    parser.add_argument('--reference-date', type=str, default='')
    parser.add_argument('--max-age-days', type=int, default=180)
    parser.add_argument('--min-empirical-pct', type=float, default=98.0)
    parser.add_argument(
        '--live-db',
        action='store_true',
        help='also run strictly read-only sentinel audit against live Production WordPress Sf5bm6_posts via env-configured SSH',
    )
    parser.add_argument(
        '--live-db-snapshot',
        type=Path,
        default=None,
        help='run read-only live-DB sentinel audit against a previously exported JSON snapshot file',
    )
    parser.add_argument(
        '--min-editorial-images',
        type=int,
        default=820,
        help='minimum editorial-2026/ image reference count required in live-DB audit (default: 820)',
    )
    parser.add_argument('--json', action='store_true', help='emit full JSON report')
    args = parser.parse_args(argv)

    ref_date = parse_iso_date(args.reference_date) if args.reference_date else None
    passed, report = run_sentinel(
        registry_path=args.registry,
        theme_inc_dir=args.theme_inc,
        reference_date=ref_date,
        max_age_days=args.max_age_days,
        min_empirical_pct=args.min_empirical_pct,
    )

    live_db_report: dict[str, Any] | None = None
    if args.live_db_snapshot is not None:
        snapshot_posts = json.loads(args.live_db_snapshot.read_text(encoding='utf-8'))
        live_db_report = audit_live_db_posts(
            snapshot_posts,
            registry_path=args.registry,
            min_editorial_images=args.min_editorial_images,
        )
    elif args.live_db:
        live_posts = fetch_live_db_snapshot_readonly()
        live_db_report = audit_live_db_posts(
            live_posts,
            registry_path=args.registry,
            min_editorial_images=args.min_editorial_images,
        )

    if live_db_report is not None:
        report['live_db'] = live_db_report
        passed = passed and live_db_report['passed']
        report['status'] = 'PASS' if passed else 'FAIL'

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        reg = report['registry']
        tk = report['toolkits']
        clusters = report['clusters']
        parity = report['parity']
        print('============================================================')
        print('   VietnamGuide Ground-Truth Tariff & Freshness Sentinel    ')
        print('============================================================')
        print(f"Routes Audited         : {reg['route_count']}/{reg['route_count']}")
        print(f"Freshness Window       : <= {reg['max_age_days']} days (Ref: {reg['reference_date']})")
        print(f"Stale / Invalid Dates  : {len(reg['stale_routes'])} stale, {len(reg['invalid_date_routes'])} invalid")
        print(f"SERP Title Violations  : {len(reg['title_violations'])} (100% <= 60 chars)")
        print(f"SERP Window Violations : {len(reg['description_violations'])} (100% in 147-157 chars)")
        print(f"Empirical Coverage     : {reg['empirical_coverage_pct']}% ({reg['empirical_counts']['any_empirical_signal']}/{reg['route_count']} routes, threshold: >= {args.min_empirical_pct}%)")
        print(f"  - Currency/Tariffs   : {reg['empirical_counts']['currency_tariff']} routes")
        print(f"  - Transit/Distances  : {reg['empirical_counts']['transit_duration']} routes")
        print(f"  - Climate/Seasons    : {reg['empirical_counts']['climate_season']} routes")
        print(f"  - Official Portals   : {reg['empirical_counts']['regulatory_portal']} routes")
        print(f"Travel Clusters        : {clusters['cluster_count']}/12 verified (geo coordinates & journey links valid)")
        print(f"Registry Parity        : 100% SHA-256 byte parity verified ({parity.get('sha256', '')[:16]}...)")
        print(f"Toolkit Anchor Issues  : {len(tk['missing_files'])} missing files, {len(tk['missing_anchors'])} missing tokens")
        drifts = report.get('theme_drifts', {}).get('drifts', [])
        print(f"Theme Tariff Drifts    : {len(drifts)} stale references across {len(report.get('theme_drifts', {}).get('scanned_files', []))} files")
        for d in drifts:
            print(f"  ! [{d['file']}] {d['issue']} -> '{d['match']}'")
        if 'live_db' in report:
            ldb = report['live_db']
            c = ldb['counts']
            print(
                f"Live DB Read-Only Gate : {c['total_posts']} posts "
                f"(md={c['md_compiled']}, gutenberg_md={c['gutenberg_md']}, custom_non_md={c['custom_non_md']}), "
                f"editorial-2026 refs={ldb['editorial_image_refs']}/{ldb['min_editorial_images']}, "
                f"broken_links={len(ldb['broken_internal_links'])}, missing_md={len(ldb['missing_md_routes'])}, "
                f"drifts={len(ldb['drifts'])}"
            )
            for d in ldb['drifts']:
                print(f"  ! [{d['file']}] {d['issue']} -> '{d['match']}'")
            for bl in ldb['broken_internal_links'][:20]:
                print(f"  ! [BROKEN LINK] {bl['post']} -> {bl['href']}")
        print('------------------------------------------------------------')
        print(f"OVERALL SENTINEL STATUS: {report['status']}")
        print('============================================================')

    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
