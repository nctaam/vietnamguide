/**
 * VietnamGuide Interactive Cost Calculator (toolkit-cost-calculator.js)
 */
(function () {
    'use strict';
    function init() {
var rootEl = document.getElementById('vg-cost-calculator');
        if (!rootEl) return;
        var tkCfg = (window.VGToolkit ? window.VGToolkit.parseConfig(rootEl) : {});
        var FX = (window.VGToolkit && window.VGToolkit.FX) || { USD_TO_VND: 26000, USD_TO_EUR: 0.92, USD_TO_GBP: 0.77, USD_TO_AUD: 1.53 };
        var USD_TO_VND = FX.USD_TO_VND;
        var USD_TO_EUR = FX.USD_TO_EUR;
        var USD_TO_GBP = FX.USD_TO_GBP;
        var USD_TO_AUD = FX.USD_TO_AUD;
        var FLIGHT_COST_USD = 65;
        var ALLOWED_CURRENCIES = ['USD', 'VND', 'EUR', 'GBP', 'AUD'];

        var RATES = {
            backpacker: { stay: 12, food: 12, transit: 5, activities: 6, label: 'Backpacker / Budget' },
            midrange:   { stay: 35, food: 24, transit: 10, activities: 11, label: 'Mid-Range' },
            luxury:     { stay: 100, food: 45, transit: 25, activities: 25, label: 'Luxury Boutique' }
        };

        var state = {
            days: 10,
            style: 'midrange',
            party: 2,
            flights: 2,
            currency: 'USD',
            route: null
        };

        var ROUTE_PRESETS = {
            'ha-giang': {
                name: 'Ha Giang Loop (4D3N)',
                badge: 'Mountain Route',
                days: 4,
                style: 'backpacker',
                party: 1,
                flights: 0,
                guideUrl: (tkCfg.haGiang || '/destinations/ha-giang-loop-planning-guide/'),
                items: [
                    { name: 'VIP Sleeper Bus (Hanoi - Ha Giang Round-trip)', usd: 28 },
                    { name: 'Motorbike Rental (4 days semi-auto)', usd: 36, alt: 'Easy Rider: ~$180' },
                    { name: 'Homestays & Family Dinners (3 nights)', usd: 45 },
                    { name: 'Dong Van Karst Plateau Permit & Nho Que Boat', usd: 18 }
                ]
            },
            'da-nang-hoi-an': {
                name: 'Da Nang & Hoi An (5D4N)',
                badge: 'Heritage & Coast',
                days: 5,
                style: 'midrange',
                party: 2,
                flights: 2,
                guideUrl: (tkCfg.central || '/itineraries/central-vietnam-itinerary/'),
                items: [
                    { name: 'Round-trip Domestic Flights (HAN/SGN - DAD)', usd: 110 },
                    { name: 'Boutique Hotels with Pool (4 nights)', usd: 180 },
                    { name: 'Grab Rides & Hai Van Pass Scenic Car', usd: 45 },
                    { name: 'Old Town Ticket, Ba Na Hills & Dining', usd: 95 }
                ]
            },
            'hanoi-ninh-binh-halong': {
                name: 'Hanoi, Ninh Binh & Ha Long (4D3N)',
                badge: 'Northern Highlights',
                days: 4,
                style: 'midrange',
                party: 2,
                flights: 0,
                guideUrl: (tkCfg.northeast || '/itineraries/northeast-vietnam-itinerary/'),
                items: [
                    { name: 'Limousine Vans (Hanoi - Ninh Binh - Bay)', usd: 38 },
                    { name: 'Trang An Boat & Hang Mua Passes', usd: 18 },
                    { name: 'Ninh Binh Karst Eco-Bungalow (1 night)', usd: 35 },
                    { name: 'Overnight Cruise in Ha Long / Lan Ha (2D1N)', usd: 165 }
                ]
            },
            'classic-10d': {
                name: 'Classic North-to-South (10D9N)',
                badge: 'Cross-Country',
                days: 10,
                style: 'midrange',
                party: 2,
                flights: 2,
                guideUrl: (tkCfg.itin10 || '/itineraries/10-days-in-vietnam/'),
                items: [
                    { name: 'Domestic Flights (Hanoi - Da Nang - HCMC)', usd: 130 },
                    { name: 'Mid-Range Stays Across 3 Key Bases (9 nights)', usd: 380 },
                    { name: 'Overnight Cruise & Heritage Passes', usd: 190 },
                    { name: 'Daily Street Food, Bistros & Grab', usd: 240 }
                ]
            }
        };

        function formatUSD(num) {
            return '$' + Math.round(num).toLocaleString('en-US');
        }

        function formatVND(num) {
            return Math.round(num).toLocaleString('vi-VN') + ' ₫';
        }

        function formatCurrency(usdVal, cur) {
            cur = cur || state.currency || 'USD';
            if (cur === 'VND') {
                return Math.round(usdVal * USD_TO_VND).toLocaleString('vi-VN') + ' ₫';
            }
            if (cur === 'EUR') {
                return '€' + Math.round(usdVal * USD_TO_EUR).toLocaleString('en-US');
            }
            if (cur === 'GBP') {
                return '£' + Math.round(usdVal * USD_TO_GBP).toLocaleString('en-US');
            }
            if (cur === 'AUD') {
                return 'A$' + Math.round(usdVal * USD_TO_AUD).toLocaleString('en-US');
            }
            return '$' + Math.round(usdVal).toLocaleString('en-US');
        }

        function formatConverted(usdVal, cur) {
            if (cur === 'USD') {
                var vndVal = Math.round((usdVal * USD_TO_VND) / 100000) * 100000;
                return '≈ ' + vndVal.toLocaleString('vi-VN') + ' VND';
            } else if (cur === 'VND') {
                return '≈ ' + formatUSD(usdVal) + ' USD';
            } else {
                var vndVal2 = Math.round((usdVal * USD_TO_VND) / 100000) * 100000;
                return '≈ ' + formatUSD(usdVal) + ' USD (~' + vndVal2.toLocaleString('vi-VN') + ' VND)';
            }
        }

        function calculate() {
            var r = RATES[state.style] || RATES.midrange;
            var days = state.days;
            var party = state.party;
            var flights = state.flights;

            var stayFactor = 1.0;
            if (party === 1) {
                stayFactor = 1.0;
            } else if (party === 2) {
                stayFactor = 1.35;
            } else if (party === 3) {
                stayFactor = 2.1;
            } else if (party === 4) {
                stayFactor = 2.7;
            }

            var transitFactor = party === 1 ? 1.0 : (party * 0.65);

            var totalStay = r.stay * days * stayFactor;
            var totalFood = r.food * days * party;
            var totalLocalTransit = r.transit * days * transitFactor;
            var totalFlightCost = flights * FLIGHT_COST_USD * party;
            var totalTransit = totalLocalTransit + totalFlightCost;
            var totalActivities = r.activities * days * party;

            var totalUSD = totalStay + totalFood + totalTransit + totalActivities;
            var dailyAvgUSD = totalUSD / (days * party);

            var pctStay = Math.round((totalStay / totalUSD) * 100) || 35;
            var pctFood = Math.round((totalFood / totalUSD) * 100) || 30;
            var pctTransit = Math.round((totalTransit / totalUSD) * 100) || 20;
            var pctTours = 100 - (pctStay + pctFood + pctTransit);

            return {
                stay: totalStay,
                food: totalFood,
                transit: totalTransit,
                activities: totalActivities,
                totalUSD: totalUSD,
                dailyAvgUSD: dailyAvgUSD,
                pctStay: pctStay,
                pctFood: pctFood,
                pctTransit: pctTransit,
                pctTours: pctTours
            };
        }

        function updateUI(isInitial) {
            var calc = calculate();
            var cur = state.currency;
            var root = document.getElementById('vg-cost-calculator');

            var daysDisplay = document.getElementById('vg-calc-days-display');
            if (daysDisplay) {
                daysDisplay.textContent = state.days + ' Days';
            }
            var daysSlider = document.getElementById('vg-calc-days-slider');
            if (daysSlider) {
                daysSlider.setAttribute('aria-valuenow', String(state.days));
            }

            var totalDisplay = document.getElementById('vg-calc-total-display');
            var convertedDisplay = document.getElementById('vg-calc-total-converted-display');
            var dailyDisplay = document.getElementById('vg-calc-daily-display');
            var partyDisplay = document.getElementById('vg-calc-parties-display');

            if (totalDisplay) {
                totalDisplay.textContent = formatCurrency(calc.totalUSD, cur);
            }
            if (convertedDisplay) {
                convertedDisplay.textContent = formatConverted(calc.totalUSD, cur);
            }
            if (dailyDisplay) {
                dailyDisplay.textContent = '~' + formatCurrency(calc.dailyAvgUSD, cur) + ' / person / day';
            }
            if (partyDisplay) {
                var partyDesc = state.party === 1 ? '1 solo traveler' : state.party + ' travelers';
                var roomDesc = state.party === 1 ? 'single room' : (state.party === 2 ? 'shared double room' : 'shared rooms');
                partyDisplay.textContent = 'Total for ' + partyDesc + ' (' + state.days + ' days, ' + roomDesc + ')';
            }

            var amtStay = document.getElementById('vg-amt-stay');
            var amtFood = document.getElementById('vg-amt-food');
            var amtTransit = document.getElementById('vg-amt-transit');
            var amtTours = document.getElementById('vg-amt-tours');

            if (amtStay) amtStay.textContent = formatCurrency(calc.stay, cur);
            if (amtFood) amtFood.textContent = formatCurrency(calc.food, cur);
            if (amtTransit) amtTransit.textContent = formatCurrency(calc.transit, cur);
            if (amtTours) amtTours.textContent = formatCurrency(calc.activities, cur);

            var pctStayElem = document.getElementById('vg-pct-stay');
            var pctFoodElem = document.getElementById('vg-pct-food');
            var pctTransitElem = document.getElementById('vg-pct-transit');
            var pctToursElem = document.getElementById('vg-pct-tours');

            if (pctStayElem) pctStayElem.textContent = '(' + calc.pctStay + '%)';
            if (pctFoodElem) pctFoodElem.textContent = '(' + calc.pctFood + '%)';
            if (pctTransitElem) pctTransitElem.textContent = '(' + calc.pctTransit + '%)';
            if (pctToursElem) pctToursElem.textContent = '(' + calc.pctTours + '%)';

            var barStay = document.getElementById('vg-bar-stay');
            var barFood = document.getElementById('vg-bar-food');
            var barTransit = document.getElementById('vg-bar-transit');
            var barTours = document.getElementById('vg-bar-tours');

            if (barStay) barStay.style.width = calc.pctStay + '%';
            if (barFood) barFood.style.width = calc.pctFood + '%';
            if (barTransit) barTransit.style.width = calc.pctTransit + '%';
            if (barTours) barTours.style.width = calc.pctTours + '%';

            var ariaStatus = document.getElementById('vg-calc-aria-status');
            if (ariaStatus && !isInitial) {
                ariaStatus.textContent = 'Estimated Vietnam trip cost: ' + formatCurrency(calc.totalUSD, cur) + ' for ' + state.party + ' people across ' + state.days + ' days.';
            }

            var itinCard = document.getElementById('vg-calc-ns-itin-card');
            var itinLabel = document.getElementById('vg-calc-ns-itin-label');
            if (itinCard && itinLabel) {
                if (state.days <= 8) {
                    itinCard.href = (tkCfg.itin7 || '/itineraries/7-days-in-vietnam/');
                    itinLabel.textContent = 'Explore 7-Day Essential Route';
                } else if (state.days <= 12) {
                    itinCard.href = (tkCfg.itin10 || '/itineraries/10-days-in-vietnam/');
                    itinLabel.textContent = 'Explore 10-Day Classic Route';
                } else if (state.days <= 18) {
                    itinCard.href = (tkCfg.itin14 || '/itineraries/14-days-in-vietnam/');
                    itinLabel.textContent = 'Explore 14-Day Balanced Route';
                } else {
                    itinCard.href = (tkCfg.itin21 || '/itineraries/21-days-in-vietnam/');
                    itinLabel.textContent = 'Explore 21-Day In-Depth Route';
                }
            }

            // Render Route Profile card if active
            var routeProfile = document.getElementById('vg-calc-route-profile');
            var routeHint = document.getElementById('vg-calc-route-active-hint');
            if (state.route && ROUTE_PRESETS[state.route]) {
                var rData = ROUTE_PRESETS[state.route];
                if (routeProfile) {
                    routeProfile.style.display = 'block';
                    var badgeEl = document.getElementById('vg-calc-rp-badge');
                    var titleEl = document.getElementById('vg-calc-rp-title');
                    var itemsEl = document.getElementById('vg-calc-rp-items');
                    var linkEl = document.getElementById('vg-calc-rp-link');
                    var linkTextEl = document.getElementById('vg-calc-rp-link-text');

                    if (badgeEl) badgeEl.textContent = rData.badge;
                    if (titleEl) titleEl.textContent = rData.name + ' Verified Local Costs';
                    if (linkEl) linkEl.href = rData.guideUrl;
                    if (linkTextEl) linkTextEl.textContent = 'Explore Complete ' + rData.name + ' Budget Guide';

                    if (itemsEl) {
                        itemsEl.textContent = '';
                        rData.items.forEach(function(item) {
                            var li = document.createElement('li');
                            li.className = 'vg-calc-rp-item';
                            var nameSpan = document.createElement('span');
                            nameSpan.className = 'vg-calc-rp-item-name';
                            nameSpan.textContent = item.name || '';
                            if (item.alt) {
                                nameSpan.appendChild(document.createTextNode(' '));
                                var altSpan = document.createElement('span');
                                altSpan.className = 'vg-calc-rp-alt';
                                altSpan.textContent = '(' + item.alt + ')';
                                nameSpan.appendChild(altSpan);
                            }
                            var costSpan = document.createElement('span');
                            costSpan.className = 'vg-calc-rp-item-cost';
                            costSpan.textContent = formatCurrency(item.usd, cur);
                            li.appendChild(nameSpan);
                            li.appendChild(costSpan);
                            itemsEl.appendChild(li);
                        });
                    }
                }
                if (routeHint) {
                    routeHint.textContent = 'Active preset: ' + ROUTE_PRESETS[state.route].name;
                }
                if (root) {
                    root.querySelectorAll('.vg-calc-route-chip').forEach(function(chip) {
                        var isAct = chip.getAttribute('data-route') === state.route;
                        chip.classList.toggle('is-active', isAct);
                        chip.setAttribute('aria-pressed', isAct ? 'true' : 'false');
                    });
                }
            } else {
                if (routeProfile) routeProfile.style.display = 'none';
                if (routeHint) routeHint.textContent = 'Choose a preset to fill in typical days';
                if (root) {
                    root.querySelectorAll('.vg-calc-route-chip').forEach(function(chip) {
                        chip.classList.remove('is-active');
                        chip.setAttribute('aria-pressed', 'false');
                    });
                }
            }

            // Save state to safe storage and sync URL params on user interaction
            setSafeStorage('vg_user_duration', state.days);
            setSafeStorage('vg_user_currency', state.currency);
            if (!isInitial) {
                syncUrlParams({ days: state.days, currency: state.currency, tier: state.style, party: state.party, flights: state.flights, route: state.route || '' });
            }

            // Update WhatsApp and Telegram share links dynamically
            var shareUrl = window.location.href;
            var rLabel = (RATES[state.style] || RATES.midrange).label;
            var shareMsg = 'Vietnam Travel Budget: ' + formatCurrency(calc.totalUSD, cur) + ' for ' + state.party + (state.party === 1 ? ' solo traveler' : ' travelers') + ' (' + state.days + ' days, ' + rLabel + '). Full breakdown: ' + shareUrl;
            var waBtn = document.getElementById('vg-calc-share-wa');
            var tgBtn = document.getElementById('vg-calc-share-tg');
            if (waBtn) waBtn.href = 'https://api.whatsapp.com/send?text=' + encodeURIComponent(shareMsg);
            if (tgBtn) tgBtn.href = 'https://t.me/share/url?url=' + encodeURIComponent(shareUrl) + '&text=' + encodeURIComponent(shareMsg);

            // Telemetry dispatch
            if (!isInitial && typeof window.vgTrack === 'function') {
                window.vgTrack('vg_calc_budget', {
                    days: state.days,
                    style: state.style,
                    party: state.party,
                    currency: state.currency,
                    total_usd: Math.round(calc.totalUSD)
                });
            }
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
                    } else {
                        url.searchParams.delete(k);
                    }
                });
                window.history.replaceState(null, '', url.toString());
            } catch(e) {}
        }

        function init() {
            var root = document.getElementById('vg-cost-calculator');
            if (!root) return;

            // Restore from URL query params first (route preset defaults first, then explicit URL params), then safe storage with bounds/NaN protection
            try {
                var urlParams = new URLSearchParams(window.location.search);
                var qRoute = (urlParams.get('route') || '').toLowerCase();
                if (ROUTE_PRESETS[qRoute]) {
                    state.route = qRoute;
                    state.days = ROUTE_PRESETS[qRoute].days;
                    state.style = ROUTE_PRESETS[qRoute].style;
                    state.party = ROUTE_PRESETS[qRoute].party;
                    state.flights = ROUTE_PRESETS[qRoute].flights;
                }

                var qDays = parseInt(urlParams.get('days'), 10);
                if (!isNaN(qDays)) {
                    state.days = Math.min(30, Math.max(3, qDays));
                } else if (!state.route) {
                    var sDays = parseInt(getSafeStorage('vg_user_duration'), 10);
                    if (!isNaN(sDays)) {
                        state.days = Math.min(30, Math.max(3, sDays));
                    }
                }

                var qCur = (urlParams.get('currency') || '').toUpperCase();
                if (ALLOWED_CURRENCIES.indexOf(qCur) !== -1) {
                    state.currency = qCur;
                } else {
                    var sCur = (getSafeStorage('vg_user_currency') || '').toUpperCase();
                    if (ALLOWED_CURRENCIES.indexOf(sCur) !== -1) {
                        state.currency = sCur;
                    }
                }

                var qStyle = (urlParams.get('tier') || urlParams.get('style') || '').toLowerCase();
                if (RATES[qStyle]) {
                    state.style = qStyle;
                }

                var qParty = parseInt(urlParams.get('party'), 10);
                if (!isNaN(qParty)) {
                    state.party = Math.min(4, Math.max(1, qParty));
                }

                var qFlights = parseInt(urlParams.get('flights'), 10);
                if (!isNaN(qFlights)) {
                    state.flights = Math.min(3, Math.max(0, qFlights));
                }
            } catch(e) {}

            var slider = document.getElementById('vg-calc-days-slider');
            if (slider) {
                slider.value = state.days;
                slider.addEventListener('input', function (e) {
                    state.days = Math.min(30, Math.max(3, parseInt(e.target.value, 10) || 10));
                    setSafeStorage('vg_user_duration', state.days);
                    var presetChips = root.querySelectorAll('.vg-calc-preset-chip');
                    presetChips.forEach(function (chip) {
                        var chipDays = parseInt(chip.getAttribute('data-days'), 10);
                        var isAct = (chipDays === state.days);
                        chip.classList.toggle('is-active', isAct);
                        chip.setAttribute('aria-pressed', isAct ? 'true' : 'false');
                    });
                    updateUI();
                });
            }

            var presetChips = root.querySelectorAll('.vg-calc-preset-chip');
            presetChips.forEach(function (chip, idx) {
                var chipDays = parseInt(chip.getAttribute('data-days'), 10);
                var isAct = (chipDays === state.days);
                chip.classList.toggle('is-active', isAct);
                chip.setAttribute('aria-pressed', isAct ? 'true' : 'false');

                chip.addEventListener('click', function () {
                    var d = parseInt(chip.getAttribute('data-days'), 10);
                    if (d && slider) {
                        slider.value = d;
                        state.days = d;
                        setSafeStorage('vg_user_duration', d);
                        presetChips.forEach(function (c) {
                            c.classList.remove('is-active');
                            c.setAttribute('aria-pressed', 'false');
                        });
                        chip.classList.add('is-active');
                        chip.setAttribute('aria-pressed', 'true');
                        updateUI();
                    }
                });

                chip.addEventListener('keydown', function (e) {
                    var targetIdx = -1;
                    if (e.key === 'ArrowRight') targetIdx = (idx + 1) % presetChips.length;
                    else if (e.key === 'ArrowLeft') targetIdx = (idx - 1 + presetChips.length) % presetChips.length;
                    if (targetIdx !== -1) {
                        e.preventDefault();
                        presetChips[targetIdx].focus();
                        presetChips[targetIdx].click();
                    }
                });
            });

            var routeChips = root.querySelectorAll('.vg-calc-route-chip');
            routeChips.forEach(function (chip, idx) {
                var isMatchRoute = (chip.getAttribute('data-route') === state.route);
                chip.classList.toggle('is-active', isMatchRoute);
                chip.setAttribute('aria-pressed', isMatchRoute ? 'true' : 'false');

                chip.addEventListener('click', function () {
                    var rKey = chip.getAttribute('data-route');
                    if (state.route === rKey) {
                        state.route = null;
                        syncUrlParams({ days: state.days, currency: state.currency, tier: state.style, party: state.party, flights: state.flights, route: '' });
                    } else if (ROUTE_PRESETS[rKey]) {
                        state.route = rKey;
                        var p = ROUTE_PRESETS[rKey];
                        state.days = p.days;
                        state.style = p.style;
                        state.party = p.party;
                        state.flights = p.flights;

                        if (slider) slider.value = p.days;
                        presetChips.forEach(function (c) {
                            var isAct = parseInt(c.getAttribute('data-days'), 10) === p.days;
                            c.classList.toggle('is-active', isAct);
                            c.setAttribute('aria-pressed', isAct ? 'true' : 'false');
                        });
                        styleRadios.forEach(function (r) {
                            r.checked = (r.value === p.style);
                            var card = r.closest('.vg-calc-style-card');
                            if (card) card.classList.toggle('is-selected', r.value === p.style);
                        });
                        partyPills.forEach(function (btn) {
                            var isAct = parseInt(btn.getAttribute('data-party'), 10) === p.party;
                            btn.classList.toggle('is-active', isAct);
                            btn.setAttribute('aria-pressed', isAct ? 'true' : 'false');
                        });
                        flightPills.forEach(function (btn) {
                            var isAct = parseInt(btn.getAttribute('data-flights'), 10) === p.flights;
                            btn.classList.toggle('is-active', isAct);
                            btn.setAttribute('aria-pressed', isAct ? 'true' : 'false');
                        });
                        syncUrlParams({ days: state.days, currency: state.currency, tier: state.style, party: state.party, flights: state.flights, route: state.route });
                    }
                    updateUI();
                });

                chip.addEventListener('keydown', function (e) {
                    var targetIdx = -1;
                    if (e.key === 'ArrowRight') targetIdx = (idx + 1) % routeChips.length;
                    else if (e.key === 'ArrowLeft') targetIdx = (idx - 1 + routeChips.length) % routeChips.length;
                    if (targetIdx !== -1) {
                        e.preventDefault();
                        routeChips[targetIdx].focus();
                        routeChips[targetIdx].click();
                    }
                });
            });

            var styleRadios = root.querySelectorAll('input[name="vg_travel_style"]');
            styleRadios.forEach(function (radio) {
                var isMatchStyle = (radio.value === state.style);
                radio.checked = isMatchStyle;
                var initCard = radio.closest('.vg-calc-style-card');
                if (initCard) initCard.classList.toggle('is-selected', isMatchStyle);

                radio.addEventListener('change', function () {
                    if (radio.checked) {
                        state.style = radio.value;
                        root.querySelectorAll('.vg-calc-style-card').forEach(function (card) {
                            card.classList.remove('is-selected');
                        });
                        var parentCard = radio.closest('.vg-calc-style-card');
                        if (parentCard) parentCard.classList.add('is-selected');
                        updateUI();
                    }
                });
            });

            var partyPills = root.querySelectorAll('[data-party]');
            partyPills.forEach(function (pill, idx) {
                var pillParty = parseInt(pill.getAttribute('data-party'), 10);
                var isMatchParty = (pillParty === state.party);
                pill.classList.toggle('is-active', isMatchParty);
                pill.setAttribute('aria-pressed', isMatchParty ? 'true' : 'false');

                pill.addEventListener('click', function () {
                    var p = parseInt(pill.getAttribute('data-party'), 10);
                    if (p) {
                        state.party = p;
                        partyPills.forEach(function (btn) {
                            btn.classList.remove('is-active');
                            btn.setAttribute('aria-pressed', 'false');
                        });
                        pill.classList.add('is-active');
                        pill.setAttribute('aria-pressed', 'true');
                        updateUI();
                    }
                });

                pill.addEventListener('keydown', function (e) {
                    var targetIdx = -1;
                    if (e.key === 'ArrowRight') targetIdx = (idx + 1) % partyPills.length;
                    else if (e.key === 'ArrowLeft') targetIdx = (idx - 1 + partyPills.length) % partyPills.length;
                    if (targetIdx !== -1) {
                        e.preventDefault();
                        partyPills[targetIdx].focus();
                        partyPills[targetIdx].click();
                    }
                });
            });

            var flightPills = root.querySelectorAll('[data-flights]');
            flightPills.forEach(function (pill, idx) {
                var pillFlights = parseInt(pill.getAttribute('data-flights'), 10);
                var isMatchFlights = (pillFlights === state.flights);
                pill.classList.toggle('is-active', isMatchFlights);
                pill.setAttribute('aria-pressed', isMatchFlights ? 'true' : 'false');

                pill.addEventListener('click', function () {
                    var f = parseInt(pill.getAttribute('data-flights'), 10);
                    if (typeof f === 'number' && !isNaN(f)) {
                        state.flights = f;
                        flightPills.forEach(function (btn) {
                            btn.classList.remove('is-active');
                            btn.setAttribute('aria-pressed', 'false');
                        });
                        pill.classList.add('is-active');
                        pill.setAttribute('aria-pressed', 'true');
                        updateUI();
                    }
                });

                pill.addEventListener('keydown', function (e) {
                    var targetIdx = -1;
                    if (e.key === 'ArrowRight') targetIdx = (idx + 1) % flightPills.length;
                    else if (e.key === 'ArrowLeft') targetIdx = (idx - 1 + flightPills.length) % flightPills.length;
                    if (targetIdx !== -1) {
                        e.preventDefault();
                        flightPills[targetIdx].focus();
                        flightPills[targetIdx].click();
                    }
                });
            });

            var curBtns = root.querySelectorAll('.vg-calc-currency-btn');
            curBtns.forEach(function (btn, idx) {
                var c = btn.getAttribute('data-currency');
                var isMatch = (c === state.currency);
                btn.classList.toggle('is-active', isMatch);
                btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');

                btn.addEventListener('click', function () {
                    if (c && c !== state.currency) {
                        state.currency = c;
                        setSafeStorage('vg_user_currency', c);
                        curBtns.forEach(function (b) {
                            b.classList.remove('is-active');
                            b.setAttribute('aria-pressed', 'false');
                        });
                        btn.classList.add('is-active');
                        btn.setAttribute('aria-pressed', 'true');
                        updateUI();
                    }
                });

                btn.addEventListener('keydown', function (e) {
                    var targetIdx = -1;
                    if (e.key === 'ArrowRight') targetIdx = (idx + 1) % curBtns.length;
                    else if (e.key === 'ArrowLeft') targetIdx = (idx - 1 + curBtns.length) % curBtns.length;
                    if (targetIdx !== -1) {
                        e.preventDefault();
                        curBtns[targetIdx].focus();
                        curBtns[targetIdx].click();
                    }
                });
            });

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

            function fallbackCopy(text) {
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
                    showToast('Copied to clipboard.');
                } catch (e) {}
            }

            var copyBtn = document.getElementById('vg-calc-copy-btn');
            if (copyBtn) {
                copyBtn.addEventListener('click', function () {
                    var calc = calculate();
                    var r = RATES[state.style] || RATES.midrange;
                    var summaryCur = state.currency || 'USD';
                    var totalSecondary = summaryCur === 'VND'
                        ? ' (' + formatUSD(calc.totalUSD) + ')'
                        : ' (' + formatVND(calc.totalUSD * USD_TO_VND) + ')';
                    var summaryText = [
                        'Vietnam Travel Budget Estimate (VietnamGuide.net)',
                        '-----------------------------------------------',
                        'Trip Duration: ' + state.days + ' Days',
                        'Travel Style: ' + r.label,
                        'Party Size: ' + state.party + (state.party === 1 ? ' traveler (Solo)' : ' travelers'),
                        'Domestic Flights: ' + state.flights + ' flight(s)',
                        'Total Estimated Cost: ' + formatCurrency(calc.totalUSD, summaryCur) + totalSecondary,
                        'Daily Average per Person: ~' + formatCurrency(calc.dailyAvgUSD, summaryCur) + ' / day',
                        '',
                        'Cost Breakdown:',
                        '- Accommodation: ' + formatCurrency(calc.stay, summaryCur) + ' (' + calc.pctStay + '%)',
                        '- Food & Dining: ' + formatCurrency(calc.food, summaryCur) + ' (' + calc.pctFood + '%)',
                        '- Transport & Flights: ' + formatCurrency(calc.transit, summaryCur) + ' (' + calc.pctTransit + '%)',
                        '- Activities & Sightseeing: ' + formatCurrency(calc.activities, summaryCur) + ' (' + calc.pctTours + '%)',
                        '',
                        'Calculated at: https://vietnamguide.net/plan/vietnam-travel-cost/'
                    ].join('\n');

                    if (navigator.clipboard && navigator.clipboard.writeText) {
                        navigator.clipboard.writeText(summaryText).then(function () {
                            if (!copyBtn.dataset.vgOrigHtml) {
                                copyBtn.dataset.vgOrigHtml = copyBtn.innerHTML;
                            }
                            if (copyBtn._vgCopyTimer) {
                                clearTimeout(copyBtn._vgCopyTimer);
                            }
                            copyBtn.classList.add('is-copied');
                            copyBtn.innerHTML = '<span>Copied to Clipboard!</span>';
                            copyBtn._vgCopyTimer = setTimeout(function () {
                                copyBtn.innerHTML = copyBtn.dataset.vgOrigHtml;
                                copyBtn.classList.remove('is-copied');
                            }, 2200);
                        }).catch(function () {
                            fallbackCopy(summaryText);
                        });
                    } else {
                        fallbackCopy(summaryText);
                    }
                });
            }

            var shareLinkBtn = document.getElementById('vg-calc-share-link');
            if (shareLinkBtn) {
                shareLinkBtn.addEventListener('click', function () {
                    var url = window.location.href;
                    if (navigator.clipboard && navigator.clipboard.writeText) {
                        navigator.clipboard.writeText(url).then(function () {
                            showToast('Link copied to clipboard.');
                            if (typeof window.vgTrack === 'function') {
                                window.vgTrack('vg_share_plan', { tool: 'cost_calculator', channel: 'copy_link' });
                            }
                        }).catch(function () {
                            fallbackCopy(url);
                        });
                    } else {
                        fallbackCopy(url);
                    }
                });
            }

            var waBtnEl = document.getElementById('vg-calc-share-wa');
            if (waBtnEl) {
                waBtnEl.addEventListener('click', function () {
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'cost_calculator', channel: 'whatsapp' });
                    }
                });
            }

            var tgBtnEl = document.getElementById('vg-calc-share-tg');
            if (tgBtnEl) {
                tgBtnEl.addEventListener('click', function () {
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'cost_calculator', channel: 'telegram' });
                    }
                });
            }

            var qrBtnEl = document.getElementById('vg-calc-share-qr');
            if (qrBtnEl) {
                qrBtnEl.addEventListener('click', function () {
                    if (typeof window.vgOpenQrModal === 'function') {
                        window.vgOpenQrModal(window.location.href, (tkCfg.qrTitle || 'Vietnam Travel Budget Plan'));
                    }
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'cost_calculator', channel: 'qr_code' });
                    }
                });
            }

            var resetBtn = document.getElementById('vg-calc-reset-btn');
            if (resetBtn) {
                resetBtn.addEventListener('click', function () {
                    state.days = 10;
                    state.style = 'midrange';
                    state.party = 2;
                    state.flights = 2;
                    state.currency = 'USD';
                    state.route = null;
                    setSafeStorage('vg_user_duration', 10);
                    setSafeStorage('vg_user_currency', 'USD');

                    if (slider) slider.value = 10;

                    presetChips.forEach(function (c) {
                        var isAct = c.getAttribute('data-days') === '10';
                        c.classList.toggle('is-active', isAct);
                        c.setAttribute('aria-pressed', isAct ? 'true' : 'false');
                    });

                    styleRadios.forEach(function (r) {
                        r.checked = (r.value === 'midrange');
                        var card = r.closest('.vg-calc-style-card');
                        if (card) card.classList.toggle('is-selected', r.value === 'midrange');
                    });

                    partyPills.forEach(function (p) {
                        var isAct = p.getAttribute('data-party') === '2';
                        p.classList.toggle('is-active', isAct);
                        p.setAttribute('aria-pressed', isAct ? 'true' : 'false');
                    });

                    flightPills.forEach(function (f) {
                        var isAct = f.getAttribute('data-flights') === '2';
                        f.classList.toggle('is-active', isAct);
                        f.setAttribute('aria-pressed', isAct ? 'true' : 'false');
                    });

                    curBtns.forEach(function (b) {
                        var isUsd = b.getAttribute('data-currency') === 'USD';
                        b.classList.toggle('is-active', isUsd);
                        b.setAttribute('aria-pressed', isUsd ? 'true' : 'false');
                    });

                    routeChips.forEach(function (c) {
                        c.classList.remove('is-active');
                        c.setAttribute('aria-pressed', 'false');
                    });

                    updateUI();
                    try {
                        var url = new URL(window.location.href);
                        ['days', 'currency', 'tier', 'style', 'party', 'flights', 'route'].forEach(function (param) {
                            url.searchParams.delete(param);
                        });
                        window.history.replaceState({}, '', url.pathname + (url.search ? url.search : '') + url.hash);
                    } catch (e) {}
                });
            }

            updateUI(true);
        }

        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
        } else {
            init();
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
