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
        var currentZoneIdx = 0;
        var pendingInitialZoneIdx = 0;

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
        var freqBus = document.getElementById('vg-an-freq-bus');
        var pickupText = document.getElementById('vg-an-pickup-text');
        var pickupWarning = document.getElementById('vg-an-pickup-warning');
        var step4Detail = document.getElementById('vg-an-step4-detail');
        var ariaStatus = document.getElementById('vg-an-aria-status');

        function safeStr(val) {
            return (val !== undefined && val !== null) ? String(val).trim() : '';
        }

        function resolveZoneBusFare(data, zone) {
            var zFare = zone ? safeStr(zone.bus_fare) : '';
            if (zFare) return zFare;
            return (data && data.public_bus) ? safeStr(data.public_bus.fare) : '';
        }

        function updateBusFareUi(fareText) {
            var resolvedFare = safeStr(fareText);
            if (priceBus) priceBus.textContent = resolvedFare;
            if (usdBus) {
                if (!resolvedFare) {
                    usdBus.textContent = '';
                } else {
                    var usdBusMatch = resolvedFare.match(/\(([^)]*\$[^)]*)\)/);
                    if (usdBusMatch) {
                        usdBus.textContent = usdBusMatch[1];
                    } else if (!/\b(?:no|not|non)[\s-]+free\b|\bno\s+longer\s+free\b/i.test(resolvedFare) && /\b(?:free|complimentary)\b/i.test(resolvedFare)) {
                        usdBus.textContent = 'Free Shuttle';
                    } else {
                        usdBus.textContent = '';
                    }
                }
            }
        }

        function updateAirport(code, isInitial) {
            var data = airportsData[code];
            if (!data) return;
            currentAirport = code;
            var zones = Array.isArray(data.zones) ? data.zones : [];
            var targetZone = 0;
            if (isInitial && pendingInitialZoneIdx >= 0 && pendingInitialZoneIdx < zones.length) {
                targetZone = pendingInitialZoneIdx;
            }
            pendingInitialZoneIdx = 0;
            currentZoneIdx = targetZone;

            setSafeStorage('vg_user_airport', code);
            if (!isInitial) {
                syncUrlParams({ airport: code, tab: currentTab, zone: String(currentZoneIdx) });
            }

            // Update chips
            chips.forEach(function(c) {
                var match = c.getAttribute('data-airport') === code;
                c.classList.toggle('active', match);
                c.setAttribute('aria-selected', match ? 'true' : 'false');
                c.setAttribute('tabindex', match ? '0' : '-1');
            });

            // Update banner
            if (bCode) bCode.textContent = safeStr(data.code);
            if (bName) bName.textContent = safeStr(data.name);
            if (bBadge) bBadge.textContent = safeStr(data.badge);
            if (bDist) bDist.textContent = safeStr(data.distance_city);
            if (bTime) bTime.textContent = safeStr(data.travel_time);
            if (bToll) bToll.textContent = safeStr(data.toll_fee);
            if (bTerminals) bTerminals.textContent = safeStr(data.terminals);

            // Update taxi & bus labels (null-safe for partial payloads)
            var taxi = data.official_taxi || {};
            var pubBus = data.public_bus || {};
            var grabPickup = data.grab_pickup || {};
            if (brandTaxi) brandTaxi.textContent = safeStr(taxi.brand);
            if (phonesTaxi) phonesTaxi.textContent = safeStr(taxi.phones);
            if (nameBus) nameBus.textContent = safeStr(pubBus.name);
            updateBusFareUi(pubBus.fare);
            if (routeBus) routeBus.textContent = safeStr(pubBus.route);
            if (freqBus) freqBus.textContent = safeStr(pubBus.frequency);

            // Update pickup info
            if (pickupText) pickupText.textContent = safeStr(grabPickup.t2_international);
            if (pickupWarning) pickupWarning.textContent = grabPickup.warning ? ('Advisory: ' + safeStr(grabPickup.warning)) : '';
            if (step4Detail) {
                var step4Parts = [];
                if (grabPickup.t2_international) step4Parts.push(safeStr(grabPickup.t2_international));
                if (taxi.location) step4Parts.push('Official Taxi: ' + safeStr(taxi.location));
                step4Detail.textContent = step4Parts.join(' ');
            }

            // Update zone select
            if (zoneSelect) {
                zoneSelect.innerHTML = '';
                zones.forEach(function(zone, idx) {
                    var opt = document.createElement('option');
                    opt.value = idx;
                    var zName = safeStr(zone && zone.name);
                    var zDist = safeStr(zone && zone.dist);
                    var zTime = safeStr(zone && zone.time);
                    opt.textContent = (zDist || zTime) ? (zName + ' (' + zDist + ' — ' + zTime + ')') : zName;
                    zoneSelect.appendChild(opt);
                });
                if (zones.length > 0) {
                    zoneSelect.value = String(targetZone);
                    updateZone(targetZone, true);
                }
            }

            if (ariaStatus) {
                ariaStatus.textContent = 'Active gateway updated to ' + safeStr(data.name) + ' (' + safeStr(data.code) + '), ' + safeStr(data.city);
            }

            // Update WhatsApp and Telegram share links dynamically
            var shareUrl = window.location.href;
            var shareMsg = 'Vietnam Airport Arrival Guide for ' + safeStr(data.name) + ' (' + safeStr(data.code) + '): Grab pickup zones, official taxis, and fare guides. Check here: ' + shareUrl;
            var waBtn = document.getElementById('vg-an-share-wa');
            var tgBtn = document.getElementById('vg-an-share-tg');
            if (waBtn) waBtn.href = 'https://api.whatsapp.com/send?text=' + encodeURIComponent(shareMsg);
            if (tgBtn) tgBtn.href = 'https://t.me/share/url?url=' + encodeURIComponent(shareUrl) + '&text=' + encodeURIComponent(shareMsg);

            // Telemetry dispatch
            if (!isInitial && typeof window.vgTrack === 'function') {
                window.vgTrack('vg_airport_view', {
                    airport: code,
                    city: safeStr(data.city),
                    tab: currentTab
                });
            }
        }

        function updateZone(idx, skipUrlSync) {
            var data = airportsData[currentAirport];
            if (!data || !Array.isArray(data.zones) || !data.zones[idx]) return;
            var z = data.zones[idx];
            currentZoneIdx = idx;

            var grabStr = safeStr(z.grab_fare);
            if (priceGrab) priceGrab.textContent = grabStr;
            if (usdGrab) {
                var usdMatch = grabStr.match(/\(([^)]+)\)/);
                usdGrab.textContent = usdMatch ? usdMatch[1] : '';
            }

            var taxiStr = safeStr(z.taxi_fare);
            if (priceTaxi) priceTaxi.textContent = taxiStr;
            if (usdTaxi) {
                var usdTaxiMatch = taxiStr.match(/\(([^)]+)\)/);
                usdTaxi.textContent = usdTaxiMatch ? usdTaxiMatch[1] : '';
            }

            updateBusFareUi(resolveZoneBusFare(data, z));

            if (!skipUrlSync) {
                syncUrlParams({ airport: currentAirport, tab: currentTab, zone: String(currentZoneIdx) });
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
                    if (match) {
                        p.removeAttribute('hidden');
                    } else {
                        p.setAttribute('hidden', '');
                    }
                });

                syncUrlParams({ airport: currentAirport, tab: tabId, zone: String(currentZoneIdx) });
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

                var grabInfo = d.grab_pickup || {};
                var taxiInfo = d.official_taxi || {};
                var busInfo = d.public_bus || {};
                var zones = Array.isArray(d.zones) ? d.zones : [];
                var activeZone = zones[currentZoneIdx] || zones[0] || null;
                var resolvedBusFare = resolveZoneBusFare(d, activeZone);

                var lines = [
                    'Vietnam Airport Arrival Summary — ' + safeStr(d.code) + ' (' + safeStr(d.city) + ')',
                    '• Terminal: ' + safeStr(d.terminals),
                    '• Grab Pickup: ' + safeStr(grabInfo.t2_international),
                    '• Warning: ' + safeStr(grabInfo.warning),
                    '• Official Taxi: ' + safeStr(taxiInfo.brand) + ' (' + safeStr(taxiInfo.phones) + ')',
                    '• Airport Exit Fee: ' + safeStr(d.toll_fee)
                ];
                if (activeZone) {
                    lines.push('• Selected Zone: ' + safeStr(activeZone.name) + ' (Grab: ' + safeStr(activeZone.grab_fare) + ' | Taxi: ' + safeStr(activeZone.taxi_fare) + ')');
                }
                lines.push('• Public Bus / Shuttle: ' + safeStr(busInfo.name) + (resolvedBusFare ? (' — ' + resolvedBusFare) : ''));
                lines.push('• Source: VietnamGuide.net');
                var text = lines.join('\n');

                function onCopySheetDone() {
                    if (!copyBtn.dataset.vgOrigHtml) {
                        copyBtn.dataset.vgOrigHtml = copyBtn.innerHTML;
                    }
                    if (copyBtn._vgCopyTimer) {
                        clearTimeout(copyBtn._vgCopyTimer);
                    }
                    copyBtn.innerHTML = '<span>Copied!</span>';
                    copyBtn._vgCopyTimer = setTimeout(function() { copyBtn.innerHTML = copyBtn.dataset.vgOrigHtml; }, 2000);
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
                toast.setAttribute('role', 'status');
                toast.setAttribute('aria-live', 'polite');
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
                    showToast('Link copied to clipboard.');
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

            var qZone = urlParams.get('zone');
            if (qZone !== null && qZone !== '') {
                var parsedZone = parseInt(qZone, 10);
                if (!isNaN(parsedZone) && parsedZone >= 0) {
                    pendingInitialZoneIdx = parsedZone;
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
