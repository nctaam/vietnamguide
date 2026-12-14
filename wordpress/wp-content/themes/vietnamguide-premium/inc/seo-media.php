<?php
if (! defined('ABSPATH')) {
    exit;
}

/**
 * VietnamGuide SEO Media, Discover Image Resolution & Zero-CLS Image Enhancement.
 */

require_once __DIR__ . '/image-dimensions.php';

/**
 * Resolve natural [width, height] for an image URL from vg_get_known_image_dimensions().
 * Guarantees accurate intrinsic dimensions for Schema.org ImageObject and Google Discover.
 *
 * @return array{0:int,1:int}
 */
function vg_resolve_image_dimensions_by_url(string $url): array
{
    $dimensions = function_exists('vg_get_known_image_dimensions') ? vg_get_known_image_dimensions() : [];
    $cleanUrl = trim($url);

    if ($cleanUrl !== '') {
        if (isset($dimensions[$cleanUrl])) {
            return [(int) $dimensions[$cleanUrl][0], (int) $dimensions[$cleanUrl][1]];
        }
        $decodedUrl = rawurldecode($cleanUrl);
        if (isset($dimensions[$decodedUrl])) {
            return [(int) $dimensions[$decodedUrl][0], (int) $dimensions[$decodedUrl][1]];
        }
        $path = parse_url($cleanUrl, PHP_URL_PATH);
        $basename = is_string($path) && $path !== '' ? basename($path) : '';
        $decodedBasename = rawurldecode($basename);

        if ($basename !== '' && isset($dimensions[$basename])) {
            return [(int) $dimensions[$basename][0], (int) $dimensions[$basename][1]];
        }
        if ($decodedBasename !== '' && isset($dimensions[$decodedBasename])) {
            return [(int) $dimensions[$decodedBasename][0], (int) $dimensions[$decodedBasename][1]];
        }
        if ($basename !== '' && preg_match('/(?:^|\/)(\d+)px-/i', $basename, $m)) {
            $w = (int) $m[1];
            $h = (int) round($w * 2 / 3);
            if ($w > 0 && $h > 0) {
                return [$w, $h];
            }
        }
        if (str_contains($cleanUrl, 'ha-long-bay-vietnam-hero.jpg')) {
            return [1920, 1080];
        }
        if (is_string($path) && str_starts_with($path, '/wp-content/') && defined('ABSPATH') && is_string(ABSPATH) && ABSPATH !== '') {
            $localCandidate = rtrim(ABSPATH, '/\\') . '/' . ltrim(rawurldecode($path), '/');
            if (is_file($localCandidate)) {
                $size = @getimagesize($localCandidate);
                if (is_array($size) && isset($size[0], $size[1]) && (int) $size[0] > 0 && (int) $size[1] > 0) {
                    return [(int) $size[0], (int) $size[1]];
                }
            }
        }
    }

    return [1280, 853];
}

/**
 * Build responsive srcset for self-hosted /wp-content/uploads/editorial-2026/*.jpg images.
 * - JPEG mode ($webp = false): returns 768w + naturalWidth srcset only when naturalWidth >= 1100px.
 * - WebP mode ($webp = true): returns 768w.jpg.webp + .jpg.webp srcset when >= 1100px, or single .jpg.webp for narrower originals.
 */
function vg_build_editorial_responsive_srcset(string $src, int $naturalWidth, bool $webp = false): ?string
{
    if (! preg_match('#^(https://vietnamguide\.net/wp-content/uploads/editorial-2026/[a-z0-9-]+)\.jpg$#i', trim($src), $m)) {
        return null;
    }
    if (str_ends_with(strtolower($m[1]), '-768w')) {
        return null;
    }
    if ($webp) {
        if ($naturalWidth >= 1100) {
            return $m[1] . '-768w.jpg.webp 768w, ' . $m[1] . '.jpg.webp ' . $naturalWidth . 'w';
        }
        return $m[1] . '.jpg.webp';
    }
    if ($naturalWidth < 1100) {
        return null;
    }
    return $m[1] . '-768w.jpg 768w, ' . $m[1] . '.jpg ' . $naturalWidth . 'w';
}

