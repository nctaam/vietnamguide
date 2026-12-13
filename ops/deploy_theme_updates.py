# -*- coding: utf-8 -*-
"""
VietnamGuide Production SFTP Deployer
Deploys updated theme widgets and CSS to VPS with SHA-256 parity verification and cache purge.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import io
import os
from pathlib import Path
import posixpath
import shlex
import sys
import tarfile
import uuid

try:
    from deploy_config import DeployConfig, load_deploy_config
except ImportError:  # pragma: no cover - supports package imports from repository root
    from ops.deploy_config import DeployConfig, load_deploy_config

REPO_ROOT = Path(__file__).resolve().parents[1]

DEPLOY_FILES = [
    ('wordpress/wp-content/themes/vietnamguide-premium/header.php',
     'wp-content/themes/vietnamguide-premium/header.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/footer.php',
     'wp-content/themes/vietnamguide-premium/footer.php'),
    ('wordpress/ads.txt',
     'ads.txt'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-seo.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-seo.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/seo-media.php',
     'wp-content/themes/vietnamguide-premium/inc/seo-media.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/seo-clusters.php',
     'wp-content/themes/vietnamguide-premium/inc/seo-clusters.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/seo-schema.php',
     'wp-content/themes/vietnamguide-premium/inc/seo-schema.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/seo-runtime.php',
     'wp-content/themes/vietnamguide-premium/inc/seo-runtime.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/search.php',
     'wp-content/themes/vietnamguide-premium/search.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/searchform.php',
     'wp-content/themes/vietnamguide-premium/searchform.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/front-page.php',
     'wp-content/themes/vietnamguide-premium/front-page.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/404.php',
     'wp-content/themes/vietnamguide-premium/404.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/homepage.css',
     'wp-content/themes/vietnamguide-premium/assets/css/homepage.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/subpages.css',
     'wp-content/themes/vietnamguide-premium/assets/css/subpages.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/search-404.css',
     'wp-content/themes/vietnamguide-premium/assets/css/search-404.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/toolkit-core.css',
     'wp-content/themes/vietnamguide-premium/assets/css/toolkit-core.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/toolkit-itinerary-finder.css',
     'wp-content/themes/vietnamguide-premium/assets/css/toolkit-itinerary-finder.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/toolkit-cost-calculator.css',
     'wp-content/themes/vietnamguide-premium/assets/css/toolkit-cost-calculator.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/toolkit-route-budget.css',
     'wp-content/themes/vietnamguide-premium/assets/css/toolkit-route-budget.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/toolkit-season-matrix.css',
     'wp-content/themes/vietnamguide-premium/assets/css/toolkit-season-matrix.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/toolkit-visa-checker.css',
     'wp-content/themes/vietnamguide-premium/assets/css/toolkit-visa-checker.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/toolkit-airport-navigator.css',
     'wp-content/themes/vietnamguide-premium/assets/css/toolkit-airport-navigator.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/toolkit-packing-checklist.css',
     'wp-content/themes/vietnamguide-premium/assets/css/toolkit-packing-checklist.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/site.webmanifest',
     'wp-content/themes/vietnamguide-premium/site.webmanifest'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/vg-icon.svg',
     'wp-content/themes/vietnamguide-premium/assets/images/vg-icon.svg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/vg-icon-192.png',
     'wp-content/themes/vietnamguide-premium/assets/images/vg-icon-192.png'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/vg-icon-512.png',
     'wp-content/themes/vietnamguide-premium/assets/images/vg-icon-512.png'),
    ('wordpress/sw.js',
     'sw.js'),
    ('wordpress/offline.html',
     'offline.html'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/homepage.js',
     'wp-content/themes/vietnamguide-premium/assets/js/homepage.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/index.php',
     'wp-content/themes/vietnamguide-premium/index.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/template-parts/content-page.php',
     'wp-content/themes/vietnamguide-premium/template-parts/content-page.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/template-parts/guide-page.php',
     'wp-content/themes/vietnamguide-premium/template-parts/guide-page.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/functions.php',
     'wp-content/themes/vietnamguide-premium/functions.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-packing-checklist.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-packing-checklist.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-cost-calculator.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-cost-calculator.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-visa-checker.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-visa-checker.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-season-matrix.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-season-matrix.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-airport-navigator.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-airport-navigator.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-itinerary-finder.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-itinerary-finder.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-aio.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-aio.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-routing.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-routing.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-route-registry.json',
     'wp-content/themes/vietnamguide-premium/inc/guide-route-registry.json'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-rollout.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-rollout.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-analytics.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-analytics.php'),
    ('wordpress/.htaccess',
     '.htaccess'),
    ('wordpress/BingSiteAuth.xml',
     'BingSiteAuth.xml'),
    ('wordpress/852ef594b29d4da5a639612da3430b0f.txt',
     '852ef594b29d4da5a639612da3430b0f.txt'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/guide-experience.js',
     'wp-content/themes/vietnamguide-premium/assets/js/guide-experience.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/guide-experience.css',
     'wp-content/themes/vietnamguide-premium/assets/css/guide-experience.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/guide-patterns.css',
     'wp-content/themes/vietnamguide-premium/assets/css/guide-patterns.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/css/guide-interactive.css',
     'wp-content/themes/vietnamguide-premium/assets/css/guide-interactive.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/guide-interactive.js',
     'wp-content/themes/vietnamguide-premium/assets/js/guide-interactive.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/toolkit-core.js',
     'wp-content/themes/vietnamguide-premium/assets/js/toolkit-core.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/toolkit-itinerary-finder.js',
     'wp-content/themes/vietnamguide-premium/assets/js/toolkit-itinerary-finder.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/toolkit-cost-calculator.js',
     'wp-content/themes/vietnamguide-premium/assets/js/toolkit-cost-calculator.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/toolkit-route-budget.js',
     'wp-content/themes/vietnamguide-premium/assets/js/toolkit-route-budget.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/toolkit-season-matrix.js',
     'wp-content/themes/vietnamguide-premium/assets/js/toolkit-season-matrix.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/toolkit-visa-checker.js',
     'wp-content/themes/vietnamguide-premium/assets/js/toolkit-visa-checker.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/toolkit-airport-navigator.js',
     'wp-content/themes/vietnamguide-premium/assets/js/toolkit-airport-navigator.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/js/toolkit-packing-checklist.js',
     'wp-content/themes/vietnamguide-premium/assets/js/toolkit-packing-checklist.js'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/image-dimensions.php',
     'wp-content/themes/vietnamguide-premium/inc/image-dimensions.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/page.php',
     'wp-content/themes/vietnamguide-premium/page.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/style.css',
     'wp-content/themes/vietnamguide-premium/style.css'),
    ('wordpress/wp-content/themes/vietnamguide-premium/theme.json',
     'wp-content/themes/vietnamguide-premium/theme.json'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/homepage-data.php',
     'wp-content/themes/vietnamguide-premium/inc/homepage-data.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-content.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-content.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-context.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-context.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-interactive-map.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-interactive-map.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/inc/guide-photo-dispatch.php',
     'wp-content/themes/vietnamguide-premium/inc/guide-photo-dispatch.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/at-a-glance.php',
     'wp-content/themes/vietnamguide-premium/patterns/at-a-glance.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/decision-guides.php',
     'wp-content/themes/vietnamguide-premium/patterns/decision-guides.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/decision-table.php',
     'wp-content/themes/vietnamguide-premium/patterns/decision-table.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/editorial-itineraries.php',
     'wp-content/themes/vietnamguide-premium/patterns/editorial-itineraries.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/hero-editorial.php',
     'wp-content/themes/vietnamguide-premium/patterns/hero-editorial.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/itinerary-timeline.php',
     'wp-content/themes/vietnamguide-premium/patterns/itinerary-timeline.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/newsletter-capture.php',
     'wp-content/themes/vietnamguide-premium/patterns/newsletter-capture.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/planning-paths.php',
     'wp-content/themes/vietnamguide-premium/patterns/planning-paths.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/practical-essentials.php',
     'wp-content/themes/vietnamguide-premium/patterns/practical-essentials.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/quick-verdict.php',
     'wp-content/themes/vietnamguide-premium/patterns/quick-verdict.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/recommendation-row.php',
     'wp-content/themes/vietnamguide-premium/patterns/recommendation-row.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/route-selector.php',
     'wp-content/themes/vietnamguide-premium/patterns/route-selector.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/patterns/source-block.php',
     'wp-content/themes/vietnamguide-premium/patterns/source-block.php'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/ha-long-bay-vietnam-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/ha-long-bay-vietnam-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-hero.webp',
     'wp-content/themes/vietnamguide-premium/assets/images/home-hero.webp'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/home-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-hero-960.webp',
     'wp-content/themes/vietnamguide-premium/assets/images/home-hero-960.webp'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-hero-960.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/home-hero-960.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-hero-640.webp',
     'wp-content/themes/vietnamguide-premium/assets/images/home-hero-640.webp'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-hero-640.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/home-hero-640.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-editorial.webp',
     'wp-content/themes/vietnamguide-premium/assets/images/home-editorial.webp'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-editorial.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/home-editorial.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-editorial-720.webp',
     'wp-content/themes/vietnamguide-premium/assets/images/home-editorial-720.webp'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/home-editorial-720.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/home-editorial-720.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/sapa-rice-terraces-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/sapa-rice-terraces-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/da-lat-xuan-huong-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/da-lat-xuan-huong-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/ninh-binh-mua-cave-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/ninh-binh-mua-cave-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/mekong-delta-phong-dien-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/mekong-delta-phong-dien-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/phong-nha-son-river-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/phong-nha-son-river-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/cao-bang-tu-san-canyon-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/cao-bang-tu-san-canyon-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/phu-quoc-kem-beach-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/phu-quoc-kem-beach-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/hanoi-hoan-kiem-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/hanoi-hoan-kiem-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/hue-imperial-citadel-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/hue-imperial-citadel-hero.jpg'),
    ('wordpress/wp-content/themes/vietnamguide-premium/assets/images/saigon-city-hall-hero.jpg',
     'wp-content/themes/vietnamguide-premium/assets/images/saigon-city-hall-hero.jpg'),
    ('wordpress/wp-content/mu-plugins/vietnamguide-core.php',
     'wp-content/mu-plugins/vietnamguide-core.php'),
]


def get_content_deploy_files(repo_root: Path | None = None) -> list[tuple[str, str]]:
    """Return (local_relative, remote_relative) pairs for all Markdown guides under content/."""
    root = repo_root or REPO_ROOT
    content_dir = root / 'content'
    if not content_dir.is_dir():
        return []
    pairs: list[tuple[str, str]] = []
    for md_path in sorted(content_dir.rglob('*.md')):
        if not md_path.is_file():
            continue
        rel = md_path.relative_to(root).as_posix()
        remote_rel = f"wp-content/{rel}"
        pairs.append((rel, remote_rel))
    return pairs


def get_sha256(filepath: Path) -> str:
    return hashlib.sha256(filepath.read_bytes()).hexdigest().lower()


def get_remote_path(config: DeployConfig, remote_relative: str) -> str:
    root = config.remote_root.rstrip('/')
    candidate = posixpath.normpath(posixpath.join(root, remote_relative))
    if candidate != root and not candidate.startswith(root + '/'):
        raise ValueError(f"remote path escapes configured root: {remote_relative}")
    return candidate


def get_deploy_manifest(include_content: bool = False) -> list[tuple[str, str]]:
    manifest = list(DEPLOY_FILES)
    if include_content:
        manifest.extend(get_content_deploy_files())
    return manifest


def validate_local_files(*, include_content: bool = False) -> list[tuple[str, Path]]:
    files = []
    manifest = get_deploy_manifest(include_content=include_content)
    for local_relative, _remote_relative in manifest:
        local_path = REPO_ROOT / local_relative.replace('/', os.sep)
        if not local_path.is_file():
            raise FileNotFoundError(f"deploy source file not found: {local_relative}")
        files.append((local_relative, local_path))
    return files


def connect_ssh(config: DeployConfig):
    import paramiko

    key_path = Path(config.key_path)
    known_hosts = Path(config.known_hosts)
    if not key_path.is_file():
        raise FileNotFoundError(f"deploy key not found: {key_path}")
    if not known_hosts.is_file():
        raise FileNotFoundError(f"known_hosts file not found: {known_hosts}")

    client = paramiko.SSHClient()
    client.load_host_keys(str(known_hosts))
    client.set_missing_host_key_policy(paramiko.RejectPolicy())
    client.connect(
        config.host,
        port=config.port,
        username=config.user,
        key_filename=str(key_path),
        timeout=15,
        look_for_keys=False,
        allow_agent=False,
    )
    return client


MAX_SINGLE_SSH_COMMAND_BYTES = 64000
SSH_COMMAND_CHUNK_BYTES = 32000


def _build_chunked_commands(
    init_prefix: list[str],
    chunk_prefix: list[str],
    units: list[str],
    suffix: list[str] | None = None,
) -> list[str]:
    """Pack shell command units into chunks safely below Linux MAX_ARG_STRLEN (128 KiB)."""
    tail = list(suffix or ())
    single = '; '.join([*init_prefix, *units, *tail])
    if len(single.encode('utf-8')) <= MAX_SINGLE_SSH_COMMAND_BYTES:
        return [single]

    batched: list[str] = []
    current_prefix = list(init_prefix)
    current_units: list[str] = []
    base_len = len('; '.join([*current_prefix, *tail]).encode('utf-8')) + 4
    current_len = base_len

    for unit in units:
        unit_len = len(unit.encode('utf-8')) + 2
        if current_units and (current_len + unit_len) > SSH_COMMAND_CHUNK_BYTES:
            batched.append('; '.join([*current_prefix, *current_units, *tail]))
            current_prefix = list(chunk_prefix)
            current_units = []
            base_len = len('; '.join([*current_prefix, *tail]).encode('utf-8')) + 4
            current_len = base_len
        current_units.append(unit)
        current_len += unit_len

    if current_units or not batched:
        batched.append('; '.join([*current_prefix, *current_units, *tail]))
    return batched


def _exec_remote_command(ssh, command: str) -> tuple[int, str]:
    """Execute a single remote SSH command and return (exit_status, stderr_text)."""
    _stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = (
        stdout.channel.recv_exit_status()
        if hasattr(stdout, 'channel') and hasattr(stdout.channel, 'recv_exit_status')
        else 0
    )
    raw_err = stderr.read() if (exit_status != 0 and hasattr(stderr, 'read')) else b''
    if hasattr(stdout, 'channel') and hasattr(stdout.channel, 'close'):
        stdout.channel.close()
    error = raw_err.decode('utf-8', errors='replace').strip() if isinstance(raw_err, bytes) else str(raw_err).strip()
    return exit_status, error


def backup_remote_files(ssh, config: DeployConfig, *, include_content: bool = False) -> str:
    """Create a timestamped, per-file rollback copy before uploading anything."""

    backup_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:12]
    backup_root = posixpath.join(config.remote_root, 'wp-content', '.vietnamguide-deployment-backups')
    backup_dir = posixpath.join(backup_root, backup_id)
    manifest_path = posixpath.join(backup_dir, 'backup-manifest.tsv')
    init_prefix = [
        'set -eu',
        f'mkdir -p -- {shlex.quote(backup_dir)}',
        f'chmod 700 -- {shlex.quote(backup_root)}',
        f': > {shlex.quote(manifest_path)}',
    ]

    units: list[str] = []
    for _local_relative, remote_relative in get_deploy_manifest(include_content=include_content):
        source = get_remote_path(config, remote_relative)
        destination = posixpath.join(backup_dir, remote_relative)
        destination_parent = posixpath.dirname(destination)
        source_q = shlex.quote(source)
        destination_q = shlex.quote(destination)
        units.append(
            f'mkdir -p -- {shlex.quote(destination_parent)}; '
            f'if [ -f {source_q} ]; then '
            f'cp -p -- {source_q} {destination_q}; '
            f'printf "%s\\t%s\\n" PRESENT {shlex.quote(remote_relative)} >> {shlex.quote(manifest_path)}; '
            f'sha256sum -- {source_q} >> {shlex.quote(manifest_path)}; '
            f'else printf "%s\\t%s\\n" MISSING {shlex.quote(remote_relative)} >> {shlex.quote(manifest_path)}; fi'
        )

    for cmd in _build_chunked_commands(init_prefix, ['set -eu'], units):
        exit_status, error = _exec_remote_command(ssh, cmd)
        if exit_status != 0:
            raise RuntimeError(f'remote backup failed ({exit_status}): {error}')
    return backup_dir


def restore_remote_backup(ssh, config: DeployConfig, backup_dir: str, *, include_content: bool = False) -> None:
    """Restore remote files from backup manifest in case of deployment failure."""
    manifest_path = posixpath.join(backup_dir, 'backup-manifest.tsv')
    prefix = [
        'set -eu',
        f'test -f {shlex.quote(manifest_path)}',
    ]

    units: list[str] = []
    for _local_relative, remote_relative in get_deploy_manifest(include_content=include_content):
        target = get_remote_path(config, remote_relative)
        backup_file = posixpath.join(backup_dir, remote_relative)
        target_q = shlex.quote(target)
        backup_q = shlex.quote(backup_file)
        # If backup exists, restore it. If it was missing prior to deployment, delete newly created file.
        units.append(
            f'if [ -f {backup_q} ]; then '
            f'mkdir -p -- {shlex.quote(posixpath.dirname(target))}; '
            f'cp -pf -- {backup_q} {target_q}; '
            f'else rm -f -- {target_q}; fi'
        )

    for cmd in _build_chunked_commands(prefix, prefix, units, suffix=['set +e']):
        exit_status, error = _exec_remote_command(ssh, cmd)
        if exit_status != 0:
            raise RuntimeError(f'rollback restoration failed ({exit_status}): {error}')


def purge_cache(ssh, config: DeployConfig) -> None:
    vhost_root = posixpath.dirname(config.remote_root.rstrip('/'))
    cache_paths = [
        posixpath.join(config.remote_root, 'wp-content/litespeed/cssjs'),
        posixpath.join(config.remote_root, 'wp-content/litespeed/htmlc'),
        posixpath.join(config.remote_root, 'wp-content/cache/litespeed'),
        posixpath.join(config.remote_root, 'wp-content/uploads/rank-math'),
        posixpath.join(vhost_root, 'luucache'),
    ]
    quoted_paths = [shlex.quote(path) + '/*' for path in cache_paths]
    wp_load_q = shlex.quote(posixpath.join(config.remote_root, 'wp-load.php'))
    command = (
        'set -eu; rm -rf -- '
        + ' '.join(quoted_paths)
        + f'; php -r "if (file_exists({wp_load_q})) {{ define(\'WP_USE_THEMES\', false); require {wp_load_q}; do_action(\'litespeed_purge_all\'); }}" >/dev/null 2>&1 || true'
        + '; killall -9 lsphp >/dev/null 2>&1 || true'
        + '; /usr/local/lsws/bin/lswsctrl reload >/dev/null 2>&1 || true'
    )
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    error = stderr.read().decode('utf-8', errors='replace').strip() if exit_status != 0 else ''
    if hasattr(stdout, 'channel') and hasattr(stdout.channel, 'close'):
        stdout.channel.close()
    if exit_status != 0:
        raise RuntimeError(f'cache purge failed ({exit_status}): {error}')


def prune_remote_backups(ssh, config: DeployConfig, max_backups: int = 10) -> None:
    if max_backups < 1:
        raise ValueError('max_backups must be at least 1')
    backup_root = posixpath.join(config.remote_root, 'wp-content/.vietnamguide-deployment-backups')
    backup_root_q = shlex.quote(backup_root)
    command = (
        f'set -eu; if [ -d {backup_root_q} ]; then '
        f'ls -1dt -- {backup_root_q}/20* 2>/dev/null | tail -n +{max_backups + 1} | xargs -r rm -rf --; '
        f'fi'
    )
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    error = stderr.read().decode('utf-8', errors='replace').strip() if exit_status != 0 else ''
    if hasattr(stdout, 'channel') and hasattr(stdout.channel, 'close'):
        stdout.channel.close()
    if exit_status != 0:
        raise RuntimeError(f'backup pruning failed ({exit_status}): {error}')


def stage_and_promote_file(
    ssh,
    sftp,
    local_path: Path,
    remote_path: str,
    temp_path: str | None = None,
) -> tuple[bool, str, str]:
    """Upload a file to a remote temporary path, verify SHA-256, and promote atomically.

    Returns:
        (success, expected_hash, remote_hash)
    """
    local_bytes = local_path.read_bytes()
    if len(local_bytes) == 0:
        raise ValueError(f'pre-flight check failed: invalid or empty file {local_path}')
    expected_hash = hashlib.sha256(local_bytes).hexdigest().lower()

    if temp_path is None:
        temp_path = f"{remote_path}.tmp.{uuid.uuid4().hex[:8]}"

    promoted = False
    try:
        sftp.put(str(local_path), temp_path)

        check_command = f"sha256sum -- {shlex.quote(temp_path)}"
        _stdin, stdout, _stderr = ssh.exec_command(check_command)
        raw = stdout.read() if hasattr(stdout, 'read') else b''
        if hasattr(stdout, 'channel') and hasattr(stdout.channel, 'recv_exit_status'):
            stdout.channel.recv_exit_status()
        if hasattr(stdout, 'channel') and hasattr(stdout.channel, 'close'):
            stdout.channel.close()
        remote_out = raw.decode('utf-8', errors='replace').strip() if isinstance(raw, bytes) else str(raw).strip()
        remote_hash = remote_out.split()[0].lower() if remote_out else ''

        if remote_hash == expected_hash:
            promote_command = f"mv -f -- {shlex.quote(temp_path)} {shlex.quote(remote_path)}"
            _stdin, p_stdout, p_stderr = ssh.exec_command(promote_command)
            exit_status = (
                p_stdout.channel.recv_exit_status()
                if hasattr(p_stdout, 'channel') and hasattr(p_stdout.channel, 'recv_exit_status')
                else 0
            )
            raw_err = p_stderr.read() if hasattr(p_stderr, 'read') else b''
            if hasattr(p_stdout, 'channel') and hasattr(p_stdout.channel, 'close'):
                p_stdout.channel.close()
            if exit_status != 0:
                err = raw_err.decode('utf-8', errors='replace').strip() if isinstance(raw_err, bytes) else str(raw_err).strip()
                raise RuntimeError(f"atomic promotion failed ({exit_status}) for {remote_path}: {err}")
            promoted = True
            return True, expected_hash, remote_hash
        return False, expected_hash, remote_hash
    finally:
        if not promoted:
            try:
                cleanup_command = f"rm -f -- {shlex.quote(temp_path)}"
                ssh.exec_command(cleanup_command)
            except Exception:
                pass


def deploy_tarball_batch(
    ssh,
    sftp,
    config: DeployConfig,
    local_files: list[tuple[str, Path]],
) -> bool:
    """Bundle all deploy files into an atomic Gzip tarball, verify SHA-256, and promote in one remote pass."""
    import tempfile

    batch_id = uuid.uuid4().hex[:12]
    staging_root = posixpath.join(config.remote_root, 'wp-content', '.vietnamguide-deployment-backups')
    remote_tar_path = posixpath.join(staging_root, f'staging-{batch_id}.tar.gz')
    remote_extract_dir = posixpath.join(staging_root, f'staging-{batch_id}')

    tar_buffer = io.BytesIO()
    manifest_entries: list[tuple[str, str, str]] = []
    manifest = get_deploy_manifest(include_content=(len(local_files) > len(DEPLOY_FILES)))
    now_mtime = int(datetime.now(timezone.utc).timestamp())
    with tarfile.open(fileobj=tar_buffer, mode='w:gz') as tar:
        for (local_relative, local_path), (_unused, remote_relative) in zip(local_files, manifest):
            local_bytes = local_path.read_bytes()
            if len(local_bytes) == 0:
                raise ValueError(f'pre-flight check failed: invalid or empty file {local_path}')
            file_hash = hashlib.sha256(local_bytes).hexdigest().lower()
            norm_rel = remote_relative.replace('\\', '/').lstrip('/')
            info = tarfile.TarInfo(name=norm_rel)
            info.size = len(local_bytes)
            info.mode = 0o644
            info.mtime = now_mtime
            tar.addfile(info, io.BytesIO(local_bytes))
            manifest_entries.append((local_relative, norm_rel, file_hash))

    tar_bytes = tar_buffer.getvalue()
    expected_tar_hash = hashlib.sha256(tar_bytes).hexdigest().lower()

    with tempfile.NamedTemporaryFile(suffix='.tar.gz', delete=False) as tmp_tar:
        tmp_tar.write(tar_bytes)
        local_tar_path = Path(tmp_tar.name)

    try:
        sftp.put(str(local_tar_path), remote_tar_path)

        extract_prefix = [
            'set -eu',
            f'mkdir -p -- {shlex.quote(remote_extract_dir)}',
            f'actual_tar_hash=$(sha256sum -- {shlex.quote(remote_tar_path)} | awk \'{{print tolower($1)}}\')',
            f'if [ "$actual_tar_hash" != {shlex.quote(expected_tar_hash)} ]; then '
            f'rm -f {shlex.quote(remote_tar_path)}; echo "TARBALL_HASH_MISMATCH:$actual_tar_hash" >&2; exit 10; fi',
            f'tar -xzf {shlex.quote(remote_tar_path)} -C {shlex.quote(remote_extract_dir)} || {{ rm -f {shlex.quote(remote_tar_path)}; exit 12; }}',
        ]
        verify_units: list[str] = []
        promote_units: list[str] = []
        combined_units: list[str] = []
        for _local_rel, norm_rel, expected_file_hash in manifest_entries:
            staged_file = posixpath.join(remote_extract_dir, norm_rel)
            target_file = get_remote_path(config, norm_rel)
            target_parent = posixpath.dirname(target_file)
            verify_unit = (
                f'actual_hash=$(sha256sum -- {shlex.quote(staged_file)} | awk \'{{print tolower($1)}}\'); '
                f'if [ "$actual_hash" != {shlex.quote(expected_file_hash)} ]; then '
                f'echo "FILE_HASH_MISMATCH:{norm_rel}:$actual_hash" >&2; exit 11; fi'
            )
            promote_unit = (
                f'mkdir -p -- {shlex.quote(target_parent)}; '
                f'mv -f -- {shlex.quote(staged_file)} {shlex.quote(target_file)}'
            )
            verify_units.append(verify_unit)
            promote_units.append(promote_unit)
            combined_units.append(f'{verify_unit}; {promote_unit}')

        single_command = '; '.join([*extract_prefix, *combined_units])
        if len(single_command.encode('utf-8')) <= MAX_SINGLE_SSH_COMMAND_BYTES:
            execution_plan = [single_command]
        else:
            # Verify every extracted file hash before promoting any file into live webroot.
            execution_plan = [
                '; '.join(extract_prefix),
                *_build_chunked_commands(['set -eu'], ['set -eu'], verify_units),
                *_build_chunked_commands(['set -eu'], ['set -eu'], promote_units),
            ]

        for cmd in execution_plan:
            exit_status, err_msg = _exec_remote_command(ssh, cmd)
            if exit_status != 0:
                print(f'  [FAIL] Batch tarball promotion failed ({exit_status}): {err_msg}')
                return False

        for local_rel, norm_rel, expected_file_hash in manifest_entries:
            print(f'  [OK] Promoted (batch): {local_rel} -> {get_remote_path(config, norm_rel)} ({expected_file_hash})')
        return True
    finally:
        local_tar_path.unlink(missing_ok=True)
        try:
            cleanup_cmd = f"rm -rf -- {shlex.quote(remote_tar_path)} {shlex.quote(remote_extract_dir)}"
            ssh.exec_command(cleanup_cmd)
        except Exception:
            pass


def deploy(
    config: DeployConfig | None = None,
    *,
    dry_run: bool = False,
    purge: bool = False,
    batch: bool = False,
    include_content: bool = False,
) -> None:
    local_files = validate_local_files(include_content=include_content)
    if dry_run:
        print('=== Dry-run: validating deploy artifact and hashes ===')
        for local_relative, local_path in local_files:
            print(f'  [OK] {local_relative}: {get_sha256(local_path)}')
        print(f'Validated {len(local_files)} deploy files; no network connection made.')
        return

    if config is None:
        config = load_deploy_config()

    print(f'=== Deploying theme artifact to {config.user}@{config.host}:{config.port} ===')
    # Pre-flight atomic verification: Ensure all files exist, are readable, and non-empty
    for local_relative, local_path in local_files:
        if not local_path.is_file() or local_path.stat().st_size == 0:
            raise ValueError(f'Pre-flight check failed: invalid or empty file {local_relative}')

    ssh = connect_ssh(config)
    backup_dir = None
    try:
        backup_dir = backup_remote_files(ssh, config, include_content=include_content)
        print(f'Created rollback backup: {backup_dir}')
        all_matched = True
        sftp = ssh.open_sftp()
        try:
            if batch:
                print(f'Uploading & promoting {len(local_files)} files via atomic tarball batch...')
                all_matched = deploy_tarball_batch(ssh, sftp, config, local_files)
            else:
                manifest = get_deploy_manifest(include_content=(include_content or len(local_files) > len(DEPLOY_FILES)))
                for (local_relative, local_path), (_unused, remote_relative) in zip(local_files, manifest):
                    remote_path = get_remote_path(config, remote_relative)
                    print(f'Uploading (atomic staging): {local_relative} -> {remote_path}')
                    success, local_hash, remote_hash = stage_and_promote_file(ssh, sftp, local_path, remote_path)
                    if success:
                        print(f'  [OK] SHA256 parity: {local_hash}')
                    else:
                        print(f'  [FAIL] SHA256 mismatch: local={local_hash}, remote={remote_hash}')
                        all_matched = False
                        break
        finally:
            sftp.close()

        if not all_matched:
            raise RuntimeError('one or more files failed SHA256 parity verification')

        if purge:
            print('Purging configured LiteSpeed cache directories...')
            purge_cache(ssh, config)
        else:
            print('Cache purge skipped; pass --purge-cache only after post-upload verification.')

        print('Pruning remote deployment backups (retaining latest 10 snapshots)...')
        prune_remote_backups(ssh, config, max_backups=10)
    except Exception as deploy_err:
        if backup_dir is not None:
            print(f'[ROLLBACK] Deployment encountered error: {deploy_err}', file=sys.stderr)
            print(f'[ROLLBACK] Automatically restoring remote state from backup: {backup_dir}...', file=sys.stderr)
            try:
                restore_remote_backup(ssh, config, backup_dir, include_content=include_content)
                print('[ROLLBACK] Remote files successfully restored to pre-deploy state.', file=sys.stderr)
                try:
                    purge_cache(ssh, config)
                    print('[ROLLBACK] Cache purged to clear transient deployment state.', file=sys.stderr)
                except Exception as purge_err:
                    print(f'[ROLLBACK WARNING] Cache purge after rollback encountered error: {purge_err}', file=sys.stderr)
            except Exception as rollback_err:
                print(f'[ROLLBACK CRITICAL] Rollback restoration failed: {rollback_err}', file=sys.stderr)
        raise
    finally:
        ssh.close()

    print('=== Deployment complete ===')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true', help='validate local files without SSH')
    parser.add_argument('--purge-cache', action='store_true', help='purge configured public cache paths after parity checks')
    parser.add_argument('--batch', action='store_true', help='bundle files into a single atomic Gzip tarball for fast promotion')
    parser.add_argument('--include-content', action='store_true', help='include content/<cat>/<slug>.md Markdown corpus in deployment')
    args = parser.parse_args(argv)

    try:
        deploy(dry_run=args.dry_run, purge=args.purge_cache, batch=args.batch, include_content=args.include_content)
    except (FileNotFoundError, RuntimeError, ValueError, OSError) as exc:
        print(f'Deploy aborted: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
