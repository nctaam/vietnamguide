<?php
if (! defined('ABSPATH')) {
    exit;
}

/**
 * VietnamGuide Structured Data Engine (JSON-LD, Single-Source-of-Truth FAQPage & WebApplication).
 */

/**
 * Recursively cleans Schema.org data: decodes HTML entities (&amp; -> &),
 * enforces native booleans for publicAccess/isAccessibleForFree, formats position/numberOfItems/width/height as integers,
 * and formats latitude/longitude as floats.
 */
function vg_schema_clean_data(mixed $value, int $depth = 0): mixed
{
    if ($depth >= 64) {
        return $value;
    }
    if (is_string($value)) {
        return html_entity_decode($value, ENT_QUOTES | ENT_HTML5, 'UTF-8');
    }
    if (is_array($value)) {
        foreach ($value as $k => $v) {
            if ($k === 'publicAccess' || $k === 'isAccessibleForFree') {
                $value[$k] = ($v === true || $v === '1' || $v === 1 || $v === 'true');
            } elseif ($k === 'position' || $k === 'numberOfItems' || $k === 'width' || $k === 'height') {
                if (is_numeric($v)) {
                    $value[$k] = (int) $v;
                } else {
                    $value[$k] = vg_schema_clean_data($v, $depth + 1);
                }
            } elseif ($k === 'latitude' || $k === 'longitude') {
                if (is_numeric($v)) {
                    $value[$k] = (float) $v;
                } else {
                    $value[$k] = vg_schema_clean_data($v, $depth + 1);
                }
            } else {
                $value[$k] = vg_schema_clean_data($v, $depth + 1);
            }
        }
    }
    return $value;
}

/**
 * Rich Travel Schema Structured Data Filter for Rank Math JSON-LD Graph.
 * Enriches the graph with TouristDestination, TouristTrip, and TravelAction entities.
 */
