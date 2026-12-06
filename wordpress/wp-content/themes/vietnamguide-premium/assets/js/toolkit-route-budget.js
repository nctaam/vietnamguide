/**
 * VietnamGuide Route Budget Widget (toolkit-route-budget.js)
 */
(function () {
    'use strict';

    function initWidget(root) {
        if (!root || root.dataset.vgRbBound === '1') return;
        root.dataset.vgRbBound = '1';

        var payload = (window.VGToolkit ? window.VGToolkit.parseConfig(root, 'data-vg-rb-config') : {});
        var uid = payload.uid || root.id;
        var routeData = payload.cfg || {};
        var currentMode = payload.initialMode || 'mode_a';
        var routeSlug = payload.route || '';
        var costUrl = payload.costUrl || '/plan/vietnam-travel-cost/';
        if (!routeData || !routeData.modes) return;

        var FX = (window.VGToolkit && window.VGToolkit.FX) || { USD_TO_VND: 26000, USD_TO_EUR: 0.92, USD_TO_GBP: 0.77, USD_TO_AUD: 1.53 };
        var USD_TO_VND = FX.USD_TO_VND;
        var USD_TO_EUR = FX.USD_TO_EUR;
        var USD_TO_GBP = FX.USD_TO_GBP;
        var USD_TO_AUD = FX.USD_TO_AUD;
        var currentCurrency = 'USD';

        function formatVal(usd) {
            if (currentCurrency === 'VND') return Math.round(usd * USD_TO_VND).toLocaleString('vi-VN') + ' ₫';
            if (currentCurrency === 'EUR') return '€' + Math.round(usd * USD_TO_EUR).toLocaleString('en-US');
            if (currentCurrency === 'GBP') return '£' + Math.round(usd * USD_TO_GBP).toLocaleString('en-US');
            if (currentCurrency === 'AUD') return 'A$' + Math.round(usd * USD_TO_AUD).toLocaleString('en-US');
            return '$' + Math.round(usd).toLocaleString('en-US');
        }

        function formatConverted(usd) {
            if (currentCurrency === 'USD') {
                var v = Math.round((usd * USD_TO_VND) / 10000) * 10000;
                return '≈ ' + v.toLocaleString('vi-VN') + ' VND';
            } else if (currentCurrency === 'VND') {
                return '≈ $' + Math.round(usd).toLocaleString('en-US') + ' USD';
            } else {
                var v2 = Math.round((usd * USD_TO_VND) / 10000) * 10000;
                return '≈ $' + Math.round(usd).toLocaleString('en-US') + ' USD (~' + v2.toLocaleString('vi-VN') + ' VND)';
            }
        }

        function render() {
            var mode = routeData.modes[currentMode] || routeData.modes.mode_a;
            var days = routeData.days || 4;
            var daily = mode.total_usd / days;

            var totalDisplay = document.getElementById(uid + '-total-display');
            var dailyDisplay = document.getElementById(uid + '-daily-display');
            var convertedDisplay = document.getElementById(uid + '-converted-display');
            var ctaBtn = document.getElementById(uid + '-cta-btn');

            if (totalDisplay) totalDisplay.textContent = formatVal(mode.total_usd);
            if (dailyDisplay) dailyDisplay.textContent = '~' + formatVal(daily) + ' / day';
            if (convertedDisplay) convertedDisplay.textContent = formatConverted(mode.total_usd);

            if (ctaBtn) {
                ctaBtn.href = costUrl + '?route=' + encodeURIComponent(routeSlug) + '&tier=' + (mode.calc_tier || 'midrange') + '&currency=' + currentCurrency;
            }

            var tot = mode.total_usd;
            var pctStay = Math.round((mode.stay_usd / tot) * 100) || 30;
            var pctFood = Math.round((mode.food_usd / tot) * 100) || 30;
            var pctTrans = Math.round((mode.trans_usd / tot) * 100) || 25;
            var pctAct = 100 - (pctStay + pctFood + pctTrans);

            var barStay = document.getElementById(uid + '-bar-stay');
            var barFood = document.getElementById(uid + '-bar-food');
            var barTrans = document.getElementById(uid + '-bar-transit');
            var barAct = document.getElementById(uid + '-bar-tours');

            if (barStay) barStay.style.width = pctStay + '%';
            if (barFood) barFood.style.width = pctFood + '%';
            if (barTrans) barTrans.style.width = pctTrans + '%';
            if (barAct) barAct.style.width = pctAct + '%';

            var list = document.getElementById(uid + '-items-list');
            if (list) {
                list.textContent = '';
                (mode.items || []).forEach(function (item) {
                    var li = document.createElement('li');
                    li.className = 'vg-rb-item';
                    var nameSpan = document.createElement('span');
                    nameSpan.className = 'vg-rb-item-name';
                    nameSpan.textContent = item.name || '';
                    var amtSpan = document.createElement('span');
                    amtSpan.className = 'vg-rb-item-amount';
                    amtSpan.textContent = formatVal(item.usd);
                    li.appendChild(nameSpan);
                    li.appendChild(amtSpan);
                    list.appendChild(li);
                });
            }

            var aria = document.getElementById(uid + '-aria-status');
            if (aria) {
                aria.textContent = routeData.name + ' (' + mode.label + '): ' + formatVal(mode.total_usd) + ' across ' + days + ' days.';
            }
        }

        var curBtns = root.querySelectorAll('.vg-rb-cur-btn');
        curBtns.forEach(function (btn) {
            btn.addEventListener('click', function () {
                var cur = btn.getAttribute('data-cur');
                if (cur && cur !== currentCurrency) {
                    currentCurrency = cur;
                    curBtns.forEach(function (b) {
                        var m = (b.getAttribute('data-cur') === cur);
                        b.classList.toggle('is-active', m);
                        b.setAttribute('aria-pressed', m ? 'true' : 'false');
                    });
                    render();
                }
            });
        });

        var modeBtns = root.querySelectorAll('.vg-rb-mode-btn');
        modeBtns.forEach(function (btn) {
            btn.addEventListener('click', function () {
                var m = btn.getAttribute('data-mode');
                if (m && m !== currentMode) {
                    currentMode = m;
                    modeBtns.forEach(function (b) {
                        var isM = (b.getAttribute('data-mode') === m);
                        b.classList.toggle('is-active', isM);
                        b.setAttribute('aria-pressed', isM ? 'true' : 'false');
                    });
                    render();
                }
            });
        });

        render();
    }

    function initAll() {
        var widgets = document.querySelectorAll('.vg-route-budget-widget[data-vg-rb-config]');
        widgets.forEach(initWidget);
    }

    if (window.VGToolkit && typeof window.VGToolkit.onReady === 'function') {
        window.VGToolkit.onReady(initAll);
    } else if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initAll);
    } else {
        initAll();
    }
})();
