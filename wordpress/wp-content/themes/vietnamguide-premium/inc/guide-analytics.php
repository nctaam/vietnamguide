<?php
/**
 * VietnamGuide Unified Analytics & Toolkit Engagement Telemetry Engine
 * 
 * Provides reliable GA4 measurement, privacy-first defaults, and deep interaction
 * event tracking across all 6 interactive decision toolkits.
 *
 * @package VietnamGuide
 */

if (! defined('ABSPATH')) {
    exit;
}

/**
 * Retrieve the active GA4 Measurement ID from wp-config constant, theme option,
 * or Site Kit settings.
 *
 * @return string Measurement ID (e.g., 'G-XXXXXXXXXX') or empty string if not configured.
 */
function vg_get_ga4_measurement_id(): string
{
    // 1. Explicit constant in wp-config.php (highest priority)
    if (defined('VG_GA4_MEASUREMENT_ID') && is_string(VG_GA4_MEASUREMENT_ID) && VG_GA4_MEASUREMENT_ID !== '') {
        $id = trim(VG_GA4_MEASUREMENT_ID);
        if (preg_match('/^G-[A-Za-z0-9]+$/', $id)) {
            return $id;
        }
    }

    // 2. WordPress option 'vg_ga4_measurement_id'
    $opt_id = get_option('vg_ga4_measurement_id', '');
    if (is_string($opt_id) && $opt_id !== '') {
        $opt_id = trim($opt_id);
        if (preg_match('/^G-[A-Za-z0-9]+$/', $opt_id)) {
            return $opt_id;
        }
    }

    // 3. Fallback to Google Site Kit option if connected
    $sk_settings = get_option('googlesitekit_analytics-4_settings');
    if (is_array($sk_settings) && ! empty($sk_settings['measurementID'])) {
        $sk_id = trim((string) $sk_settings['measurementID']);
        if (preg_match('/^G-[A-Za-z0-9]+$/', $sk_id)) {
            return $sk_id;
        }
    }

    return '';
}

/**
 * Output Google Analytics 4 tracking script and client-side event bus in <head>.
 */
add_action('wp_head', static function (): void {
    $measurement_id = vg_get_ga4_measurement_id();
    $has_ga4 = ($measurement_id !== '');
    ?>
    <script>
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function(){dataLayer.push(arguments);};
    window.__vgAnalytics = {
        ga4Active: <?php echo $has_ga4 ? 'true' : 'false'; ?>,
        measurementId: '<?php echo esc_js($measurement_id); ?>',
        events: []
    };
    window.vgTrack = function(eventName, eventParams) {
        eventParams = eventParams || {};
        eventParams.timestamp = new Date().toISOString();
        window.__vgAnalytics.events.push({ name: eventName, params: eventParams });
        if (window.__vgAnalytics.ga4Active && typeof window.gtag === 'function') {
            window.gtag('event', eventName, eventParams);
        }
        document.dispatchEvent(new CustomEvent('vg:telemetry', {
            detail: { event: eventName, params: eventParams }
        }));
    };
    </script>
    <?php if ($has_ga4) : ?>
    <!-- Google Analytics 4 (VietnamGuide Telemetry) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=<?php echo esc_attr($measurement_id); ?>"></script>
    <script>
    gtag('js', new Date());
    gtag('config', '<?php echo esc_js($measurement_id); ?>', {
        anonymize_ip: true,
        cookie_flags: 'SameSite=None;Secure'
    });
    </script>
    <?php endif; ?>
    <?php
}, 2);

/**
 * Output Mobile QR Transfer Modal and global bridge in footer (only on interactive toolkit pages).
 */