function vg_rich_travel_schema_filter($data, $context = null): array
{
    if (! is_array($data)) {
        return (array) $data;
    }

    $is_search_or_404 = (function_exists('is_search') && is_search()) || (function_exists('is_404') && is_404());
    $uri_path = '';
    $resolved_path = false;
    if ($is_search_or_404) {
        $uri_path = '';
        $resolved_path = true;
    } elseif (isset($_SERVER['REQUEST_URI'])) {
        $req_path = strtolower(trim((string) parse_url((string) $_SERVER['REQUEST_URI'], PHP_URL_PATH), '/'));
        if ($req_path !== '') {
            $uri_path = $req_path;
            $resolved_path = true;
        }
    }

    if (! $resolved_path) {
        if (function_exists('is_front_page') && is_front_page()) {
            $uri_path = '';
            $resolved_path = true;
        } elseif (function_exists('get_queried_object_id')) {
            $qid = (int) get_queried_object_id();
            if ($qid > 0) {
                $permalink = get_permalink($qid);
                if (is_string($permalink) && $permalink !== '') {
                    $parsed_perm = strtolower(trim((string) parse_url($permalink, PHP_URL_PATH), '/'));
                    if ($parsed_perm !== '') {
                        $uri_path = $parsed_perm;
                        $resolved_path = true;
                    }
                }
            }
        }
    }
    if (! $resolved_path && $uri_path === '' && isset($GLOBALS['post']) && is_object($GLOBALS['post'])) {
        $slug = strtolower((string) ($GLOBALS['post']->post_name ?? ''));
        $uri_path = ($slug === 'home') ? '' : $slug;
        if ($slug !== '') {
            $resolved_path = true;
        }
    }
    if (! $resolved_path && $uri_path === '') {
        $uri = isset($_SERVER['REQUEST_URI']) ? (string) $_SERVER['REQUEST_URI'] : '';
        $uri_path = strtolower(trim((string) parse_url($uri, PHP_URL_PATH), '/'));
    }

    // Exclude utility, legal, trust, search, and 404 pages from tourist travel graph entities while retaining E-E-A-T enrichment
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
    $is_non_travel_page = $is_search_or_404 || in_array($uri_path, $non_travel_paths, true);

    $cluster = vg_find_travel_cluster_by_path($uri_path);
    $canonical_base = function_exists('home_url') ? untrailingslashit(home_url()) : 'https://vietnamguide.net';
    $current_url = ($uri_path !== '') ? "{$canonical_base}/{$uri_path}/" : "{$canonical_base}/";

    $dest_id = "{$current_url}#tourist-destination";
    $trip_id = "{$current_url}#tourist-trip";
    $action_id = "{$current_url}#travel-action";
    $webpage_id = "{$current_url}#webpage";
    $primary_image_id = "{$current_url}#primaryimage";
    $discover_image = vg_resolve_discover_image_object($uri_path);

    // Idempotence check: return early if destination node already exists in this graph
    $existing_nodes = isset($data['@graph']) && is_array($data['@graph']) ? $data['@graph'] : $data;
    foreach ($existing_nodes as $existing) {
        if (is_array($existing) && ($existing['@id'] ?? '') === $dest_id) {
            return $data;
        }
    }

    // 1. TouristDestination Node
    $dest_schema = $cluster['destination_schema'];
    $dest_node = [
        '@type'              => 'TouristDestination',
        '@id'                => $dest_id,
        'name'               => $dest_schema['name'],
        'description'        => $dest_schema['description'],
        'url'                => $current_url,
        'image'              => ['@id' => $primary_image_id],
        'touristType'        => $dest_schema['tourist_type'],
        'currenciesAccepted'  => 'VND',
        'availableLanguage'   => ['en', 'vi'],
        'publicAccess'        => true,
        'isAccessibleForFree' => false,
        'containedInPlace'   => ! empty($dest_schema['containedInPlace']) ? $dest_schema['containedInPlace'] : (($cluster['id'] === 'national_circuit' || ($dest_schema['name'] ?? '') === 'Vietnam') ? [
            '@type'  => 'Place',
            'name'   => 'Southeast Asia',
            'sameAs' => 'https://www.wikidata.org/wiki/Q11708',
        ] : [
            '@type'  => 'Country',
            'name'   => 'Vietnam',
            'sameAs' => 'https://www.wikidata.org/wiki/Q881',
        ]),
        'subjectOf'          => [
            '@id' => $webpage_id,
        ],
    ];
    $same_as = [];
    if (! empty($dest_schema['wikidata'])) {
        $same_as[] = $dest_schema['wikidata'];
    }
    if (! empty($dest_schema['wikipedia'])) {
        $same_as[] = $dest_schema['wikipedia'];
    }
    if (! empty($dest_schema['sameAs'])) {
        if (is_array($dest_schema['sameAs'])) {
            $same_as = array_merge($same_as, $dest_schema['sameAs']);
        } else {
            $same_as[] = $dest_schema['sameAs'];
        }
    }
    $same_as = array_values(array_unique(array_filter($same_as)));
    if (! empty($same_as)) {
        $dest_node['sameAs'] = (count($same_as) === 1) ? $same_as[0] : $same_as;
    }
    if (! empty($dest_schema['geo'])) {
        $dest_node['geo'] = [
            '@type'     => 'GeoCoordinates',
            'latitude'  => (float) $dest_schema['geo']['latitude'],
            'longitude' => (float) $dest_schema['geo']['longitude'],
        ];
        $dest_node['hasMap'] = "https://www.openstreetmap.org/?mlat={$dest_schema['geo']['latitude']}&mlon={$dest_schema['geo']['longitude']}#map=12/{$dest_schema['geo']['latitude']}/{$dest_schema['geo']['longitude']}";
    }
    if (! empty($dest_schema['addressRegion'])) {
        $dest_node['address'] = [
            '@type'          => 'PostalAddress',
            'addressCountry' => 'VN',
            'addressRegion'  => $dest_schema['addressRegion'],
        ];
    }
    if (! empty($dest_schema['attractions'])) {
        $attractions = [];
        foreach ($dest_schema['attractions'] as $attr) {
            $attractions[] = [
                '@type'  => 'TouristAttraction',
                'name'   => $attr['name'],
                'sameAs' => $attr['wikidata'] ?? '',
            ];
        }
        $dest_node['includesAttraction'] = $attractions;
    }
    $dest_node['itinerary'] = ['@id' => $trip_id];
    $dest_node['potentialAction'] = ['@id' => $action_id];

    // 2. TouristTrip Node
    $trip_schema = $cluster['trip_schema'];
    $trip_items = [];
    $pos = 1;
    foreach ($trip_schema['stops'] as $stop) {
        $stop_url = (str_starts_with($stop['url'], 'http://') || str_starts_with($stop['url'], 'https://'))
            ? $stop['url']
            : $canonical_base . '/' . ltrim($stop['url'], '/');
        $trip_items[] = [
            '@type'    => 'ListItem',
            'position' => $pos++,
            'item'     => [
                '@type' => 'TouristDestination',
                'name'  => $stop['name'],
                'url'   => $stop_url,
            ],
        ];
    }
    $trip_node = [
        '@type'       => 'TouristTrip',
        '@id'         => $trip_id,
        'name'        => $trip_schema['name'],
        'description' => $trip_schema['description'],
        'touristType' => $trip_schema['tourist_type'],
        'provider'    => [
            '@type' => 'Organization',
            'name'  => 'VietnamGuide.net',
            'url'   => "{$canonical_base}/",
        ],
        'offers'      => [
            '@type'         => 'Offer',
            'price'         => '0',
            'priceCurrency' => 'USD',
            'category'      => 'Free Editorial Route Planning',
            'url'           => $current_url,
        ],
        'itinerary'   => [
            '@type'           => 'ItemList',
            'numberOfItems'   => count($trip_items),
            'itemListElement' => $trip_items,
        ],
    ];

    // 3. TravelAction Node
    $action_schema = $cluster['action_schema'];
    $to_locations = [];
    foreach ($trip_schema['stops'] as $idx => $stop) {
        if ($idx === 0 && count($trip_schema['stops']) > 1) {
            continue;
        }
        $to_url = (str_starts_with($stop['url'], 'http://') || str_starts_with($stop['url'], 'https://'))
            ? $stop['url']
            : $canonical_base . '/' . ltrim($stop['url'], '/');
        $to_locations[] = [
            '@type' => 'TouristDestination',
            'name'  => $stop['name'],
            'url'   => $to_url,
        ];
    }
    $from_stop = $trip_schema['stops'][0] ?? ['name' => $dest_schema['name'], 'url' => $current_url];
    $from_url = (str_starts_with($from_stop['url'], 'http://') || str_starts_with($from_stop['url'], 'https://'))
        ? $from_stop['url']
        : $canonical_base . '/' . ltrim($from_stop['url'], '/');

    $action_node = [
        '@type'        => 'TravelAction',
        '@id'          => $action_id,
        'name'         => $action_schema['name'],
        'actionStatus' => 'https://schema.org/PotentialActionStatus',
        'agent'        => [
            '@type' => 'Organization',
            'name'  => 'VietnamGuide.net',
            'url'   => "{$canonical_base}/",
        ],
        'fromLocation' => [
            '@type' => 'TouristDestination',
            'name'  => $from_stop['name'],
            'url'   => $from_url,
        ],
        'toLocation'   => $to_locations,
        'result'       => ['@id' => $trip_id],
        'instrument'   => [
            '@type' => 'Thing',
            'name'  => $action_schema['method'] ?? 'Express Highway & Rail',
        ],
    ];


    // Connect WebPage and Article nodes to TouristDestination via Schema.org 'about' property
    $nodes = &$data;
    if (isset($data['@graph']) && is_array($data['@graph'])) {
        $nodes = &$data['@graph'];
    }

    $found_org = false;
    $found_primary_image = false;
    $registry_record = vg_get_current_registry_seo_record($uri_path) ?? vg_get_current_registry_seo_record();
    foreach ($nodes as &$node) {
        if (! is_array($node)) {
            continue;
        }
        $node_type = $node['@type'] ?? '';
        $is_article = $node_type === 'Article' || (is_array($node_type) && in_array('Article', $node_type, true));
        $is_webpage = $node_type === 'WebPage' || (is_array($node_type) && in_array('WebPage', $node_type, true));
        $is_image_obj = $node_type === 'ImageObject' || (is_array($node_type) && in_array('ImageObject', $node_type, true));
        $is_breadcrumb = $node_type === 'BreadcrumbList' || (is_array($node_type) && in_array('BreadcrumbList', $node_type, true));

        if ($is_image_obj && ! empty($discover_image['url'])) {
            $img_id = isset($node['@id']) && is_string($node['@id']) ? $node['@id'] : '';
            if (! str_ends_with($img_id, '#logo') && ! str_contains($img_id, 'gravatar.com')) {
                $found_primary_image = true;
                $node['@id'] = $primary_image_id;
                $node['url'] = $discover_image['url'];
                $node['width'] = (int) $discover_image['width'];
                $node['height'] = (int) $discover_image['height'];
                if (! empty($discover_image['caption'])) {
                    $node['caption'] = $discover_image['caption'];
                }
            }
        }

        if ($is_breadcrumb && is_array($registry_record) && ! empty($registry_record['title']) && isset($node['itemListElement']) && is_array($node['itemListElement']) && $node['itemListElement'] !== []) {
            $last_idx = array_key_last($node['itemListElement']);
            if ($last_idx !== null && isset($node['itemListElement'][$last_idx]['item']) && is_array($node['itemListElement'][$last_idx]['item'])) {
                $node['itemListElement'][$last_idx]['item']['name'] = (string) $registry_record['title'];
            }
        }

        if (! $is_non_travel_page && ($is_article || $is_webpage)) {
            // CreativeWork.about -> TouristDestination is standard Schema.org
            if (! isset($node['about'])) {
                $node['about'] = ['@id' => $dest_id];
            } elseif (is_array($node['about'])) {
                $isAssoc = array_keys($node['about']) !== range(0, count($node['about']) - 1);
                if ($isAssoc) {
                    $node['about'] = [$node['about'], ['@id' => $dest_id]];
                } else {
                    $alreadyLinked = false;
                    foreach ($node['about'] as $ab) {
                        if (is_array($ab) && ($ab['@id'] ?? '') === $dest_id) {
                            $alreadyLinked = true;
                            break;
                        }
                    }
                    if (! $alreadyLinked) {
                        $node['about'][] = ['@id' => $dest_id];
                    }
                }
            }
        }

        if ($is_webpage) {
            $node['primaryImageOfPage'] = ['@id' => $primary_image_id];
            if (is_array($registry_record)) {
                if (! empty($registry_record['title'])) {
                    $node['name'] = (string) $registry_record['title'];
                }
                if (! empty($registry_record['description'])) {
                    $node['description'] = (string) $registry_record['description'];
                }
                if (! empty($registry_record['last_reviewed'])) {
                    $node['dateModified'] = vg_format_registry_iso8601((string) $registry_record['last_reviewed']);
                }
            }
        }

        if ($is_article) {
            $last_reviewed = '';
            if (is_array($registry_record)) {
                if (! empty($registry_record['title'])) {
                    $node['headline'] = (string) $registry_record['title'];
                    $node['name'] = (string) $registry_record['title'];
                }
                if (! empty($registry_record['description'])) {
                    $node['description'] = (string) $registry_record['description'];
                }
                if (! empty($registry_record['last_reviewed'])) {
                    $last_reviewed = (string) $registry_record['last_reviewed'];
                }
            }
            if ($last_reviewed !== '') {
                $node['dateModified'] = vg_format_registry_iso8601($last_reviewed);
            } elseif (isset($GLOBALS['post']) && ! empty($GLOBALS['post']->post_modified_gmt)) {
                $node['dateModified'] = date('Y-m-d\TH:i:sP', strtotime($GLOBALS['post']->post_modified_gmt . ' +00:00'));
            } elseif (empty($node['dateModified'])) {
                $node['dateModified'] = date('Y-m-d\TH:i:sP');
            }

            if (! empty($discover_image['url'])) {
                $node['image'] = [
                    '@type'   => 'ImageObject',
                    '@id'     => $primary_image_id,
                    'url'     => $discover_image['url'],
                    'width'   => (int) $discover_image['width'],
                    'height'  => (int) $discover_image['height'],
                    'caption' => $discover_image['caption'],
                ];
            }

            $node['reviewedBy'] = [
                '@type'    => 'Person',
                'name'     => 'VietnamGuide editorial team',
                'url'      => "{$canonical_base}/editorial-policy/",
                'worksFor' => [
                    '@id' => "{$canonical_base}/#organization",
                ],
            ];
            if (isset($node['author']) && is_array($node['author'])) {
                if (empty($node['author']['name'])) {
                    $node['author']['name'] = function_exists('vg_public_editorial_author_name')
                        ? vg_public_editorial_author_name()
                        : 'VietnamGuide editorial team';
                }
                if (! isset($node['author']['url'])) {
                    $node['author']['url'] = "{$canonical_base}/editorial-policy/#team";
                }
                if (! isset($node['author']['worksFor'])) {
                    $node['author']['worksFor'] = [
                        '@type' => 'Organization',
                        '@id'   => "{$canonical_base}/#organization",
                        'name'  => 'VietnamGuide.net',
                    ];
                }
            }
            if (isset($node['publisher']) && is_array($node['publisher']) && ! isset($node['publisher']['logo'])) {
                $node['publisher']['logo'] = [
                    '@type'      => 'ImageObject',
                    '@id'        => "{$canonical_base}/#logo",
                    'url'        => "{$canonical_base}/wp-content/themes/vietnamguide-premium/assets/images/vg-icon-512.png",
                    'caption'    => 'VietnamGuide.net',
                    'inLanguage' => 'en-US',
                    'width'      => 512,
                    'height'     => 512,
                ];
            }
        }

        $is_org = $node_type === 'Organization' || (is_array($node_type) && in_array('Organization', $node_type, true));
        if ($is_org) {
            $found_org = true;
            $node['url'] = "{$canonical_base}/";
            $node['publishingPrinciples'] = "{$canonical_base}/editorial-policy/";
            $node['correctionsPolicy'] = "{$canonical_base}/source-update-policy/";
            $node['knowsAbout'] = [
                'Vietnam Travel Planning',
                'Vietnam Transportation and Rail Logistics',
                'Vietnam Visa Regulations and Entry Policies',
                'Southeast Asia Tourism Safety',
                'Sustainable Travel in Vietnam',
            ];
            $node['logo'] = [
                '@type'      => 'ImageObject',
                '@id'        => "{$canonical_base}/#logo",
                'url'        => "{$canonical_base}/wp-content/themes/vietnamguide-premium/assets/images/vg-icon-512.png",
                'caption'    => 'VietnamGuide.net',
                'inLanguage' => 'en-US',
                'width'      => 512,
                'height'     => 512,
            ];
        }

        $is_person = $node_type === 'Person' || (is_array($node_type) && in_array('Person', $node_type, true));
        if ($is_person) {
            if (empty($node['name'])) {
                $node['name'] = function_exists('vg_public_editorial_author_name')
                    ? vg_public_editorial_author_name()
                    : 'VietnamGuide editorial team';
            }
            $node['jobTitle'] = 'Editorial Desk and Field Research Team';
            $node['description'] = 'Independent travel editors and on-the-ground researchers producing verified route logistics, safety checks, and practical travel guides for Vietnam.';
            $node['url'] = "{$canonical_base}/editorial-policy/#team";
            $node['worksFor'] = [
                '@type' => 'Organization',
                '@id'   => "{$canonical_base}/#organization",
                'name'  => 'VietnamGuide.net',
            ];
            $node['publishingPrinciples'] = "{$canonical_base}/editorial-policy/";
            $node['knowsAbout'] = [
                'Vietnam Travel Logistics',
                'Vietnam Visa Regulations',
                'Public Transport and Rail in Vietnam',
                'Destination Planning',
                'Travel Safety in Southeast Asia',
            ];
        }
    }
    unset($node);

    if (! $is_search_or_404 && ! $found_primary_image && ! empty($discover_image['url'])) {
        $primary_image_node = [
            '@type'      => 'ImageObject',
            '@id'        => $primary_image_id,
            'url'        => $discover_image['url'],
            'width'      => (int) $discover_image['width'],
            'height'     => (int) $discover_image['height'],
            'caption'    => $discover_image['caption'],
            'inLanguage' => 'en-US',
        ];
        if (isset($data['@graph']) && is_array($data['@graph'])) {
            $data['@graph'][] = $primary_image_node;
        } else {
            $data['primary_image'] = $primary_image_node;
        }
    }

    if (! $found_org) {
        $org_node = [
            '@type'                => 'Organization',
            '@id'                  => "{$canonical_base}/#organization",
            'name'                 => 'VietnamGuide.net',
            'url'                  => "{$canonical_base}/",
            'publishingPrinciples' => "{$canonical_base}/editorial-policy/",
            'correctionsPolicy'    => "{$canonical_base}/source-update-policy/",
            'knowsAbout'           => [
                'Vietnam Travel Planning',
                'Vietnam Transportation and Rail Logistics',
                'Vietnam Visa Regulations and Entry Policies',
                'Southeast Asia Tourism Safety',
                'Sustainable Travel in Vietnam',
            ],
            'logo'                 => [
                '@type'      => 'ImageObject',
                '@id'        => "{$canonical_base}/#logo",
                'url'        => "{$canonical_base}/wp-content/themes/vietnamguide-premium/assets/images/vg-icon-512.png",
                'caption'    => 'VietnamGuide.net',
                'inLanguage' => 'en-US',
                'width'      => 512,
                'height'     => 512,
            ],
        ];
        if (isset($data['@graph']) && is_array($data['@graph'])) {
            $data['@graph'][] = $org_node;
        } else {
            $data['organization'] = $org_node;
        }
    }

    if ($is_non_travel_page) {
        return vg_schema_clean_data($data);
    }

    // 4. FAQPage Node (Single Source of Truth: emitted ONLY when visible authored FAQ Q&As exist)
    $faq_node = vg_get_page_faq_schema($uri_path, $current_url);

    // 5. WebApplication Node (if interactive toolkit exists for this URI)
    $webapp_node = vg_get_page_webapplication_schema($uri_path, $current_url);

    // Append our rich Schema nodes to graph or schema array
    if (isset($data['@graph']) && is_array($data['@graph'])) {
        $data['@graph'][] = $dest_node;
        $data['@graph'][] = $trip_node;
        $data['@graph'][] = $action_node;
        if ($faq_node !== null) {
            $data['@graph'][] = $faq_node;
        }
        if ($webapp_node !== null) {
            $data['@graph'][] = $webapp_node;
        }
    } else {
        $data['tourist_destination'] = $dest_node;
        $data['tourist_trip'] = $trip_node;
        $data['travel_action'] = $action_node;
        if ($faq_node !== null) {
            $data['faq_page'] = $faq_node;
        }
        if ($webapp_node !== null) {
            $data['web_application'] = $webapp_node;
        }
    }

    $data = vg_schema_clean_data($data);

    return $data;
}

