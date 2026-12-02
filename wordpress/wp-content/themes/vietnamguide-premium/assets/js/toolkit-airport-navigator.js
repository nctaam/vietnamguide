/**
 * VietnamGuide Airport Transit & Scam Shield Navigator (toolkit-airport-navigator.js)
 */
(function () {
    'use strict';
    function init() {
var root = document.getElementById('airport-navigator');
        if (!root) return;

        var airportsData = {};
        try {
            airportsData = JSON.parse(root.getAttribute('data-airports') || '{}');
        } catch(e) {
            return;
        }

        var currentAirport = 'HAN';
        var currentTab = 'fare-calc';

        // Elements
        var chips = root.querySelectorAll('.vg-an-chip');
        var tabs = root.querySelectorAll('.vg-an-tab');
        var panels = root.querySelectorAll('.vg-an-panel');
        var zoneSelect = document.getElementById('vg-an-zone-select');

        // Banner elements
        var bCode = document.getElementById('vg-an-b-code');
        var bName = document.getElementById('vg-an-b-name');
        var bBadge = document.getElementById('vg-an-b-badge');
        var bDist = document.getElementById('vg-an-b-dist');
        var bTime = document.getElementById('vg-an-b-time');
        var bToll = document.getElementById('vg-an-b-toll');
        var bTerminals = document.getElementById('vg-an-b-terminals');

        // Card elements
        var priceGrab = document.getElementById('vg-an-price-grab');
        var usdGrab = document.getElementById('vg-an-usd-grab');
        var brandTaxi = document.getElementById('vg-an-brand-taxi');
        var priceTaxi = document.getElementById('vg-an-price-taxi');
        var usdTaxi = document.getElementById('vg-an-usd-taxi');
        var phonesTaxi = document.getElementById('vg-an-phones-taxi');
        var nameBus = document.getElementById('vg-an-name-bus');
        var priceBus = document.getElementById('vg-an-price-bus');
        var usdBus = document.getElementById('vg-an-usd-bus');
        var routeBus = document.getElementById('vg-an-route-bus');
        var pickupText = document.getElementById('vg-an-pickup-text');
        var pickupWarning = document.getElementById('vg-an-pickup-warning');
        var step4Detail = document.getElementById('vg-an-step4-detail');
        var ariaStatus = document.getElementById('vg-an-aria-status');

        function updateAirport(code, isInitial) {
            var data = airportsData[code];
            if (!data) return;
            currentAirport = code;

            setSafeStorage('vg_user_airport', code);
            if (!isInitial) {
                syncUrlParams({ airport: code, tab: currentTab });
            }

            // Update chips
            chips.forEach(function(c) {
                var match = c.getAttribute('data-airport') === code;
                c.classList.toggle('active', match);
                c.setAttribute('aria-selected', match ? 'true' : 'false');
                c.setAttribute('tabindex', match ? '0' : '-1');
            });

            // Update banner
            if (bCode) bCode.textContent = data.code;
            if (bName) bName.textContent = data.name;
            if (bBadge) bBadge.textContent = data.badge;
            if (bDist) bDist.textContent = data.distance_city;
            if (bTime) bTime.textContent = data.travel_time;
            if (bToll) bToll.textContent = data.toll_fee;
            if (bTerminals) bTerminals.textContent = data.terminals;

            // Update taxi & bus labels
            if (brandTaxi) brandTaxi.textContent = data.official_taxi.brand;
            if (phonesTaxi) phonesTaxi.textContent = data.official_taxi.phones;
            if (nameBus) nameBus.textContent = data.public_bus.name;
            if (priceBus) priceBus.textContent = data.public_bus.fare;
            if (usdBus) usdBus.textContent = data.public_bus.fare.indexOf('Free') !== -1 ? 'Free Shuttle' : '~' + data.public_bus.fare;
            if (routeBus) routeBus.textContent = data.public_bus.route;

            // Update pickup info
            if (pickupText) pickupText.textContent = data.grab_pickup.t2_international;
            if (pickupWarning) pickupWarning.textContent = 'Advisory: ' + data.grab_pickup.warning;
            if (step4Detail) step4Detail.textContent = data.grab_pickup.t2_international + ' Official Taxi: ' + data.official_taxi.location;

            // Update zone select
            if (zoneSelect) {
                zoneSelect.innerHTML = '';
                data.zones.forEach(function(zone, idx) {
                    var opt = document.createElement('option');
                    opt.value = idx;
                    opt.textContent = zone.name + ' (' + zone.dist + ' — ' + zone.time + ')';
                    zoneSelect.appendChild(opt);
                });
                updateZone(0);
            }

            if (ariaStatus) {
                ariaStatus.textContent = 'Active gateway updated to ' + data.name + ' (' + data.code + '), ' + data.city;
            }

            // Update WhatsApp and Telegram share links dynamically
            var shareUrl = window.location.href;
            var shareMsg = 'Vietnam Airport Arrival Guide for ' + data.name + ' (' + data.code + '): Verified Grab bays, official taxis & scam shields. Check here: ' + shareUrl;
            var waBtn = document.getElementById('vg-an-share-wa');
            var tgBtn = document.getElementById('vg-an-share-tg');
            if (waBtn) waBtn.href = 'https://api.whatsapp.com/send?text=' + encodeURIComponent(shareMsg);
            if (tgBtn) tgBtn.href = 'https://t.me/share/url?url=' + encodeURIComponent(shareUrl) + '&text=' + encodeURIComponent(shareMsg);

            // Telemetry dispatch
            if (!isInitial && typeof window.vgTrack === 'function') {
                window.vgTrack('vg_airport_view', {
                    airport: code,
                    city: data.city,
                    tab: currentTab
                });
            }
        }

        function updateZone(idx) {
            var data = airportsData[currentAirport];
            if (!data || !data.zones[idx]) return;
            var z = data.zones[idx];

            if (priceGrab) priceGrab.textContent = z.grab_fare;
            if (usdGrab) {
                var usdMatch = z.grab_fare.match(/\(([^)]+)\)/);
                usdGrab.textContent = usdMatch ? usdMatch[1] : '';
            }

            if (priceTaxi) priceTaxi.textContent = z.taxi_fare;
            if (usdTaxi) {
                var usdTaxiMatch = z.taxi_fare.match(/\(([^)]+)\)/);
                usdTaxi.textContent = usdTaxiMatch ? usdTaxiMatch[1] : '';
            }
        }

        // Chip click events & keyboard arrow navigation
        chips.forEach(function(chip, idx) {
            chip.addEventListener('click', function() {
                var code = this.getAttribute('data-airport');
                updateAirport(code);
            });

            chip.addEventListener('keydown', function(e) {
                var targetIdx = -1;
                if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
                    targetIdx = (idx + 1) % chips.length;
                } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
                    targetIdx = (idx - 1 + chips.length) % chips.length;
                } else if (e.key === 'Home') {
                    targetIdx = 0;
                } else if (e.key === 'End') {
                    targetIdx = chips.length - 1;
                }

                if (targetIdx !== -1) {
                    e.preventDefault();
                    chips[targetIdx].focus();
                    var code = chips[targetIdx].getAttribute('data-airport');
                    updateAirport(code);
                }
            });
        });

        // Zone change event
        if (zoneSelect) {
            zoneSelect.addEventListener('change', function() {
                updateZone(parseInt(this.value, 10) || 0);
            });
        }

        // Tab click events & keyboard navigation
        tabs.forEach(function(tab, idx) {
            tab.addEventListener('click', function() {
                var tabId = this.getAttribute('data-tab');
                currentTab = tabId;

                tabs.forEach(function(t) {
                    var match = t === tab;
                    t.classList.toggle('active', match);
                    t.setAttribute('aria-selected', match ? 'true' : 'false');
                    t.setAttribute('tabindex', match ? '0' : '-1');
                });

                panels.forEach(function(p) {
                    var match = p.id === 'vg-panel-' + tabId;
                    p.classList.toggle('active', match);
                });

                syncUrlParams({ airport: currentAirport, tab: tabId });
            });

            tab.addEventListener('keydown', function(e) {
                var targetIdx = -1;
                if (e.key === 'ArrowRight') {
                    targetIdx = (idx + 1) % tabs.length;
                } else if (e.key === 'ArrowLeft') {
                    targetIdx = (idx - 1 + tabs.length) % tabs.length;
                } else if (e.key === 'Home') {
                    targetIdx = 0;
                } else if (e.key === 'End') {
                    targetIdx = tabs.length - 1;
                }

                if (targetIdx !== -1) {
                    e.preventDefault();
                    tabs[targetIdx].focus();
                    tabs[targetIdx].click();
                }
            });
        });

        function fallbackCopy(str, onDone) {
            var ta = document.createElement('textarea');
            ta.value = str;
            ta.style.position = 'fixed';
            ta.style.left = '-9999px';
            document.body.appendChild(ta);
            ta.select();
            try {
                document.execCommand('copy');
                if (typeof onDone === 'function') onDone();
            } catch (e) {}
            document.body.removeChild(ta);
        }

        // Copy cheat sheet to clipboard
        var copyBtn = document.getElementById('vg-an-copy-cheat-sheet');
        if (copyBtn) {
            copyBtn.addEventListener('click', function() {
                var d = airportsData[currentAirport];
                if (!d) return;

                var text = 'Vietnam Airport Arrival Cheat Sheet — ' + d.code + ' (' + d.city + ')\n' +
                           '• Terminal: ' + d.terminals + '\n' +
                           '• Grab Pickup: ' + d.grab_pickup.t2_international + '\n' +
                           '• Warning: ' + d.grab_pickup.warning + '\n' +
                           '• Official Taxi: ' + d.official_taxi.brand + ' (' + d.official_taxi.phones + ')\n' +
                           '• Statutory Airport Exit Toll: ' + d.toll_fee + '\n' +
                           '• Express Bus: ' + d.public_bus.name + ' (' + d.public_bus.fare + ')\n' +
                           '• Source: VietnamGuide.net Practical Concierge';

                function onCopySheetDone() {
                    var originalHtml = copyBtn.innerHTML;
                    copyBtn.innerHTML = '<span>Copied!</span>';
                    setTimeout(function() { copyBtn.innerHTML = originalHtml; }, 2000);
                }

                if (navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(text).then(onCopySheetDone).catch(function() {
                        fallbackCopy(text, onCopySheetDone);
                    });
                } else {
                    fallbackCopy(text, onCopySheetDone);
                }
            });
        }

        function showToast(msg) {
            var toast = document.getElementById('vg-global-toast');
            if (!toast) {
                toast = document.createElement('div');
                toast.id = 'vg-global-toast';
                toast.className = 'vg-toast';
                document.body.appendChild(toast);
            }
            toast.textContent = msg;
            toast.classList.add('is-active');
            setTimeout(function () { toast.classList.remove('is-active'); }, 3000);
        }

        var shareLinkBtn = document.getElementById('vg-an-share-link');
        if (shareLinkBtn) {
            shareLinkBtn.addEventListener('click', function () {
                var url = window.location.href;
                function onShareDone() {
                    showToast('Link copied to clipboard — Share with your travel companion!');
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'airport_navigator', channel: 'copy_link' });
                    }
                }
                if (navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(url).then(onShareDone).catch(function () {
                        fallbackCopy(url, onShareDone);
                    });
                } else {
                    fallbackCopy(url, onShareDone);
                }
            });
        }

        var waBtnEl = document.getElementById('vg-an-share-wa');
        if (waBtnEl) {
            waBtnEl.addEventListener('click', function () {
                if (typeof window.vgTrack === 'function') {
                    window.vgTrack('vg_share_plan', { tool: 'airport_navigator', channel: 'whatsapp' });
                }
            });
        }

        var tgBtnEl = document.getElementById('vg-an-share-tg');
        if (tgBtnEl) {
            tgBtnEl.addEventListener('click', function () {
                if (typeof window.vgTrack === 'function') {
                    window.vgTrack('vg_share_plan', { tool: 'airport_navigator', channel: 'telegram' });
                }
            });
        }

        var qrBtnEl = document.getElementById('vg-an-share-qr');
        if (qrBtnEl) {
            qrBtnEl.addEventListener('click', function () {
                if (typeof window.vgOpenQrModal === 'function') {
                    window.vgOpenQrModal(window.location.href, ((document.getElementById('airport-navigator') && document.getElementById('airport-navigator').getAttribute('data-vg-qr-title')) || 'Vietnam Airport Arrival Guide'));
                }
                if (typeof window.vgTrack === 'function') {
                    window.vgTrack('vg_share_plan', { tool: 'airport_navigator', channel: 'qr_code' });
                }
            });
        }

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
                    if (params[k] !== undefined && params[k] !== null && params[k] !== '') {
                        url.searchParams.set(k, params[k]);
                    }
                });
                window.history.replaceState(null, '', url.toString());
            } catch(e) {}
        }

        // Initialize: prioritize URL query/hash, then safe storage, default to HAN
        var initialAirport = 'HAN';
        try {
            var urlParams = new URLSearchParams(window.location.search);
            var qAirport = (urlParams.get('airport') || '').toUpperCase();
            var hash = (window.location.hash || '').replace('#', '').toUpperCase();
            if (qAirport && airportsData[qAirport]) {
                initialAirport = qAirport;
            } else if (hash && airportsData[hash]) {
                initialAirport = hash;
            } else {
                var stored = getSafeStorage('vg_user_airport');
                if (stored && airportsData[stored]) {
                    initialAirport = stored;
                }
            }

            var qTab = urlParams.get('tab');
            if (qTab && ['fare-calc', 'gate-nav', 'scam-shield', 'money-sim'].indexOf(qTab) !== -1) {
                currentTab = qTab;
                var targetTab = root.querySelector('.vg-an-tab[data-tab="' + qTab + '"]');
                if (targetTab) {
                    tabs.forEach(function(t) {
                        var match = t === targetTab;
                        t.classList.toggle('active', match);
                        t.setAttribute('aria-selected', match ? 'true' : 'false');
                        t.setAttribute('tabindex', match ? '0' : '-1');
                    });
                    panels.forEach(function(p) {
                        var match = p.id === 'vg-panel-' + qTab;
                        p.classList.toggle('active', match);
                    });
                }
            }
        } catch(e) {}

        updateAirport(initialAirport, true);
    }
    if (window.VGToolkit && typeof window.VGToolkit.onReady === 'function') {
        window.VGToolkit.onReady(init);
    } else if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