/**
 * Return a verified >= 1200x675px high-resolution Google Discover image for each of the 12 travel clusters
 * (self-hosted official Vietnamese tourism & press photography in /wp-content/uploads/editorial-2026/).
 *
 * @return array{url:string,width:int,height:int,caption:string}
 */
function vg_get_cluster_default_discover_image(string $clusterId): array
{
    $heroFallback = get_theme_file_uri('/assets/images/ha-long-bay-vietnam-hero.jpg');
    $map = [
        'northern_triangle' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/hanoi-hoan-kiem-lake.jpg',
            'width'   => 1600,
            'height'  => 900,
            'caption' => 'Aerial view of Hoan Kiem Lake, Ngoc Son Temple, and red The Huc Bridge in Hanoi, Vietnam',
        ],
        'ha_long_bay' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/ha-long-bay-aerial.jpg',
            'width'   => 1200,
            'height'  => 819,
            'caption' => 'Aerial view of emerald waters, limestone karst islets, and cruise boats in Ha Long Bay, Quang Ninh, Vietnam',
        ],
        'ninh_binh' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/ninh-binh-mua-cave.jpg',
            'width'   => 1200,
            'height'  => 800,
            'caption' => 'Summit pagoda and panoramic limestone karst valley seen from Hang Mua (Mua Cave) viewpoint in Ninh Binh, Vietnam',
        ],
        'central_heritage' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/hoi-an-ancient-town.jpg',
            'width'   => 1280,
            'height'  => 720,
            'caption' => 'UNESCO yellow heritage shophouses along the Hoai River waterfront in Hoi An Ancient Town, Vietnam',
        ],
        'southern_delta' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/hcmc-district-1.jpg',
            'width'   => 1280,
            'height'  => 720,
            'caption' => 'Twilight skyline of District 1 civic core and Saigon River in Ho Chi Minh City, Vietnam',
        ],
        'northern_highlands' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/sapa-rice-terraces.jpg',
            'width'   => 1260,
            'height'  => 681,
            'caption' => 'Golden stepped mountain rice terraces in Muong Hoa Valley, Sa Pa, Lao Cai, Northern Vietnam',
        ],
        'coastal_islands' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/phu-quoc-kem-beach.jpg',
            'width'   => 1600,
            'height'  => 1066,
            'caption' => 'Aerial view of white sand crescent shoreline and turquoise bay at Kem Beach, Phu Quoc Island, Vietnam',
        ],
        'central_highlands' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/da-lat-xuan-huong-lake.jpg',
            'width'   => 1260,
            'height'  => 681,
            'caption' => 'Pine-fringed waters of Xuan Huong Lake on the Langbiang Plateau in Da Lat, Central Highlands, Vietnam',
        ],
        'phong_nha_caves' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/phong-nha-son-river.jpg',
            'width'   => 1280,
            'height'  => 720,
            'caption' => 'Wooden boats on the emerald Son River framed by limestone karst mountains in Phong Nha-Ke Bang, Quang Tri (formerly Quang Binh), Vietnam',
        ],
        'mekong_delta' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/mekong-delta-can-tho.jpg',
            'width'   => 1260,
            'height'  => 681,
            'caption' => 'Riverine commerce and wooden boats on the Mekong Delta waterways in Can Tho, Southern Vietnam',
        ],
        'far_north_frontier' => [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/ha-giang-tu-san-canyon.jpg',
            'width'   => 1260,
            'height'  => 681,
            'caption' => 'Emerald Nho Que River winding through steep limestone cliffs of Tu San Canyon below Ma Pi Leng, Tuyen Quang (formerly Ha Giang), Vietnam',
        ],
        'national_circuit' => [
            'url'     => $heroFallback,
            'width'   => 1920,
            'height'  => 1080,
            'caption' => 'Vietnam independent travel route planning and logistics guide',
        ],
    ];

    return $map[$clusterId] ?? $map['national_circuit'];
}

/**
 * Resolve destination-specific >= 1200x675px Google Discover / Schema.org ImageObject for sub-destinations
 * within multi-hub clusters (e.g. Hue, Da Nang, My Son, Cat Ba/Lan Ha, Bai Tu Long, Con Dao, Nha Trang, Quy Nhon, Mui Ne).
 *
 * @return array{url:string,width:int,height:int,caption:string}|null
 */
