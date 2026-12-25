<?php
if (! defined('ABSPATH')) {
    exit;
}
$footer_data = vg_homepage_data();
?>
<footer class="vg-site-footer">
    <div class="vg-site-footer__inner">
        <div class="vg-site-footer__brand">
            <a class="vg-wordmark" href="<?php echo esc_url(home_url('/')); ?>">VietnamGuide.net</a>
            <p><?php esc_html_e('Independent travel guides for Vietnam.', 'vietnamguide-premium'); ?></p>
        </div>
        <nav class="vg-site-footer__col" aria-label="<?php esc_attr_e('Footer navigation', 'vietnamguide-premium'); ?>">
            <span class="vg-footer-heading"><?php esc_html_e('Explore', 'vietnamguide-premium'); ?></span>
            <?php
            wp_nav_menu([
                'theme_location' => 'footer',
                'container'      => false,
                'menu_class'     => 'vg-footer-links',
                'fallback_cb'    => static function () use ($footer_data): void {
                    echo '<ul class="vg-footer-links">';
                    foreach ($footer_data['navigation'] as $item) {
                        printf(
                            '<li><a href="%1$s">%2$s</a></li>',
                            esc_url($item['url']),
                            esc_html($item['label'])
                        );
                    }
                    echo '</ul>';
                },
            ]);
            ?>
        </nav>
        <nav class="vg-site-footer__col" aria-label="<?php esc_attr_e('Top Vietnam destinations', 'vietnamguide-premium'); ?>">
            <span class="vg-footer-heading"><?php esc_html_e('Top Destinations', 'vietnamguide-premium'); ?></span>
            <ul class="vg-footer-links">
                <li><a href="<?php echo esc_url(vg_home_url('destinations/hanoi-travel-guide')); ?>"><?php esc_html_e('Hanoi', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('destinations/ho-chi-minh-city-travel-guide')); ?>"><?php esc_html_e('Ho Chi Minh City', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('destinations/ha-long-bay-travel-guide')); ?>"><?php esc_html_e('Ha Long Bay', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('destinations/da-nang-travel-guide')); ?>"><?php esc_html_e('Da Nang', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('destinations/hoi-an-ancient-town-guide')); ?>"><?php esc_html_e('Hoi An', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('destinations/phu-quoc-travel-guide')); ?>"><?php esc_html_e('Phu Quoc', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('destinations/ninh-binh-travel-guide')); ?>"><?php esc_html_e('Ninh Binh', 'vietnamguide-premium'); ?></a></li>
            </ul>
        </nav>
        <nav class="vg-site-footer__col" aria-label="<?php esc_attr_e('Essential planning guides', 'vietnamguide-premium'); ?>">
            <span class="vg-footer-heading"><?php esc_html_e('Essential Guides', 'vietnamguide-premium'); ?></span>
            <ul class="vg-footer-links">
                <li><a href="<?php echo esc_url(vg_home_url('plan/vietnam-travel-guide')); ?>"><?php esc_html_e('First-Timer Guide', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('plan/vietnam-evisa')); ?>"><?php esc_html_e('Vietnam E-Visa', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('plan/vietnam-travel-cost')); ?>"><?php esc_html_e('Travel Costs', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('plan/money-cash-cards-atms')); ?>"><?php esc_html_e('Money & ATMs', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('plan/best-time-to-visit-vietnam')); ?>"><?php esc_html_e('Best Time to Visit', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('plan/safety-scams-vietnam')); ?>"><?php esc_html_e('Safety & Scams', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('plan/sim-esim-vietnam')); ?>"><?php esc_html_e('SIM & eSIM', 'vietnamguide-premium'); ?></a></li>
            </ul>
        </nav>
        <nav class="vg-site-footer__col" aria-label="<?php esc_attr_e('Editorial standards and legal', 'vietnamguide-premium'); ?>">
            <span class="vg-footer-heading"><?php esc_html_e('About & Policies', 'vietnamguide-premium'); ?></span>
            <ul class="vg-footer-links vg-footer-links--legal">
                <li><a href="<?php echo esc_url(vg_home_url('about')); ?>"><?php esc_html_e('About', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('contact')); ?>"><?php esc_html_e('Contact', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('newsletter')); ?>"><?php esc_html_e('Newsletter', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('privacy-policy')); ?>"><?php esc_html_e('Privacy policy', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('terms-of-service')); ?>"><?php esc_html_e('Terms of service', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('affiliate-disclosure')); ?>"><?php esc_html_e('Affiliate disclosure', 'vietnamguide-premium'); ?></a></li>
                <li><a href="<?php echo esc_url(vg_home_url('source-update-policy')); ?>"><?php esc_html_e('Source & update policy', 'vietnamguide-premium'); ?></a></li>
            </ul>
        </nav>
    </div>
    <p class="vg-site-footer__copyright">
        &copy; <?php echo esc_html(wp_date('Y')); ?> VietnamGuide.net
    </p>
</footer>
<button class="vg-back-to-top" type="button" aria-label="<?php esc_attr_e('Back to top', 'vietnamguide-premium'); ?>" data-vg-back-to-top>
    <span aria-hidden="true">&uarr;</span>
