<?php
/**
 * VietnamGuide Modular SEO Engine Bootstrapper (Stage 229).
 *
 * Loads cohesive SEO subsystems:
 * - seo-media.php    : Discover image resolution, OpenGraph fallbacks, Zero-CLS <img> & WebP <picture> hardening
 * - seo-clusters.php : 12 verified Vietnam regional clusters, Wikidata Q-IDs, and contextual journey links
 * - seo-schema.php   : Schema.org JSON-LD graph, Single-Source-of-Truth FAQPage, and WebApplication markup
 * - seo-runtime.php  : Robots/canonical metadata, sitemaps, script defer, semantic tables, RSS & IndexNow
 *
 * @package VietnamGuide
 */
if (! defined('ABSPATH')) {
    exit;
}

require_once __DIR__ . '/seo-media.php';
require_once __DIR__ . '/seo-clusters.php';
require_once __DIR__ . '/seo-schema.php';
require_once __DIR__ . '/seo-runtime.php';