/**
 * Extracts authored visible FAQ Q&A pairs from rendered article HTML:
 *   1. Authored H2 FAQ section containing H3 questions or wp-block-details/details summaries.
 *   2. Native HTML5 <details><summary>Question</summary>Answer</details> disclosures.
 * Guarantees 100% visible-to-schema parity and eliminates duplicate FAQ sections.
 *
 * @return array<int, array{q:string, a:string}>
 */
function vg_extract_authored_faq_items_from_html(string $html): array
{
    if (trim($html) === '') {
        return [];
    }

    // Strip injected interactive/journey widget sections so their <h3> headings or telemetry
    // <details> elements are never misclassified as authored FAQ questions.
    $cleanHtml = (string) preg_replace(
        '/<section\b[^>]*class="[^"]*\bvg-(?:contextual-journey|photo-dispatch|cost-calc|visa-checker|season-matrix|airport-nav|itinerary-finder|packing-checklist)\b[^"]*"[^>]*>[\s\S]*?<\/section>/i',
        '',
        $html
    );

    $strip = static function (string $fragment): string {
        $cleaned = preg_replace('/<(?:br\s*\/?|\/p|\/li|\/div)>/i', ' ', $fragment);
        $plain = function_exists('wp_strip_all_tags')
            ? wp_strip_all_tags((string) $cleaned)
            : strip_tags((string) $cleaned);
        $decoded = html_entity_decode($plain, ENT_QUOTES | ENT_HTML5, 'UTF-8');
        return trim((string) preg_replace('/\s+/u', ' ', $decoded));
    };

    $strLen = static function (string $s): int {
        return function_exists('mb_strlen') ? mb_strlen($s, 'UTF-8') : strlen($s);
    };

    $qas = [];

    // Strategy 1: Authored H2 FAQ section containing H3 questions or wp-block-details/details summaries
    $h2Open = '<' . '[hH]2\b[^>]*>';
    $h2Close = '<\/' . '[hH]2>';
    $h2Boundary = '<' . '[hH]2\b';
    if (preg_match('/' . $h2Open . '([^<]*(?:Frequently Asked Questions|FAQ|Common Questions)[^<]*)' . $h2Close . '([\s\S]*?)(?=' . $h2Boundary . '|\z)/i', $cleanHtml, $faqMatch)) {
        $faqBody = (string) $faqMatch[2];
        if (preg_match_all('/<h3\b[^>]*>([\s\S]*?)<\/h3>([\s\S]*?)(?=<h3\b|<hr\b|<section\b|\z)/i', $faqBody, $h3Matches, PREG_SET_ORDER)) {
            foreach ($h3Matches as $pair) {
                $q = $strip((string) $pair[1]);
                $a = $strip((string) $pair[2]);
                if ($strLen($q) >= 10 && $strLen($a) >= 20) {
                    $qas[] = ['q' => $q, 'a' => $a];
                    if (count($qas) >= 10) {
                        break;
                    }
                }
            }
        }
        // Strategy 1b: Legacy DB FAQ blocks written with <div class="wp-block-details"><summary>Q</summary><p>A</p></div>
        if (empty($qas) && stripos($faqBody, '<summary') !== false) {
            if (preg_match_all('/<(?:div\b[^>]*wp-block-details[^>]*|details\b[^>]*)>\s*<summary[^>]*>([\s\S]*?)<\/summary>([\s\S]*?)<\/(?:div|details)>/i', $faqBody, $detMatches, PREG_SET_ORDER)) {
                foreach ($detMatches as $pair) {
                    $q = $strip((string) $pair[1]);
                    $a = $strip((string) $pair[2]);
                    if ($strLen($q) >= 10 && $strLen($a) >= 20) {
                        $qas[] = ['q' => $q, 'a' => $a];
                        if (count($qas) >= 10) {
                            break;
                        }
                    }
                }
            }
        }
    }

    // Strategy 2: Native <details><summary> Q&A fallback (excluding non-FAQ telemetry/ledger disclosures)
    if (empty($qas) && stripos($cleanHtml, '<details') !== false) {
        if (preg_match_all('/<details(?![^>]*(?:vg-ref-ledger|vg-dispatch-telemetry|vg-checklist-field-specs))[^>]*>\s*<summary[^>]*>([\s\S]*?)<\/summary>([\s\S]*?)<\/details>/i', $cleanHtml, $dMatches, PREG_SET_ORDER)) {
            foreach ($dMatches as $pair) {
                $q = $strip((string) $pair[1]);
                $a = $strip((string) $pair[2]);
                if ($strLen($q) >= 10 && $strLen($a) >= 20) {
                    $qas[] = ['q' => $q, 'a' => $a];
                    if (count($qas) >= 10) {
                        break;
                    }
                }
            }
        }
    }

    return $qas;
}