add_action('wp_footer', static function (): void {
    if (function_exists('wp_style_is') && ! wp_style_is('vietnamguide-toolkit-core', 'enqueued') && ! wp_style_is('vietnamguide-toolkit-core', 'done')) {
        return;
    }
    ?>
    <div id="vg-qr-modal" class="vg-qr-modal" role="dialog" aria-modal="true" aria-labelledby="vg-qr-modal-title" hidden>
        <div class="vg-qr-backdrop" data-vg-qr-close></div>
        <div class="vg-qr-card">
            <div class="vg-qr-header">
                <h3 class="vg-qr-title" id="vg-qr-modal-title"><?php esc_html_e('Open on your phone', 'vietnamguide-premium'); ?></h3>
                <button type="button" class="vg-qr-close" data-vg-qr-close aria-label="<?php esc_attr_e('Close QR dialog', 'vietnamguide-premium'); ?>">&times;</button>
            </div>
            <div class="vg-qr-body">
                <div class="vg-qr-img-wrap">
                    <img class="vg-qr-img" id="vg-qr-code-img" src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'/%3E" alt="<?php esc_attr_e('QR code to open this plan on your phone', 'vietnamguide-premium'); ?>" width="180" height="180" decoding="async" />
                </div>
                <p class="vg-qr-desc"><?php esc_html_e('Scan with your phone camera to open this plan.', 'vietnamguide-premium'); ?></p>
                <div class="vg-qr-actions">
                    <button type="button" class="vg-qr-copy-btn" id="vg-qr-copy-btn"><?php esc_html_e('Copy link', 'vietnamguide-premium'); ?></button>
                </div>
            </div>
        </div>
    </div>
    <script>
    (function () {
        'use strict';
        var prevQrFocus = null;
        window.vgOpenQrModal = function (url, title) {
            var modal = document.getElementById('vg-qr-modal');
            if (!modal) return;
            prevQrFocus = document.activeElement;
            var titleEl = document.getElementById('vg-qr-modal-title');
            if (titleEl && title) {
                titleEl.textContent = title;
            }
            var qrImg = document.getElementById('vg-qr-code-img');
            if (qrImg) {
                var encoded = encodeURIComponent(url || window.location.href);
                qrImg.src = 'https://api.qrserver.com/v1/create-qr-code/?size=200x200&margin=8&data=' + encoded;
            }
            modal.setAttribute('data-target-url', url || window.location.href);
            modal.removeAttribute('hidden');
            modal.style.display = 'flex';
            document.body.style.overflow = 'hidden';
            var closeBtn = modal.querySelector('.vg-qr-close');
            if (closeBtn) closeBtn.focus();
        };

        function closeQrModal() {
            var modal = document.getElementById('vg-qr-modal');
            if (modal) {
                modal.style.display = 'none';
                modal.setAttribute('hidden', '');
                document.body.style.overflow = '';
            }
            if (prevQrFocus && typeof prevQrFocus.focus === 'function') {
                prevQrFocus.focus();
                prevQrFocus = null;
            }
        }

        document.addEventListener('click', function (e) {
            if (e.target && e.target.hasAttribute('data-vg-qr-close')) {
                closeQrModal();
            }
        });

        document.addEventListener('keydown', function (e) {
            var modal = document.getElementById('vg-qr-modal');
            if (!modal || modal.hasAttribute('hidden')) {
                return;
            }
            if (e.key === 'Escape') {
                e.preventDefault();
                closeQrModal();
                return;
            }
            if (e.key === 'Tab') {
                var focusables = modal.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
                if (focusables.length > 0) {
                    var first = focusables[0];
                    var last = focusables[focusables.length - 1];
                    if (e.shiftKey && document.activeElement === first) {
                        e.preventDefault();
                        last.focus();
                    } else if (!e.shiftKey && document.activeElement === last) {
                        e.preventDefault();
                        first.focus();
                    }
                }
            }
        });

        function fallbackCopyQrLink(text, onDone) {
            try {
                var ta = document.createElement('textarea');
                ta.value = text;
                ta.setAttribute('readonly', '');
                ta.style.position = 'fixed';
                ta.style.opacity = '0';
                document.body.appendChild(ta);
                ta.select();
                document.execCommand('copy');
                document.body.removeChild(ta);
                if (onDone) onDone();
            } catch (err) {}
        }

        var copyBtn = document.getElementById('vg-qr-copy-btn');
        if (copyBtn) {
            var qrCopyTimer = null;
            copyBtn.addEventListener('click', function () {
                var modal = document.getElementById('vg-qr-modal');
                var targetUrl = (modal && modal.getAttribute('data-target-url')) || window.location.href;
                var showCopied = function () {
                    copyBtn.textContent = 'Link copied';
                    if (qrCopyTimer) clearTimeout(qrCopyTimer);
                    qrCopyTimer = setTimeout(function () { copyBtn.textContent = 'Copy link'; qrCopyTimer = null; }, 2200);
                };
                if (navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(targetUrl).then(showCopied).catch(function () {
                        fallbackCopyQrLink(targetUrl, showCopied);
                    });
                } else {
                    fallbackCopyQrLink(targetUrl, showCopied);
                }
            });
        }
    })();
    </script>
    <?php
}, 20);

/**
 * Output sitewide telemetry listeners and cache-safe REST newsletter/contact form AJAX bridge.
 */
