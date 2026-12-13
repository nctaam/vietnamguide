/**
 * VietnamGuide Interactive Itinerary Finder (toolkit-itinerary-finder.js)
 */
(function () {
    'use strict';
    function init() {
// Resilient safe storage helpers with localStorage fallback
        function getSafeStorage(key) {
            try {
                return sessionStorage.getItem(key) || localStorage.getItem(key);
            } catch(e) {
                try { return localStorage.getItem(key); } catch(e2) { return null; }
            }
        }

        function setSafeStorage(key, val) {
            try { sessionStorage.setItem(key, val); } catch(e) {}
            try { localStorage.setItem(key, val); } catch(e) {}
        }

        // Bidirectional URL query state synchronization
        function syncUrlParams(params) {
            if (!window.history || !window.history.replaceState) return;
            try {
                var url = new URL(window.location.href);
                Object.keys(params).forEach(function(k) {
                    if (params[k] !== undefined && params[k] !== null && params[k] !== '' && params[k] !== 'all') {
                        url.searchParams.set(k, params[k]);
                    } else {
                        url.searchParams.delete(k);
                    }
                });
                window.history.replaceState(null, '', url.toString());
            } catch(e) {}
        }

        function initItineraryFinder() {
            var root = document.getElementById('itinerary-finder');
            if (!root || root.hasAttribute('data-vg-initialized')) return;
            root.setAttribute('data-vg-initialized', 'true');

            var cards = root.querySelectorAll('.vg-finder-card');
            var countEl = root.querySelector('.vg-finder-count');
            var resetBtn = root.querySelector('.vg-finder-reset-btn');
            var emptyState = root.querySelector('.vg-finder-empty');
            var emptyResetBtn = root.querySelector('.vg-finder-empty-reset');
            var pills = root.querySelectorAll('.vg-finder-pill');
            var ariaStatus = document.getElementById('vg-finder-aria-status');

            var filters = {
                duration: 'all',
                style: 'all',
                gateway: 'all'
            };

            // Restore from URL query params first, then safe storage
            try {
                var urlParams = new URLSearchParams(window.location.search);
                var qDuration = urlParams.get('duration');
                if (qDuration) {
                    var validDurations = ['short', '7d', '10d', '14d', '21d'];
                    if (validDurations.indexOf(qDuration) !== -1) {
                        filters.duration = qDuration;
                    } else {
                        var numD = parseInt(qDuration, 10);
                        if (!isNaN(numD)) {
                            if (numD <= 5) filters.duration = 'short';
                            else if (numD <= 8) filters.duration = '7d';
                            else if (numD <= 12) filters.duration = '10d';
                            else if (numD <= 18) filters.duration = '14d';
                            else filters.duration = '21d';
                        }
                    }
                } else {
                    var savedDuration = parseInt(getSafeStorage('vg_user_duration'), 10);
                    if (!isNaN(savedDuration) && savedDuration) {
                        if (savedDuration <= 5) filters.duration = 'short';
                        else if (savedDuration <= 8) filters.duration = '7d';
                        else if (savedDuration <= 12) filters.duration = '10d';
                        else if (savedDuration <= 18) filters.duration = '14d';
                        else filters.duration = '21d';
                    }
                }

                var qStyle = urlParams.get('style');
                var validStyles = ['all', 'classic', 'slow', 'adventure', 'beach', 'culture', 'nature', 'food'];
                if (qStyle && validStyles.indexOf(qStyle) !== -1) {
                    if (qStyle === 'culture') filters.style = 'slow';
                    else if (qStyle === 'nature') filters.style = 'adventure';
                    else filters.style = qStyle;
                }

                var qGateway = urlParams.get('gateway');
                if (qGateway === 'hanoi' || qGateway === 'hcmc') {
                    filters.gateway = qGateway;
                } else {
                    var savedAirport = getSafeStorage('vg_user_airport');
                    if (savedAirport === 'HAN') filters.gateway = 'hanoi';
                    else if (savedAirport === 'SGN') filters.gateway = 'hcmc';
                }
            } catch(e) {}

            function syncPillUI() {
                for (var i = 0; i < pills.length; i++) {
                    var pill = pills[i];
                    var group = pill.getAttribute('data-group');
                    var val = pill.getAttribute('data-value');
                    var active = (filters[group] === val);
                    pill.classList.toggle('is-active', active);
                    pill.setAttribute('aria-pressed', active ? 'true' : 'false');
                }
            }

            function update(isInitial) {
                var visibleCount = 0;
                var hasActiveFilters = filters.duration !== 'all' || filters.style !== 'all' || filters.gateway !== 'all';

                for (var i = 0; i < cards.length; i++) {
                    var card = cards[i];
                    var cardDuration = card.getAttribute('data-duration');
                    var cardStyles = (card.getAttribute('data-styles') || '').split(',');
                    var cardGateway = card.getAttribute('data-gateway');

                    var durationMatch = (filters.duration === 'all') || (cardDuration === filters.duration);
                    var styleMatch = (filters.style === 'all') || (cardStyles.indexOf(filters.style) !== -1);
                    var gatewayMatch = (filters.gateway === 'all') || (cardGateway === 'both') || (cardGateway === filters.gateway);

                    if (durationMatch && styleMatch && gatewayMatch) {
                        card.hidden = false;
                        visibleCount++;
                    } else {
                        card.hidden = true;
                    }
                }

                if (countEl) {
                    countEl.textContent = visibleCount.toString();
                }

                if (resetBtn) {
                    resetBtn.hidden = !hasActiveFilters;
                }

                if (emptyState) {
                    emptyState.hidden = (visibleCount > 0);
                }

                if (ariaStatus) {
                    ariaStatus.textContent = 'Showing ' + visibleCount + (visibleCount === 1 ? ' itinerary matching your filters.' : ' itineraries matching your filters.');
                }

                // Sync URL query parameters on user interaction
                if (!isInitial) {
                    syncUrlParams({ duration: filters.duration, style: filters.style, gateway: filters.gateway });
                }

                // Update WhatsApp and Telegram share links dynamically
                var shareUrl = window.location.href;
                var shareMsg = 'Vietnam Travel Itineraries (' + (visibleCount > 0 ? visibleCount + (visibleCount === 1 ? ' route match' : ' route matches') : 'All routes') + '): ' + shareUrl;
                var waBtn = document.getElementById('vg-finder-share-wa');
                var tgBtn = document.getElementById('vg-finder-share-tg');
                if (waBtn) waBtn.href = 'https://api.whatsapp.com/send?text=' + encodeURIComponent(shareMsg);
                if (tgBtn) tgBtn.href = 'https://t.me/share/url?url=' + encodeURIComponent(shareUrl) + '&text=' + encodeURIComponent(shareMsg);

                // Telemetry dispatch
                if (!isInitial && typeof window.vgTrack === 'function') {
                    window.vgTrack('vg_itinerary_filter', {
                        duration: filters.duration,
                        style: filters.style,
                        gateway: filters.gateway,
                        results: visibleCount
                    });
                }
            }

            function resetAll() {
                filters.duration = 'all';
                filters.style = 'all';
                filters.gateway = 'all';
                syncUrlParams({ duration: 'all', style: 'all', gateway: 'all' });
                syncPillUI();
                update();
            }

            for (var i = 0; i < pills.length; i++) {
                (function (pill, idx) {
                    pill.addEventListener('click', function () {
                        var group = pill.getAttribute('data-group');
                        var value = pill.getAttribute('data-value');
                        if (!group || !value) return;

                        filters[group] = value;

                        // Save to safe storage for cross-tool continuity
                        try {
                            if (group === 'duration') {
                                var dMap = { '7d': 7, '10d': 10, '14d': 14, '21d': 21, 'short': 3 };
                                if (dMap[value]) setSafeStorage('vg_user_duration', dMap[value]);
                            } else if (group === 'gateway') {
                                if (value === 'hanoi') setSafeStorage('vg_user_airport', 'HAN');
                                else if (value === 'hcmc') setSafeStorage('vg_user_airport', 'SGN');
                            }
                        } catch(err) {}

                        var groupPills = root.querySelectorAll('.vg-finder-pill[data-group="' + group + '"]');
                        for (var j = 0; j < groupPills.length; j++) {
                            var p = groupPills[j];
                            var active = (p === pill);
                            p.classList.toggle('is-active', active);
                            p.setAttribute('aria-pressed', active ? 'true' : 'false');
                        }
                        update();
                    });

                    pill.addEventListener('keydown', function (e) {
                        var group = pill.getAttribute('data-group');
                        var groupPills = root.querySelectorAll('.vg-finder-pill[data-group="' + group + '"]');
                        var currentIdxInGroup = Array.prototype.indexOf.call(groupPills, pill);
                        var targetIdx = -1;

                        if (e.key === 'ArrowRight') targetIdx = (currentIdxInGroup + 1) % groupPills.length;
                        else if (e.key === 'ArrowLeft') targetIdx = (currentIdxInGroup - 1 + groupPills.length) % groupPills.length;

                        if (targetIdx !== -1) {
                            e.preventDefault();
                            groupPills[targetIdx].focus();
                            groupPills[targetIdx].click();
                        }
                    });
                })(pills[i], i);
            }

            if (resetBtn) {
                resetBtn.addEventListener('click', resetAll);
            }
            if (emptyResetBtn) {
                emptyResetBtn.addEventListener('click', resetAll);
            }

            function showToast(msg) {
                var toast = document.getElementById('vg-global-toast');
                if (!toast) {
                    toast = document.createElement('div');
                    toast.id = 'vg-global-toast';
                    toast.className = 'vg-toast';
                    toast.setAttribute('role', 'status');
                    toast.setAttribute('aria-live', 'polite');
                    document.body.appendChild(toast);
                }
                toast.textContent = msg;
                toast.classList.add('is-active');
                setTimeout(function () { toast.classList.remove('is-active'); }, 3000);
            }

            var shareLinkBtn = document.getElementById('vg-finder-share-link');
            if (shareLinkBtn) {
                shareLinkBtn.addEventListener('click', function () {
                    var url = window.location.href;
                    if (navigator.clipboard && navigator.clipboard.writeText) {
                        navigator.clipboard.writeText(url).then(function () {
                            showToast('Link copied to clipboard.');
                            if (typeof window.vgTrack === 'function') {
                                window.vgTrack('vg_share_plan', { tool: 'itinerary_finder', channel: 'copy_link' });
                            }
                        }).catch(function () {
                            fallbackCopy(url);
                        });
                    } else {
                        fallbackCopy(url);
                    }
                });
            }

            var waBtnEl = document.getElementById('vg-finder-share-wa');
            if (waBtnEl) {
                waBtnEl.addEventListener('click', function () {
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'itinerary_finder', channel: 'whatsapp' });
                    }
                });
            }

            var tgBtnEl = document.getElementById('vg-finder-share-tg');
            if (tgBtnEl) {
                tgBtnEl.addEventListener('click', function () {
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'itinerary_finder', channel: 'telegram' });
                    }
                });
            }

            var qrBtnEl = document.getElementById('vg-finder-share-qr');
            if (qrBtnEl) {
                qrBtnEl.addEventListener('click', function () {
                    if (typeof window.vgOpenQrModal === 'function') {
                        window.vgOpenQrModal(window.location.href, ((document.getElementById('itinerary-finder') && document.getElementById('itinerary-finder').getAttribute('data-vg-qr-title')) || 'Vietnam Route Itinerary'));
                    }
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'itinerary_finder', channel: 'qr_code' });
                    }
                });
            }

            function fallbackCopy(text) {
                var textArea = document.createElement('textarea');
                textArea.value = text;
                textArea.style.position = 'fixed';
                textArea.style.opacity = '0';
                document.body.appendChild(textArea);
                textArea.focus();
                textArea.select();
                try {
                    document.execCommand('copy');
                    showToast('Link copied to clipboard.');
                } catch (err) {}
                document.body.removeChild(textArea);
            }

            syncPillUI();
            update(true);
        }

        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', initItineraryFinder);
        } else {
            initItineraryFinder();
        }
    }
    if (window.VGToolkit && typeof window.VGToolkit.onReady === 'function') {
        window.VGToolkit.onReady(init);
    } else if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