/**
 * Extracts verified Q&A pairs from the companion repository Markdown guide
 * (/content/<category>/<slug>.md) as the Single Source of Truth for FAQ content.
 * Cached per request so visible accordion markup and FAQPage JSON-LD share 100% identical items.
 *
 * @return array<int, array{q:string, a:string}>
 */
function vg_get_repository_markdown_faq_items_by_uri(string $uri_path): array
{
    static $cache = [];

    $normalized = strtolower(trim($uri_path, '/'));
    if ($normalized === '' || ! preg_match('#^(destinations|itineraries|compare|plan|costs|recommend)/[a-z0-9-]+$#', $normalized)) {
        return [];
    }

    if (array_key_exists($normalized, $cache)) {
        return $cache[$normalized];
    }

    $cache[$normalized] = [];
    if (! function_exists('vg_try_load_repository_markdown_guide')) {
        return [];
    }

    $targetSlug = basename($normalized);
    $targetPost = null;
    if (function_exists('get_page_by_path')) {
        $candidate = get_page_by_path($normalized);
        if ($candidate instanceof WP_Post) {
            $targetPost = $candidate;
        }
    }
    if ($targetPost === null && class_exists('WP_Post')) {
        $ref = new ReflectionClass('WP_Post');
        $ctor = $ref->getConstructor();
        $synthetic = ($ctor !== null && $ctor->getNumberOfRequiredParameters() > 0)
            ? new WP_Post(new stdClass())
            : new WP_Post();
        $synthetic->post_name = $targetSlug;
        $targetPost = $synthetic;
    }

    if (! ($targetPost instanceof WP_Post)) {
        return [];
    }

    $compiledHtml = vg_try_load_repository_markdown_guide($targetPost);
    if ($compiledHtml === '') {
        return [];
    }

    $cache[$normalized] = vg_extract_authored_faq_items_from_html($compiledHtml);
    return $cache[$normalized];
}