add_action('wp_footer', static function (): void {
    ?>
    <script>
    (function () {
        'use strict';
        function track(name, params) {
            if (typeof window.vgTrack === 'function') {
                window.vgTrack(name, params || {});
            }
        }
        try {
            if (document.referrer) {
                var refHost = new URL(document.referrer).hostname.replace(/^www\./, '').toLowerCase();
                var aiHosts = ['chatgpt.com', 'chat.openai.com', 'perplexity.ai', 'claude.ai', 'copilot.microsoft.com', 'gemini.google.com'];
                if (aiHosts.indexOf(refHost) !== -1) {
                    track('ai_referral_landing', { source: refHost, path: window.location.pathname });
                }
            }
        } catch (err) {}
        document.addEventListener('click', function (e) {
            var target = e.target;
            if (!target || !target.closest) { return; }
            var eventEl = target.closest('[data-vg-event]');
            if (eventEl) {
                track(eventEl.getAttribute('data-vg-event'), {
                    href: eventEl.getAttribute('href') || '',
                    label: (eventEl.textContent || '').trim().slice(0, 80)
                });
            }
            if (target.closest('[data-vg-copy-link]')) {
                track('copy_link', { path: window.location.pathname });
            }
            if (target.closest('[data-vg-print]')) {
                track('print_guide', { path: window.location.pathname });
            }
            var linkEl = target.closest('a[href^="http"]');
            if (linkEl && linkEl.hostname && linkEl.hostname !== window.location.hostname) {
                track('outbound_click', {
                    host: linkEl.hostname,
                    url: linkEl.href.slice(0, 200),
                    path: window.location.pathname
                });
            }
        });
        function setFormStatus(form, message, isError) {
            var box = form.querySelector('.vg-conversion-status');
            if (!box) {
                box = document.createElement('div');
                box.className = 'vg-conversion-status';
                box.setAttribute('aria-live', 'polite');
                form.appendChild(box);
            }
            box.hidden = false;
            box.className = 'vg-conversion-status vg-conversion-alert' + (isError ? ' vg-conversion-alert--error' : ' vg-conversion-alert--success');
            box.setAttribute('role', isError ? 'alert' : 'status');
            box.textContent = message;
        }
        document.addEventListener('submit', function (e) {
            var form = e.target;
            if (!form || !form.matches || typeof window.fetch !== 'function') { return; }
            var isNewsletter = form.matches('form[data-vg-newsletter-form]');
            var isContact = form.matches('form[data-vg-contact-form]');
            if (!isNewsletter && !isContact) { return; }
            e.preventDefault();
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.setAttribute('aria-busy', 'true');
            }
            var endpoint = isNewsletter ? '/wp-json/vietnamguide/v1/subscribe' : '/wp-json/vietnamguide/v1/contact';
            var payload = isNewsletter
                ? {
                    email: (form.querySelector('[name="vg_subscriber_email"]') || {}).value || '',
                    website: (form.querySelector('[name="vg_hp_website"]') || {}).value || '',
                    source: (form.querySelector('[name="vg_source_path"]') || {}).value || window.location.pathname
                }
                : {
                    name: (form.querySelector('[name="vg_contact_name"]') || {}).value || '',
                    email: (form.querySelector('[name="vg_contact_email"]') || {}).value || '',
                    topic: (form.querySelector('[name="vg_contact_topic"]') || {}).value || 'route_correction',
                    message: (form.querySelector('[name="vg_contact_message"]') || {}).value || '',
                    company: (form.querySelector('[name="vg_hp_company"]') || {}).value || ''
                };
            window.fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            })
                .then(function (res) {
                    return res.json().then(function (data) { return { ok: res.ok, data: data }; });
                })
                .then(function (result) {
                    if (result.ok && result.data && result.data.ok) {
                        setFormStatus(
                            form,
                            isNewsletter
                                ? 'Subscribed. You are on the list for our next monthly update.'
                                : 'Message sent. Our team will review your note.',
                            false
                        );
                        if (isNewsletter) {
                            track('newsletter_submit', { source: payload.source });
                        } else {
                            track('contact_submit', { topic: payload.topic });
                        }
                        form.reset();
                    } else {
                        var errMsg = (result.data && result.data.status === 'rate_limited')
                            ? 'Too many attempts. Please wait a few minutes and try again.'
                            : (isNewsletter
                                ? 'Please enter a valid email address and try again.'
                                : 'Please enter a valid email address and a message of at least 10 characters.');
                        setFormStatus(form, errMsg, true);
                    }
                })
                .catch(function () {
                    setFormStatus(form, 'Network error. Please try again in a moment.', true);
                })
                .finally(function () {
                    if (submitBtn) {
                        submitBtn.disabled = false;
                        submitBtn.removeAttribute('aria-busy');
                    }
                });
        });
    })();
    </script>
    <?php
}, 20);