</button>
<div id="vg-cookie-consent" class="vg-cookie-banner" role="dialog" aria-label="<?php esc_attr_e('Cookie and privacy notice', 'vietnamguide-premium'); ?>" aria-describedby="vg-cookie-desc" hidden>
    <div class="vg-cookie-banner__inner">
        <p id="vg-cookie-desc" class="vg-cookie-banner__text">
            <?php esc_html_e('We use cookies for basic site features, analytics, and ads. See our', 'vietnamguide-premium'); ?>
            <a href="<?php echo esc_url(vg_home_url('privacy-policy')); ?>" class="vg-cookie-banner__link"><?php esc_html_e('Privacy Policy', 'vietnamguide-premium'); ?></a>.
        </p>
        <div class="vg-cookie-banner__actions">
            <button id="vg-cookie-accept" type="button" class="vg-cookie-banner__btn vg-cookie-banner__btn--accept">
                <?php esc_html_e('Accept all', 'vietnamguide-premium'); ?>
            </button>
            <button id="vg-cookie-decline" type="button" class="vg-cookie-banner__btn vg-cookie-banner__btn--decline">
                <?php esc_html_e('Essential only', 'vietnamguide-premium'); ?>
            </button>
        </div>
    </div>
</div>
<script>
(function() {
    document.addEventListener('click', function(e) {
        var btn = e.target && e.target.closest ? e.target.closest('[data-vg-print]') : null;
        if (btn && !e._vgPrinted && !btn.hasAttribute('onclick') && typeof window.print === 'function') {
            e._vgPrinted = true;
            window.print();
        }
    });
    try {
        var consent = localStorage.getItem('vg_cookie_consent');
        var b = document.getElementById('vg-cookie-consent');
        function syncCookieOffset() {
            if (b && !b.hasAttribute('hidden') && !b.hasAttribute('data-vg-closing') && b.offsetHeight > 0) {
                document.documentElement.style.setProperty('--vg-cookie-offset', (b.offsetHeight + 16) + 'px');
            } else {
                document.documentElement.style.removeProperty('--vg-cookie-offset');
            }
        }
        if (b) { b.style.display = 'none'; b.setAttribute('hidden', ''); }
        if (!consent && b) {
            b.removeAttribute('hidden');
            b.style.display = 'block';
            syncCookieOffset();
            document.dispatchEvent(new CustomEvent('vg:banner-shown'));
            window.addEventListener('resize', syncCookieOffset, { passive: true });
            var acceptBtn = document.getElementById('vg-cookie-accept');
            var declineBtn = document.getElementById('vg-cookie-decline');
            function closeBanner() {
                if (b.hasAttribute('data-vg-closing')) return;
                var hadFocus = document.activeElement && b.contains(document.activeElement);
                b.setAttribute('data-vg-closing', '1');
                document.documentElement.style.removeProperty('--vg-cookie-offset');
                document.dispatchEvent(new CustomEvent('vg:banner-closed'));
                b.style.opacity = '0';
                b.style.transform = 'translateY(16px)';
                if (hadFocus) {
                    var mainEl = document.getElementById('main');
                    if (mainEl && typeof mainEl.focus === 'function') {
                        mainEl.focus({ preventScroll: true });
                    }
                }
                setTimeout(function() {
                    b.style.display = 'none';
                    b.setAttribute('hidden', '');
                    b.removeAttribute('data-vg-closing');
                    document.dispatchEvent(new CustomEvent('vg:banner-closed'));
                }, 300);
            }
            if (acceptBtn) {
                acceptBtn.addEventListener('click', function() {
                    localStorage.setItem('vg_cookie_consent', 'accepted');
                    if (typeof gtag === 'function') {
                        gtag('consent', 'update', {
                            'ad_storage': 'granted',
                            'ad_user_data': 'granted',
                            'ad_personalization': 'granted',
                            'analytics_storage': 'granted'
                        });
                    }
                    document.dispatchEvent(new CustomEvent('vg:consent', { detail: { status: 'accepted' } }));
                    closeBanner();
                });
            }
            if (declineBtn) {
                declineBtn.addEventListener('click', function() {
                    localStorage.setItem('vg_cookie_consent', 'declined');
                    if (typeof gtag === 'function') {
                        gtag('consent', 'update', {
                            'ad_storage': 'denied',
                            'ad_user_data': 'denied',
                            'ad_personalization': 'denied',
                            'analytics_storage': 'denied'
                        });
                    }
                    document.dispatchEvent(new CustomEvent('vg:consent', { detail: { status: 'declined' } }));
                    closeBanner();
                });
            }
            document.addEventListener('keydown', function(e) {
                if (e.key === 'Escape' && !e.defaultPrevented && b && !b.hasAttribute('hidden') && !b.hasAttribute('data-vg-closing')) {
                    var openOverlay = document.querySelector('#vg-qr-modal:not([hidden]), #vg-dispatch-lightbox:not([hidden]), #vg-dock-popover:not([hidden]), .vg-primary-navigation.is-open');
                    if (!openOverlay) {
                        closeBanner();
                    }
                }
            });
        }
    } catch(e) {}
})();
</script>
<?php wp_footer(); ?>
</body>
</html>