/**
 * Renders visible HTML5 <details>/<summary> FAQ accordion matching FAQPage JSON-LD schema
 * for legacy WordPress DB pages that lack an authored visible FAQ section while their
 * companion repository Markdown guide contains verified authored Q&As.
 * Strictly uses level-3 heading to preserve the Zero-H2 TOC invariant across inc/*.php.
 */
function vg_render_curated_faq_accordion(string $uri_path, string $existing_html = ''): string
{
    if ($existing_html !== '' && stripos($existing_html, 'vg-curated-faq') !== false) {
        return '';
    }

    // Single Source of Truth: if the article already renders an authored visible FAQ section,
    // never append a duplicate FAQ accordion below the article.
    $authored_items = $existing_html !== '' ? vg_extract_authored_faq_items_from_html($existing_html) : [];
    if (! empty($authored_items)) {
        return '';
    }

    $items = vg_get_repository_markdown_faq_items_by_uri($uri_path);
    if (empty($items)) {
        return '';
    }

    $visible_items = [];
    foreach ($items as $item) {
        $question = trim((string) ($item['q'] ?? ''));
        $answer   = trim((string) ($item['a'] ?? ''));
        if ($question === '' || $answer === '') {
            continue;
        }
        if ($existing_html !== '' && stripos($existing_html, $question) !== false) {
            continue;
        }
        $visible_items[] = [
            'q' => $question,
            'a' => $answer,
        ];
    }

    if (empty($visible_items)) {
        return '';
    }

    $rows_html = '';
    foreach ($visible_items as $idx => $qa) {
        $open_attr = $idx === 0 ? ' open' : '';
        $rows_html .= sprintf(
            '<details class="vg-faq-item"%1$s><summary class="vg-faq-question">%2$s</summary><div class="vg-faq-answer"><p>%3$s</p></div></details>',
            $open_attr,
            esc_html($qa['q']),
            esc_html($qa['a'])
        );
    }

    return sprintf(
        '<section class="vg-faq-section vg-curated-faq" id="vg-curated-faq" aria-label="Frequently Asked Questions">'
        . '<div class="vg-faq-header">'
        . '<span class="vg-faq-kicker">Verified Field Answers</span>'
        . '<h3 class="vg-faq-heading">Frequently Asked Questions</h3>'
        . '</div>'
        . '<div class="vg-faq-list">%s</div>'
        . '</section>',
        $rows_html
    );
}