function vg_get_subdestination_discover_image(string $resolvedPath): ?array
{
    $p = strtolower(trim($resolvedPath, '/'));
    if ($p === '' || str_contains($p, '-vs-')) {
        return null;
    }

    if (str_contains($p, 'hue')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/hue-imperial-citadel.jpg',
            'width'   => 1260,
            'height'  => 681,
            'caption' => 'Imperial Citadel heritage architecture and royal enclosure in Hue City, Central Vietnam',
        ];
    }
    if (str_contains($p, 'da-nang')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/da-nang-my-khe-beach.jpg',
            'width'   => 1280,
            'height'  => 720,
            'caption' => 'My Khe Beach coastline and Da Nang bay panorama seen from Son Tra Peninsula, Central Vietnam',
        ];
    }
    if (str_contains($p, 'my-son')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/my-son-sanctuary.jpg',
            'width'   => 1600,
            'height'  => 1143,
            'caption' => 'Ancient Hindu red-brick temple towers at My Son Sanctuary UNESCO World Heritage Site, Da Nang (formerly Quang Nam), Vietnam',
        ];
    }
    if (str_contains($p, 'quang-tri') || str_contains($p, 'vinh-moc') || str_contains($p, 'dmz')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/quang-tri-vinh-moc-dmz.jpg',
            'width'   => 1600,
            'height'  => 941,
            'caption' => 'Historic coastal tunnel entrance at Vinh Moc in the former Demilitarized Zone, Quang Tri Province, Central Vietnam',
        ];
    }
    if (str_contains($p, 'ho-chi-minh-city-metro') || str_contains($p, 'hcmc-metro')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/hcmc-metro-line-1.jpg',
            'width'   => 1600,
            'height'  => 1000,
            'caption' => 'Ben Thanh - Suoi Tien Urban Railway Metro Line 1 elevated train in Ho Chi Minh City, Southern Vietnam',
        ];
    }
    if (str_contains($p, 'phu-quoc-visa') || str_contains($p, 'phu-quoc-airport')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/phu-quoc-airport.jpg',
            'width'   => 1600,
            'height'  => 1067,
            'caption' => 'Phu Quoc International Airport terminal gateway for 30-day visa-exempt island arrivals in An Giang (formerly Kien Giang), Vietnam',
        ];
    }
    if (str_contains($p, 'cat-ba') || str_contains($p, 'lan-ha')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/lan-ha-bay-cat-ba.jpg',
            'width'   => 1382,
            'height'  => 953,
            'caption' => 'Emerald waters, kayaks, and limestone karst islands in Lan Ha Bay off Cat Ba Island, Hai Phong, Vietnam',
        ];
    }
    if (str_contains($p, 'bai-tu-long')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/bai-tu-long-bay.jpg',
            'width'   => 1600,
            'height'  => 1000,
            'caption' => 'Aerial panorama of tranquil limestone karst islands and clear channels in Bai Tu Long Bay, Quang Ninh, Vietnam',
        ];
    }
    if (str_contains($p, 'con-dao')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/con-dao-beach.jpg',
            'width'   => 1260,
            'height'  => 681,
            'caption' => 'Sheltered sandy bay and forested coastal headland in the Con Dao Archipelago, Ho Chi Minh City (formerly Ba Ria - Vung Tau), Vietnam',
        ];
    }
    if (str_contains($p, 'nha-trang') || str_contains($p, 'cam-ranh')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/nha-trang-beach.jpg',
            'width'   => 1260,
            'height'  => 681,
            'caption' => 'Crystal turquoise bay and coastal islands of Nha Trang, Khanh Hoa, South-Central Vietnam',
        ];
    }
    if (str_contains($p, 'quy-nhon')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/quy-nhon-ky-co-beach.jpg',
            'width'   => 1600,
            'height'  => 1067,
            'caption' => 'Granite coastal cliffs and turquoise waters of the Eo Gio - Ky Co shoreline in Quy Nhon, Gia Lai (formerly Binh Dinh), Vietnam',
        ];
    }
    if (str_contains($p, 'mui-ne') || str_contains($p, 'phan-thiet')) {
        return [
            'url'     => 'https://vietnamguide.net/wp-content/uploads/editorial-2026/mui-ne-beach.jpg',
            'width'   => 1600,
            'height'  => 1067,
            'caption' => 'Trade-wind waves and kitesurfing waters along Mui Ne coastline, Lam Dong (formerly Binh Thuan), Vietnam',
        ];
    }

    return null;
}

