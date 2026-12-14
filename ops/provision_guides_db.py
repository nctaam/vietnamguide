#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VietnamGuide Idempotent WordPress DB Provisioner & Markdown-to-DB Sync.

Provisions or updates published WordPress `page` rows in `Sf5bm6_posts` for
canonical Markdown guides in `content/<category>/<slug>.md` listed in
`ops/route_registry.json`.

Security & Safety Controls:
- Uses `ops.deploy_config.load_deploy_config()` and `ops.deploy_theme_updates.connect_ssh()`
  (strict RejectPolicy + known_hosts; zero hardcoded hosts, users, keys, or paths).
- Respects `_vg_admin_lock = '1'` fail-closed (never overwrites locked pages unless
  `--override-lock` is explicitly specified).
- Resolves Hub parent IDs dynamically by path (`plan`, `destinations`, `itineraries`, `compare`).
- Supports `--dry-run` for zero-network local compilation & payload verification.
"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
import shlex
import sys
import time
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ops.compile_guide_content import compile_markdown_file
from ops.content_depth_auditor import parse_frontmatter
from ops.deploy_config import DeployConfig, load_deploy_config
from ops.deploy_theme_updates import connect_ssh, purge_cache

DEFAULT_REGISTRY_PATH = REPO_ROOT / "ops" / "route_registry.json"
DEFAULT_CONTENT_DIR = REPO_ROOT / "content"

_PROVISION_PHP = r"""
define('WP_USE_THEMES', false);
$wp_root = rtrim((string) ($argv[1] ?? ''), '/');
$payload_b64 = (string) ($argv[2] ?? '');
$mode = (string) ($argv[3] ?? 'missing');
$override_lock = (($argv[4] ?? '0') === '1');

if ($wp_root === '' || !is_file($wp_root . '/wp-load.php')) {
    fwrite(STDERR, "Invalid WordPress root: {$wp_root}\n");
    exit(2);
}
require $wp_root . '/wp-load.php';

$raw_json = base64_decode($payload_b64, true);
$items = is_string($raw_json) ? json_decode($raw_json, true) : null;
if (!is_array($items)) {
    fwrite(STDERR, "Invalid JSON payload\n");
    exit(3);
}

$hub_cache = [];
$resolve_parent_id = static function (string $parent_slug) use (&$hub_cache): int {
    if (isset($hub_cache[$parent_slug])) {
        return $hub_cache[$parent_slug];
    }
    $hub = get_page_by_path($parent_slug, OBJECT, 'page');
    $hub_cache[$parent_slug] = ($hub instanceof WP_Post) ? (int) $hub->ID : 0;
    return $hub_cache[$parent_slug];
};

$results = [];
foreach ($items as $item) {
    $route_path = trim((string) ($item['route_path'] ?? ''), '/');
    $parent_slug = trim((string) ($item['parent'] ?? ''), '/');
    $slug = trim((string) ($item['slug'] ?? ''), '/');
    $post_title = (string) ($item['post_title'] ?? '');
    $seo_title = (string) ($item['seo_title'] ?? $post_title);
    $seo_desc = (string) ($item['seo_description'] ?? '');
    $post_content = (string) ($item['post_content'] ?? '');
    $last_verified = (string) ($item['last_verified'] ?? '');
    $author_label = (string) ($item['author'] ?? 'VietnamGuide Editorial Team');
    $affiliate_status = (string) ($item['affiliate_status'] ?? 'none');

    if ($route_path === '' || $parent_slug === '' || $slug === '' || $post_content === '') {
        $results[] = ['route_path' => $route_path, 'action' => 'error', 'message' => 'Missing required payload fields'];
        continue;
    }

    $parent_id = $resolve_parent_id($parent_slug);
    if ($parent_id <= 0) {
        $results[] = ['route_path' => $route_path, 'action' => 'error', 'message' => "Parent hub page not found: {$parent_slug}"];
        continue;
    }

    $existing = get_page_by_path($route_path, OBJECT, 'page');
    if ($existing instanceof WP_Post) {
        $pid = (int) $existing->ID;
        $is_locked = (string) get_post_meta($pid, '_vg_admin_lock', true) === '1';
        if ($mode === 'missing') {
            $results[] = ['route_path' => $route_path, 'action' => 'skipped_exists', 'post_id' => $pid];
            continue;
        }
        if ($is_locked && !$override_lock) {
            $results[] = ['route_path' => $route_path, 'action' => 'skipped_locked', 'post_id' => $pid];
            continue;
        }
        $updated_id = wp_update_post([
            'ID'           => $pid,
            'post_title'   => $post_title,
            'post_name'    => $slug,
            'post_parent'  => $parent_id,
            'post_status'  => 'publish',
            'post_content' => wp_slash($post_content),
        ], true);
        if (is_wp_error($updated_id)) {
            $results[] = ['route_path' => $route_path, 'action' => 'error', 'message' => $updated_id->get_error_message()];
            continue;
        }
        $action = 'updated';
        $target_id = (int) $updated_id;
    } else {
        $inserted_id = wp_insert_post([
            'post_type'    => 'page',
            'post_status'  => 'publish',
            'post_title'   => $post_title,
            'post_name'    => $slug,
            'post_parent'  => $parent_id,
            'post_content' => wp_slash($post_content),
        ], true);
        if (is_wp_error($inserted_id)) {
            $results[] = ['route_path' => $route_path, 'action' => 'error', 'message' => $inserted_id->get_error_message()];
            continue;
        }
        $action = 'created';
        $target_id = (int) $inserted_id;
    }

    if ($seo_title !== '') {
        update_post_meta($target_id, 'rank_math_title', $seo_title);
    }
    if ($seo_desc !== '') {
        update_post_meta($target_id, 'rank_math_description', $seo_desc);
    }
    update_post_meta($target_id, 'rank_math_robots', ['index']);
    if ($last_verified !== '') {
        update_post_meta($target_id, 'vg_eeat_last_verified', $last_verified);
    }
    update_post_meta($target_id, 'vg_eeat_author', $author_label);
    update_post_meta($target_id, 'vg_eeat_affiliate_status', $affiliate_status);

    $verified_uri = trim((string) get_page_uri($target_id), '/');
    $results[] = [
        'route_path'   => $route_path,
        'action'       => $action,
        'post_id'      => $target_id,
        'parent_id'    => $parent_id,
        'verified_uri' => $verified_uri,
    ];
}

echo wp_json_encode($results, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
"""