/**
 * Appends the companion Markdown FAQ accordion on non-Guide-Shell pages
 * when a legacy DB page lacks an authored FAQ block, maintaining 100% visible-to-schema parity.
 */
function vg_inject_curated_faq_on_non_guide_pages(string $content): string
{
    if (function_exists('is_admin') && is_admin()) {
        return $content;
    }

    if (! empty($GLOBALS['vg_rendering_guide_shell'])) {
        return $content;
    }

    $uri_path = function_exists('vg_get_current_uri_path') ? vg_get_current_uri_path() : '';
    if ($uri_path === '' && function_exists('get_post')) {
        $post = get_post();
        if ($post instanceof WP_Post) {
            if (function_exists('get_page_uri')) {
                $uri_path = trim((string) get_page_uri($post), '/');
            }
            if ($uri_path === '' && ! empty($post->post_name)) {
                $uri_path = trim((string) $post->post_name, '/');
            }
        }
    }
    if ($uri_path === '' && isset($_SERVER['REQUEST_URI'])) {
        $parsed_path = parse_url((string) $_SERVER['REQUEST_URI'], PHP_URL_PATH);
        if (is_string($parsed_path)) {
            $uri_path = trim($parsed_path, '/');
        }
    }

    if ($uri_path === '') {
        return $content;
    }

    $faq_html = vg_render_curated_faq_accordion($uri_path, $content);
    if ($faq_html === '') {
        return $content;
    }

    return $content . "\n\n" . $faq_html;
}
if (function_exists('add_filter')) {
    add_filter('the_content', 'vg_inject_curated_faq_on_non_guide_pages', 30);
}