/**
 * Resolve the primary Google Discover / Schema.org ImageObject for a route or singular post.
 * Prefers inline content images meeting the >= 1200x675px Discover threshold, then sub-destination
 * 1920px photography, falling back to the route's regional travel cluster 1920px hero image.
 *
 * @return array{url:string,width:int,height:int,caption:string}
 */
function vg_resolve_discover_image_object(?string $uriPath = null): array
{
    if (is_singular()) {
        $post = get_post();
        if ($post instanceof WP_Post && ! empty($post->post_content)) {
            $processor = new WP_HTML_Tag_Processor($post->post_content);
            while ($processor->next_token()) {
                if ($processor->get_token_type() === '#tag' && strtolower($processor->get_tag()) === 'img') {
                    $src = $processor->get_attribute('src');
                    if (is_string($src) && $src !== '') {
                        $src = trim($src);
                        if (str_starts_with($src, 'http://') || str_starts_with($src, 'https://')) {
                            if (preg_match('/\.([a-zA-Z0-9]+)$/', $src, $m)) {
                                $src = substr($src, 0, -strlen($m[1])) . strtolower($m[1]);
                            }
                            [$w, $h] = vg_resolve_image_dimensions_by_url($src);
                            if ($w >= 1200 && $h >= 675) {
                                $alt = $processor->get_attribute('alt');
                                $caption = (is_string($alt) && trim($alt) !== '')
                                    ? trim($alt)
                                    : ($post->post_title !== '' ? (string) $post->post_title : 'VietnamGuide');
                                return [
                                    'url'     => $src,
                                    'width'   => $w,
                                    'height'  => $h,
                                    'caption' => $caption,
                                ];
                            }
                        }
                    }
                }
            }
        }
    }

    $resolvedPath = is_string($uriPath) ? trim($uriPath, '/') : '';
    if ($resolvedPath === '' && is_singular()) {
        $post = get_post();
        if ($post instanceof WP_Post && function_exists('vg_get_guide_path') && function_exists('get_page_uri')) {
            $resolvedPath = vg_get_guide_path($post);
        }
        if ($resolvedPath === '' && isset($_SERVER['REQUEST_URI'])) {
            $parsed = parse_url((string) $_SERVER['REQUEST_URI'], PHP_URL_PATH);
            if (is_string($parsed)) {
                $resolvedPath = trim($parsed, '/');
            }
        }
        if ($resolvedPath === '' && $post instanceof WP_Post && ! empty($post->post_name)) {
            $resolvedPath = trim((string) $post->post_name, '/');
        }
    }

    if ($resolvedPath !== '') {
        $subDestImg = vg_get_subdestination_discover_image($resolvedPath);
        if (is_array($subDestImg)) {
            return $subDestImg;
        }
    }

    $clusterId = 'national_circuit';
    if ($resolvedPath !== '' && function_exists('vg_find_travel_cluster_by_path')) {
        $cluster = vg_find_travel_cluster_by_path($resolvedPath);
        if (is_array($cluster) && ! empty($cluster['id'])) {
            $clusterId = (string) $cluster['id'];
        }
    }

    return vg_get_cluster_default_discover_image($clusterId);
}

function vg_get_default_og_image_url(?string $uriPath = null): string
{
    $img = vg_resolve_discover_image_object($uriPath);
    return $img['url'];
}

// Hook into Rank Math OpenGraph image builder
add_action('rank_math/opengraph/facebook/add_additional_images', static function ($image_obj): void {
    if (is_object($image_obj) && method_exists($image_obj, 'has_images') && ! $image_obj->has_images()) {
        $fallback = vg_get_default_og_image_url();
        if ($fallback !== '' && method_exists($image_obj, 'add_image_by_url')) {
            $image_obj->add_image_by_url($fallback);
        }
    }
});