def _drain_ssh_command(ssh: Any, cmd: str, *, timeout: int = 90) -> tuple[int, str, str]:
    """Execute SSH command while draining stdout and stderr concurrently to avoid pipe deadlocks."""
    _stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    channel = stdout.channel
    channel.settimeout(float(timeout))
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
    return (
        exit_status,
        b"".join(out_chunks).decode("utf-8", errors="replace"),
        b"".join(err_chunks).decode("utf-8", errors="replace").strip(),
    )


def build_provision_payload(
    *,
    registry_path: Path = DEFAULT_REGISTRY_PATH,
    content_dir: Path = DEFAULT_CONTENT_DIR,
    routes: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Compile target Markdown guides and return normalized WordPress upsert records."""
    reg_data = json.loads(registry_path.read_text(encoding="utf-8"))
    reg_map = {str(r["path"]).strip("/"): r for r in reg_data.get("routes", []) if r.get("path")}

    if routes:
        target_paths = [r.strip("/") for r in routes if r.strip("/")]
    else:
        target_paths = sorted(reg_map.keys())

    payload: list[dict[str, Any]] = []
    for route_path in target_paths:
        if route_path not in reg_map:
            raise ValueError(f"Route '{route_path}' not found in {registry_path}")
        reg_entry = reg_map[route_path]
        md_path = content_dir / f"{route_path}.md"
        if not md_path.is_file():
            raise FileNotFoundError(f"Markdown source not found for '{route_path}': {md_path}")

        compiled = compile_markdown_file(md_path)
        if not compiled["passed"]:
            raise ValueError(f"Compilation failed for '{route_path}': {compiled['errors']}")

        fm, _body = parse_frontmatter(md_path.read_text(encoding="utf-8"))
        parts = route_path.split("/", 1)
        if len(parts) != 2:
            raise ValueError(f"Expected '<parent>/<slug>' route_path, got '{route_path}'")
        parent_slug, slug = parts

        payload.append(
            {
                "route_path": route_path,
                "parent": str(reg_entry.get("parent") or parent_slug).strip("/"),
                "slug": str(fm.get("slug") or slug).strip("/"),
                "post_title": str(fm.get("title") or reg_entry.get("title") or slug).strip(),
                "seo_title": str(reg_entry.get("title") or fm.get("title") or slug).strip(),
                "seo_description": str(reg_entry.get("description") or fm.get("description") or "").strip(),
                "post_content": compiled["full_html"],
                "last_verified": str(fm.get("last_verified") or reg_entry.get("last_reviewed") or "").strip(),
                "author": str(fm.get("author") or "VietnamGuide Editorial Team").strip(),
                "affiliate_status": "none",
            }
        )
    return payload


def provision_guides(
    *,
    routes: list[str] | None = None,
    missing_only: bool = True,
    force: bool = False,
    override_lock: bool = False,
    dry_run: bool = False,
    do_purge_cache: bool = False,
    config: DeployConfig | None = None,
    registry_path: Path = DEFAULT_REGISTRY_PATH,
    content_dir: Path = DEFAULT_CONTENT_DIR,
) -> list[dict[str, Any]]:
    """Provision or update WordPress pages on Production from compiled Markdown guides."""
    payload = build_provision_payload(
        registry_path=registry_path,
        content_dir=content_dir,
        routes=routes,
    )
    if dry_run:
        return [
            {
                "route_path": item["route_path"],
                "parent": item["parent"],
                "slug": item["slug"],
                "action": "dry_run_ok",
                "html_bytes": len(item["post_content"].encode("utf-8")),
            }
            for item in payload
        ]

    if config is None:
        config = load_deploy_config()

    mode = "upsert" if (force or not missing_only) else "missing"
    php_b64 = base64.b64encode(_PROVISION_PHP.encode("utf-8")).decode("ascii")
    remote_root_q = shlex.quote(config.remote_root.rstrip("/"))
    override_flag = "1" if override_lock else "0"

    all_results: list[dict[str, Any]] = []
    ssh = connect_ssh(config)
    try:
        # Process 1 route per call so command line always stays tiny (< 32 KiB)
        for item in payload:
            item_b64 = base64.b64encode(
                json.dumps([item], ensure_ascii=False).encode("utf-8")
            ).decode("ascii")
            cmd = (
                "PHP_BIN=$(command -v php || ls /usr/local/lsws/lsphp*/bin/php 2>/dev/null | tail -n1); "
                f'"$PHP_BIN" -r \'eval(base64_decode("{php_b64}"));\' -- '
                f"{remote_root_q} {shlex.quote(item_b64)} {shlex.quote(mode)} {shlex.quote(override_flag)}"
            )
            exit_status, raw_out, raw_err = _drain_ssh_command(ssh, cmd, timeout=90)
            if exit_status != 0:
                raise RuntimeError(
                    f"Remote provisioning failed for {item['route_path']} ({exit_status}): {raw_err[:400]}"
                )
            json_start = raw_out.find("[")
            if json_start == -1:
                raise RuntimeError(
                    f"Unexpected remote response for {item['route_path']}: {raw_out[:300]}"
                )
            batch_results = json.loads(raw_out[json_start:])
            all_results.extend(batch_results)

        if do_purge_cache:
            purge_cache(ssh, config)
    finally:
        ssh.close()

    return all_results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--routes",
        type=str,
        default="",
        help="Comma-separated canonical route paths (e.g. plan/how-many-days-in-vietnam,destinations/vietnam-dmz-quang-tri-guide)",
    )
    parser.add_argument(
        "--missing-only",
        action="store_true",
        default=True,
        help="Only create pages that do not yet exist in WordPress DB (default behavior)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Update existing unlocked pages in addition to creating missing pages",
    )
    parser.add_argument(
        "--override-lock",
        action="store_true",
        help="Allow updating pages marked with _vg_admin_lock=1 (requires --force)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and compile payloads locally without connecting over SSH",
    )
    parser.add_argument(
        "--purge-cache",
        action="store_true",
        help="Purge LiteSpeed cache directories after provisioning",
    )
    args = parser.parse_args(argv)

    route_list = [r.strip() for r in args.routes.split(",") if r.strip()] if args.routes else None
    try:
        results = provision_guides(
            routes=route_list,
            missing_only=not args.force,
            force=args.force,
            override_lock=args.override_lock,
            dry_run=args.dry_run,
            do_purge_cache=args.purge_cache,
        )
    except Exception as exc:
        print(f"Provision aborted: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(results, indent=2, ensure_ascii=False))
    has_errors = any(r.get("action") == "error" for r in results)
    return 1 if has_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