/**
 * Single-Source-of-Truth FAQPage Schema.org generator.
 * Extracts Q&As exclusively from the page's visible authored HTML or companion repository
 * Markdown guide (zero duplicated PHP FAQ arrays, zero hidden FAQPage JSON-LD).
 */
function vg_get_page_faq_schema(string $uri_path, string $current_url): ?array
{
    $raw_qas = null;

    $post = null;
    if (function_exists('get_queried_object')) {
        $candidate = get_queried_object();
        if ($candidate instanceof WP_Post) {
            $post = $candidate;
        }
    }
    if ($post === null && function_exists('get_post')) {
        $candidate = get_post();
        if ($candidate instanceof WP_Post) {
            $post = $candidate;
        }
    }
    if ($post instanceof WP_Post) {
        $authored_html = is_string($post->post_content) ? $post->post_content : '';
        $extracted = vg_extract_authored_faq_items_from_html($authored_html);
        if (! empty($extracted)) {
            $raw_qas = $extracted;
        } else {
            // Keep 100% visible-to-schema parity with vg_render_curated_faq_accordion():
            // legacy DB pages with 0 authored Q&As read companion Markdown FAQs.
            $supplement = vg_get_repository_markdown_faq_items_by_uri($uri_path);
            if (empty($supplement) && function_exists('vg_try_load_repository_markdown_guide')) {
                $repo_html = vg_try_load_repository_markdown_guide($post);
                if ($repo_html !== '') {
                    $supplement = vg_extract_authored_faq_items_from_html($repo_html);
                }
            }
            if (! empty($supplement)) {
                $raw_qas = $supplement;
            }
        }
    }

    if ($raw_qas === null) {
        $repo_qas = vg_get_repository_markdown_faq_items_by_uri($uri_path);
        if (! empty($repo_qas)) {
            $raw_qas = $repo_qas;
        }
    }

    if (empty($raw_qas)) {
        return null;
    }

    $questions = [];
    foreach ($raw_qas as $item) {
        $questions[] = [
            '@type'          => 'Question',
            'name'           => $item['q'],
            'acceptedAnswer' => [
                '@type' => 'Answer',
                'text'  => $item['a'],
            ],
        ];
    }

    return [
        '@type'      => 'FAQPage',
        '@id'        => "{$current_url}#faq",
        'isPartOf'   => ['@id' => "{$current_url}#webpage"],
        'mainEntity' => $questions,
    ];
}

/**
 * Authoritative WebApplication Schema.org generator for interactive travel toolkits.
 */
function vg_get_page_webapplication_schema(string $uri_path, string $current_url): ?array
{
    $slug = trim(basename($uri_path), '/');
    $webapp_registry = [
        'vietnam-travel-cost' => [
            'name'                => 'Vietnam Travel Cost Calculator',
            'description'         => 'Interactive budget calculator for Vietnam travel with benchmark 5-currency conversion (USD, VND, EUR, GBP, AUD) across 3 spending tiers (Backpacker, Mid-Range, Luxury) and route presets.',
            'applicationCategory' => 'TravelApplication',
            'featureList'         => [
                '5-currency benchmark exchange conversion (USD, VND, EUR, GBP, AUD)',
                'Itemized expense breakdown for accommodation, transport, meals, and activities',
                '3 traveler spending tiers (Backpacker, Mid-Range, Luxury)',
                '1-click formatted clipboard summary export',
                'URL state persistence and local storage synchronization',
            ],
        ],
        'vietnam-evisa' => [
            'name'                => 'Vietnam Visa Requirement & Exemption Checker',
            'description'         => 'Interactive nationality-based visa requirements, 45-day unilateral exemption rules (24 countries under Resolutions 44/NQ-CP & 229/NQ-CP), and official 90-day e-visa validation engine across 83 international checkpoints (Resolutions 127/NQ-CP & 389/NQ-CP).',
            'applicationCategory' => 'TravelApplication',
            'featureList'         => [
                'Instant nationality lookup covering 54+ countries and 83 border checkpoints',
                '45-day unilateral exemption (24 countries under Resolutions 44/NQ-CP & 229/NQ-CP) vs 30-day & 90-day bilateral exemption status indicator',
                '6-month passport validity expiration calculator',
                '83 official international checkpoint gate inspector under Resolutions 127/NQ-CP & 389/NQ-CP',
                'Official government immigration portal link shield (evisa.gov.vn & thithucdientu.gov.vn)',
            ],
        ],
        'best-time-to-visit-vietnam' => [
            'name'                => 'Vietnam Weather & Regional Season Matrix',
            'description'         => 'Interactive month-by-month regional climate matrix across North, Central, and South Vietnam with monsoon, Beaufort Force 6 maritime suspension, and 2026–2027 Tet holiday indicators.',
            'applicationCategory' => 'TravelApplication',
            'featureList'         => [
                '12-month climate navigator across Northern, Central, and Southern Vietnam',
                'Regional rainfall, temperature, and sea swimming conditions',
                'Mountain elevation temperature drop calculator',
                'Seasonal weather risk radar, Beaufort Force 6 maritime cruise rules, and 2026–2027 Tet holiday ledger',
            ],
        ],
        'vietnam-first-trip-planning-checklist' => [
            'name'                => 'Vietnam Route Packing & Preparation Checklist',
            'description'         => 'Interactive 24-item travel preparation checklist covering official documents, electronics, clothing, medical essentials, and motorbike gear with browser state persistence.',
            'applicationCategory' => 'TravelApplication',
            'featureList'         => [
                '24 curated logistics and packing items with contextual explanations',
                'Category filters for Documents, Electronics, Clothing, Medical, and Motorbike gear',
                'Progress counter with completion status badge',
                'Browser localStorage state persistence across sessions',
                'Reset and completion management controls',
            ],
        ],
        'vietnam-airport-arrival-checklist' => [
            'name'                => 'Vietnam Gateway Airport Navigator & Scam Shield',
            'description'         => 'Interactive terminal transit guide, verified Grab pickup bay locators, and metered taxi/bus/metro fare estimators across 9 gateway airports (HAN, SGN, DAD, CXR, PQC, HUI, DLI, VDH, HPH).',
            'applicationCategory' => 'TravelApplication',
            'featureList'         => [
                'Terminal-to-curb arrival navigation for 9 gateway airports (HAN, SGN including Terminal T3, DAD, CXR, PQC, HUI, DLI, VDH, HPH)',
                'Verified Grab pickup island lanes and driver verification protocols',
                'Official metered taxi fleet brands and dispatch queue locations',
                'Zone-based transit cost and duration estimator to central city districts',
                'Common airport scam shields and arrival cash ATM guide',
            ],
        ],
        'itineraries' => [
            'name'                => 'Vietnam Interactive Itinerary Finder & Route Matcher',
            'description'         => 'Filterable route catalog matching traveler styles, duration (7d, 10d, 14d, 21d), and arrival gateways with zero wasted transit days.',
            'applicationCategory' => 'TravelApplication',
            'featureList'         => [
                'Duration filters for 7-day, 10-day, 14-day, and 21-day routes',
                'Travel pace and style filters (Classic, Slow Travel, Adventure, Beach)',
                'Gateway arrival filters for Hanoi and Ho Chi Minh City',
                'Step-by-step route highlights and seasonal booking recommendations',
            ],
        ],
    ];

    if (! isset($webapp_registry[$slug])) {
        return null;
    }

    $app = $webapp_registry[$slug];

    return [
        '@type'               => 'WebApplication',
        '@id'                 => "{$current_url}#webapp",
        'name'                => $app['name'],
        'description'         => $app['description'],
        'url'                 => $current_url,
        'applicationCategory' => $app['applicationCategory'],
        'operatingSystem'     => 'All',
        'browserRequirements' => 'Requires JavaScript. Supports all modern browsers.',
        'offers'              => [
            '@type'         => 'Offer',
            'price'         => '0',
            'priceCurrency' => 'USD',
            'category'      => 'Free Travel Planning Software',
        ],
        'featureList'         => $app['featureList'],
        'provider'            => [
            '@type' => 'Organization',
            'name'  => 'VietnamGuide.net',
            'url'   => function_exists('home_url') ? untrailingslashit(home_url()) . '/' : 'https://vietnamguide.net/',
        ],
        'isPartOf'            => [
            '@id' => "{$current_url}#webpage",
        ],
    ];
}