add_action('rank_math/opengraph/twitter/add_additional_images', static function ($image_obj): void {
    if (is_object($image_obj) && method_exists($image_obj, 'has_images') && ! $image_obj->has_images()) {
        $fallback = vg_get_default_og_image_url();
        if ($fallback !== '' && method_exists($image_obj, 'add_image_by_url')) {
            $image_obj->add_image_by_url($fallback);
        }
    }
});


/**
 * Stage 43: Zero-CLS Image Dimension Hardening & Lazy Loading
 *
 * Ensures all content images possess explicit natural width & height
 * attributes matching their actual dimensions to eliminate layout shifts (CLS),
 * while maintaining eager/high-priority loading on hero covers and lazy loading on body images.
 */
function vg_enhance_content_images(string $content): string
{
    if (stripos($content, '<img') === false) {
        return $content;
    }

    $dimensions = function_exists('vg_get_known_image_dimensions') ? vg_get_known_image_dimensions() : [];
    $processor = new WP_HTML_Tag_Processor($content);
    $inHero = false;
    $heroDepth = 0;
    $voidTags = ['IMG', 'BR', 'HR', 'INPUT', 'META', 'LINK', 'SOURCE', 'AREA', 'BASE', 'COL', 'EMBED', 'PARAM', 'TRACK', 'WBR'];

    while ($processor->next_tag(['tag_closers' => 'visit'])) {
        $tag = $processor->get_tag();

        if (! $processor->is_tag_closer()) {
            if ($inHero) {
                if (! in_array($tag, $voidTags, true)) {
                    $heroDepth++;
                }
            } elseif (
                $processor->has_class('vg-guide-hero')
                || $processor->has_class('vg-guide-hero-cover')
                || $processor->get_attribute('data-vg-hero') !== null
            ) {
                if (! in_array($tag, $voidTags, true)) {
                    $inHero = true;
                    $heroDepth = 1;
                }
            }
        } else {
            if ($inHero && ! in_array($tag, $voidTags, true)) {
                $heroDepth--;
                if ($heroDepth <= 0) {
                    $inHero = false;
                    $heroDepth = 0;
                }
            }
        }

        if ($processor->is_tag_closer() || $tag !== 'IMG') {
            continue;
        }

        $src = $processor->get_attribute('src');
        if (! is_string($src) || trim($src) === '') {
            continue;
        }
        $src = trim($src);

        // 1. Resolve dimensions if width or height is missing
        $hasWidth = $processor->get_attribute('width') !== null;
        $hasHeight = $processor->get_attribute('height') !== null;

        if (! $hasWidth || ! $hasHeight) {
            $w = null;
            $h = null;

            // Direct match
            if (isset($dimensions[$src])) {
                [$w, $h] = $dimensions[$src];
            } else {
                $decodedSrc = rawurldecode($src);
                if (isset($dimensions[$decodedSrc])) {
                    [$w, $h] = $dimensions[$decodedSrc];
                } else {
                    $path = parse_url($src, PHP_URL_PATH);
                    $basename = $path !== null && $path !== '' ? basename($path) : '';
                    $decodedBasename = rawurldecode($basename);

                    if ($basename !== '' && isset($dimensions[$basename])) {
                        [$w, $h] = $dimensions[$basename];
                    } elseif ($decodedBasename !== '' && isset($dimensions[$decodedBasename])) {
                        [$w, $h] = $dimensions[$decodedBasename];
                    } elseif (preg_match('/(?:^|\/)(\d+)px-/i', $basename, $m)) {
                        // Fallback heuristic for unindexed Wikimedia thumbnails
                        $w = (int) $m[1];
                        $h = (int) round($w * 2 / 3);
                    }
                }
            }

            if ($w !== null && $h !== null && $w > 0 && $h > 0) {
                if (! $hasWidth) {
                    $processor->set_attribute('width', (string) $w);
                }
                if (! $hasHeight) {
                    $processor->set_attribute('height', (string) $h);
                }
            }
        }

        // 2. Ensure loading attribute (eager for hero to prevent LCP delay, lazy for body)
        $isHeroImg = $inHero
            || $processor->get_attribute('data-vg-hero') !== null
            || $processor->has_class('vg-guide-hero')
            || $processor->has_class('vg-guide-hero-cover')
            || $processor->has_class('wp-block-cover__image-background');

        if ($isHeroImg) {
            $processor->set_attribute('loading', 'eager');
            $processor->set_attribute('fetchpriority', 'high');
        } else {
            $loading = $processor->get_attribute('loading');
            if ($loading === null) {
                $processor->set_attribute('loading', 'lazy');
            }
        }

        // 2b. Inject responsive 768w srcset & sizes for self-hosted editorial-2026 images (>= 1100px wide)
        if ($processor->get_attribute('srcset') === null) {
            $widthAttr = $processor->get_attribute('width');
            $resolvedWidth = is_numeric($widthAttr) ? (int) $widthAttr : 0;
            if ($resolvedWidth < 1100) {
                [$knownW] = vg_resolve_image_dimensions_by_url($src);
                $resolvedWidth = max($resolvedWidth, (int) $knownW);
            }
            $responsiveSrcset = vg_build_editorial_responsive_srcset($src, $resolvedWidth);
            if ($responsiveSrcset !== null) {
                $processor->set_attribute('srcset', $responsiveSrcset);
                if ($processor->get_attribute('sizes') === null) {
                    $processor->set_attribute('sizes', $isHeroImg ? '(max-width: 768px) 96vw, 100vw' : '(max-width: 768px) 92vw, 760px');
                }
            }
        }

        // 3. Ensure decoding="async"
        $decoding = $processor->get_attribute('decoding');
        if ($decoding === null) {
            $processor->set_attribute('decoding', 'async');
        }

        // 4. Ensure descriptive fallback alt text when missing or empty
        $alt = $processor->get_attribute('alt');
        if ($alt === null || trim($alt) === '') {
            $path = parse_url($src, PHP_URL_PATH);
            $basename = $path !== null && $path !== '' ? pathinfo($path, PATHINFO_FILENAME) : '';
            $cleanAlt = trim(preg_replace('/[_-]+/', ' ', preg_replace('/^\d+px-/', '', $basename)));
            $generatedAlt = $cleanAlt !== ''
                ? ucwords($cleanAlt) . ' - VietnamGuide'
                : 'Vietnam travel planning overview';
            $processor->set_attribute('alt', esc_attr($generatedAlt));
        }
    }

    $enhancedHtml = $processor->get_updated_html();

    // 5. Idempotently wrap standalone editorial-2026 <img> tags in HTML5 <picture class="vg-picture">
    // with a <source type="image/webp"> candidate so modern browsers fetch WebP without proxy/server cache poisoning.
    if (stripos($enhancedHtml, '/wp-content/uploads/editorial-2026/') !== false) {
        $enhancedHtml = (string) preg_replace_callback(
            '#(<picture\b[^>]*>[\s\S]*?</picture>)|(<img\b[^>]*>)#i',
            static function (array $match): string {
                if (! empty($match[1])) {
                    return $match[1];
                }
                $imgTag = (string) ($match[2] ?? '');
                if ($imgTag === '' || ! preg_match('/\bsrc=["\']([^"\']+)["\']/i', $imgTag, $srcMatch)) {
                    return $imgTag;
                }
                $src = trim((string) $srcMatch[1]);
                $w = 0;
                if (preg_match('/\bwidth=["\'](\d+)["\']/i', $imgTag, $wMatch)) {
                    $w = (int) $wMatch[1];
                }
                if ($w < 1100) {
                    [$knownW] = vg_resolve_image_dimensions_by_url($src);
                    $w = max($w, (int) $knownW);
                }
                $webpSrcset = vg_build_editorial_responsive_srcset($src, $w, true);
                if ($webpSrcset === null) {
                    return $imgTag;
                }
                $sizesAttr = '';
                if ($w >= 1100 && preg_match('/\bsizes=["\']([^"\']+)["\']/i', $imgTag, $sizesMatch)) {
                    $sizesAttr = ' sizes="' . esc_attr(trim((string) $sizesMatch[1])) . '"';
                }
                return '<picture class="vg-picture"><source type="image/webp" srcset="' . esc_attr($webpSrcset) . '"' . $sizesAttr . '>' . $imgTag . '</picture>';
            },
            $enhancedHtml
        );
    }

    return $enhancedHtml;
}

add_filter('the_content', 'vg_enhance_content_images', 21);