add_filter('rank_math/json_ld', 'vg_rich_travel_schema_filter', 100, 2);

/**
 * Normalize serialized Rank Math JSON-LD <script> blocks (or raw JSON strings) after Rank Math's
 * internal Helper::sanitize_schema_values() runs at rank_math/head priority 90, restoring unescaped
 * '&' entities and native JSON booleans, integers, and floats.
 */
function vg_normalize_serialized_json_ld_html(string $html): string
{
    $trimmed = trim($html);
    if ($trimmed === '') {
        return $html;
    }

    if (str_contains($html, 'application/ld+json')) {
        $normalized = preg_replace_callback(
            '/(<script\b[^>]*type=["\']application\/ld\+json["\'][^>]*>)(.*?)(<\/script>)/is',
            static function (array $m): string {
                $rawJson = trim($m[2]);
                if ($rawJson === '') {
                    return $m[0];
                }
                $decoded = json_decode($rawJson, true);
                if (! is_array($decoded) || json_last_error() !== JSON_ERROR_NONE) {
                    return $m[0];
                }
                $cleaned = vg_schema_clean_data($decoded);
                $encoded = function_exists('wp_json_encode')
                    ? wp_json_encode($cleaned, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG)
                    : json_encode($cleaned, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG);
                if (! is_string($encoded) || $encoded === '') {
                    return $m[0];
                }
                return $m[1] . $encoded . $m[3];
            },
            $html
        );
        return is_string($normalized) ? $normalized : $html;
    }

    if (str_starts_with($trimmed, '{') || str_starts_with($trimmed, '[')) {
        $decoded = json_decode($trimmed, true);
        if (is_array($decoded) && json_last_error() === JSON_ERROR_NONE) {
            $cleaned = vg_schema_clean_data($decoded);
            $encoded = function_exists('wp_json_encode')
                ? wp_json_encode($cleaned, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG)
                : json_encode($cleaned, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG);
            if (is_string($encoded) && $encoded !== '') {
                return $encoded;
            }
        }
    }

    return $html;
}

$GLOBALS['vg_rm_json_ld_ob_level'] = null;

add_action('rank_math/head', static function (): void {
    ob_start();
    $GLOBALS['vg_rm_json_ld_ob_level'] = ob_get_level();
}, 89);

add_action('rank_math/head', static function (): void {
    $expectedLevel = $GLOBALS['vg_rm_json_ld_ob_level'] ?? null;
    if ($expectedLevel !== null && ob_get_level() === $expectedLevel) {
        $GLOBALS['vg_rm_json_ld_ob_level'] = null;
        $buffered = ob_get_clean();
        if (is_string($buffered) && $buffered !== '') {
            echo vg_normalize_serialized_json_ld_html($buffered);
        }
    }
}, 91);

add_filter('rank_math/schema/json_ld/output', static function ($output) {
    if (! is_string($output)) {
        return $output;
    }
    return vg_normalize_serialized_json_ld_html($output);
}, 99);

