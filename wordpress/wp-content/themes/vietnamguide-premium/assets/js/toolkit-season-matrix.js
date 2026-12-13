/**
 * VietnamGuide Seasonality & Packing Weather Matrix (toolkit-season-matrix.js)
 */
(function () {
    'use strict';
    function init() {
var rawDataEl = document.getElementById('vg-season-matrix-raw-data');
        if (!rawDataEl) return;

        var DATA;
        try {
            DATA = JSON.parse(rawDataEl.textContent);
        } catch (e) {
            return;
        }

        var state = {
            currentMonth: 'nov',
            unit: 'c',
            mode: 'month',
            checkedItems: {}
        };

        // Priority 1: Check URL hash (#month-mar, #month-nov, etc.)
        var hashMatch = (window.location.hash || '').toLowerCase().replace('#month-', '').replace('#', '');
        var monthKeys = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];
        if (DATA[hashMatch]) {
            state.currentMonth = hashMatch;
        } else {
            // Priority 2: Check query param (?month=mar or ?month=3)
            try {
                var urlParams = new URLSearchParams(window.location.search);
                var qMonth = urlParams.get('month');
                if (qMonth) {
                    var qLower = qMonth.toLowerCase();
                    if (DATA[qLower]) {
                        state.currentMonth = qLower;
                    } else {
                        var mNum = parseInt(qMonth, 10);
                        if (mNum >= 1 && mNum <= 12 && DATA[monthKeys[mNum - 1]]) {
                            state.currentMonth = monthKeys[mNum - 1];
                        }
                    }
                } else {
                    // Priority 3: Check sessionStorage, then localStorage
                    var sessionMonth = sessionStorage.getItem('vg_user_month');
                    if (sessionMonth && DATA[sessionMonth]) {
                        state.currentMonth = sessionMonth;
                    } else {
                        var savedMonth = localStorage.getItem('vg_sm_month');
                        if (savedMonth && DATA[savedMonth]) state.currentMonth = savedMonth;
                    }
                }
            } catch(e) {}
        }

        try {
            var sessionUnit = sessionStorage.getItem('vg_user_temp_unit');
            if (sessionUnit && (sessionUnit === 'c' || sessionUnit === 'f')) {
                state.unit = sessionUnit;
            } else {
                var savedUnit = localStorage.getItem('vg_sm_unit');
                if (savedUnit && (savedUnit === 'c' || savedUnit === 'f')) state.unit = savedUnit;
            }

            var savedChecks = localStorage.getItem('vg_sm_checks');
            if (savedChecks) state.checkedItems = JSON.parse(savedChecks);
        } catch (e) {}

        function saveState() {
            try {
                sessionStorage.setItem('vg_user_month', state.currentMonth);
                sessionStorage.setItem('vg_user_temp_unit', state.unit);
                localStorage.setItem('vg_sm_month', state.currentMonth);
                localStorage.setItem('vg_sm_unit', state.unit);
                localStorage.setItem('vg_sm_checks', JSON.stringify(state.checkedItems));
            } catch (e) {}

            if (window.history && window.history.replaceState) {
                try {
                    var url = new URL(window.location.href);
                    url.searchParams.set('month', state.currentMonth);
                    window.history.replaceState(null, '', url.toString());
                } catch (e) {}
            }
        }

        function updateView(isInitial) {
            var m = DATA[state.currentMonth];
            if (!m) return;

            // Aria live announcement
            var ariaStatus = document.getElementById('vg-season-aria-status');
            if (ariaStatus && !isInitial) {
                ariaStatus.textContent = 'Viewing Vietnam seasonal weather for ' + m.name + ' (' + m.season_label + '). North: ' + m.north.status + ', Central: ' + m.central.status + ', South: ' + m.south.status + '. ' + m.verdict;
            }

            // Verdict
            var verdictTitle = document.getElementById('vg-sm-verdict-title');
            var verdictText = document.getElementById('vg-sm-verdict-text');
            if (verdictTitle) verdictTitle.textContent = m.name + ' Overview';
            if (verdictText) verdictText.textContent = m.verdict;

            // Update North
            updateRegion('north', m.north);
            // Update Central
            updateRegion('central', m.central);
            // Update South
            updateRegion('south', m.south);

            // Update Radar
            var radarEvent = document.getElementById('vg-radar-event');
            var radarNote = document.getElementById('vg-radar-note');
            if (radarEvent) radarEvent.textContent = m.radar.event;
            if (radarNote) radarNote.textContent = m.radar.note;

            // Update Checklist
            renderChecklist(m.checklist);

            // Update Recommended Routes
            renderRoutes(m.routes);

            // Update WhatsApp and Telegram share links dynamically
            var shareUrl = window.location.href;
            var shareMsg = 'Vietnam weather in ' + m.name + ' (' + m.season_label + '): ' + m.verdict + ' Full guide: ' + shareUrl;
            var waBtn = document.getElementById('vg-sm-share-wa');
            var tgBtn = document.getElementById('vg-sm-share-tg');
            if (waBtn) waBtn.href = 'https://api.whatsapp.com/send?text=' + encodeURIComponent(shareMsg);
            if (tgBtn) tgBtn.href = 'https://t.me/share/url?url=' + encodeURIComponent(shareUrl) + '&text=' + encodeURIComponent(shareMsg);

            // Telemetry dispatch
            if (!isInitial && typeof window.vgTrack === 'function') {
                window.vgTrack('vg_weather_select', {
                    month: state.currentMonth,
                    season: m.season_label
                });
            }
        }

        function updateRegion(regKey, regData) {
            var tempEl = document.getElementById('vg-temp-' + regKey);
            var statusEl = document.getElementById('vg-status-' + regKey);
            var riskEl = document.getElementById('vg-risk-' + regKey);
            var swimEl = document.getElementById('vg-swim-' + regKey);
            var elevEl = document.getElementById('vg-elev-' + regKey);
            var highEl = document.getElementById('vg-high-' + regKey);

            if (tempEl) {
                tempEl.textContent = state.unit === 'c' ? regData.temp_c : regData.temp_f;
            }
            if (statusEl) statusEl.textContent = regData.status;

            if (riskEl) {
                riskEl.textContent = regData.risk_label;
                riskEl.className = 'vg-sm-risk-badge vg-risk-' + regData.risk;
            }
            if (swimEl) swimEl.textContent = regData.swimming;
            if (elevEl) elevEl.textContent = regData.elevation_offset;
            if (highEl) highEl.textContent = regData.highlights;
        }

        function renderChecklist(items) {
            var container = document.getElementById('vg-sm-checklist-container');
            if (!container) return;

            container.innerHTML = '';
            var total = items.length;
            var packedCount = 0;

            items.forEach(function (item, idx) {
                var itemKey = state.currentMonth + '_' + idx;
                var isChecked = !!state.checkedItems[itemKey];
                if (isChecked) packedCount++;

                var row = document.createElement('label');
                row.className = 'vg-sm-check-item' + (isChecked ? ' is-checked' : '');

                var checkbox = document.createElement('input');
                checkbox.type = 'checkbox';
                checkbox.className = 'vg-sm-checkbox';
                checkbox.checked = isChecked;

                checkbox.addEventListener('change', function () {
                    if (checkbox.checked) {
                        state.checkedItems[itemKey] = true;
                        row.classList.add('is-checked');
                    } else {
                        delete state.checkedItems[itemKey];
                        row.classList.remove('is-checked');
                    }
                    saveState();
                    updateProgress(items.length);
                });

                var body = document.createElement('div');
                body.className = 'vg-sm-item-body';

                var top = document.createElement('div');
                top.className = 'vg-sm-item-top';

                var name = document.createElement('span');
                name.className = 'vg-sm-item-name';
                name.textContent = item.name;

                var tag = document.createElement('span');
                tag.className = 'vg-sm-item-tag vg-tag-' + item.source;
                tag.textContent = item.source === 'bring' ? 'Bring from Home' : 'Buy in Vietnam';

                top.appendChild(name);
                top.appendChild(tag);

                var note = document.createElement('span');
                note.className = 'vg-sm-item-note';
                note.textContent = item.note;

                body.appendChild(top);
                body.appendChild(note);

                row.appendChild(checkbox);
                row.appendChild(body);
                container.appendChild(row);
            });

            updateProgress(total);
        }

        function updateProgress(total) {
            var packed = 0;
            for (var i = 0; i < total; i++) {
                if (state.checkedItems[state.currentMonth + '_' + i]) packed++;
            }
            var pct = total > 0 ? Math.round((packed / total) * 100) : 0;

            var countEl = document.getElementById('vg-sm-progress-count');
            var fillEl = document.getElementById('vg-sm-progress-fill');
            var barEl = document.getElementById('vg-sm-progress-bar');

            if (countEl) countEl.textContent = packed + ' of ' + total + ' items packed (' + pct + '%)';
            if (fillEl) fillEl.style.width = pct + '%';
            if (barEl) barEl.setAttribute('aria-valuenow', String(pct));
        }

        function renderRoutes(routes) {
            var container = document.getElementById('vg-sm-routes-container');
            if (!container) return;

            container.innerHTML = '';
            routes.forEach(function (r) {
                var card = document.createElement('a');
                card.className = 'vg-sm-route-chip';
                card.href = r.url;

                var title = document.createElement('strong');
                title.textContent = r.title;

                var fit = document.createElement('span');
                fit.textContent = r.fit;

                var arrow = document.createElement('span');
                arrow.className = 'vg-sm-route-arrow';
                arrow.setAttribute('aria-hidden', 'true');
                arrow.innerHTML = '&rarr;';

                card.appendChild(title);
                card.appendChild(fit);
                card.appendChild(arrow);
                container.appendChild(card);
            });
        }

        function init() {
            var root = document.getElementById('vg-season-matrix');
            if (!root) return;

            // Month Pills
            var pills = root.querySelectorAll('.vg-sm-month-pill');
            pills.forEach(function (pill, idx) {
                var mKey = pill.getAttribute('data-month');
                var isActive = (mKey === state.currentMonth);
                pill.classList.toggle('is-active', isActive);
                pill.setAttribute('aria-selected', isActive ? 'true' : 'false');
                pill.setAttribute('tabindex', isActive ? '0' : '-1');

                pill.addEventListener('click', function () {
                    state.currentMonth = mKey;
                    pills.forEach(function (p) {
                        p.classList.remove('is-active');
                        p.setAttribute('aria-selected', 'false');
                        p.setAttribute('tabindex', '-1');
                    });
                    pill.classList.add('is-active');
                    pill.setAttribute('aria-selected', 'true');
                    pill.setAttribute('tabindex', '0');
                    saveState();
                    updateView();
                });

                pill.addEventListener('keydown', function (e) {
                    var targetIdx = -1;
                    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
                        targetIdx = (idx + 1) % pills.length;
                    } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
                        targetIdx = (idx - 1 + pills.length) % pills.length;
                    } else if (e.key === 'Home') {
                        targetIdx = 0;
                    } else if (e.key === 'End') {
                        targetIdx = pills.length - 1;
                    }

                    if (targetIdx !== -1) {
                        e.preventDefault();
                        pills[targetIdx].focus();
                        pills[targetIdx].click();
                    }
                });
            });

            // Temperature Unit Toggle
            var unitBtns = root.querySelectorAll('.vg-sm-unit-btn');
            unitBtns.forEach(function (btn) {
                var u = btn.getAttribute('data-unit');
                btn.classList.toggle('is-active', u === state.unit);
                btn.setAttribute('aria-pressed', u === state.unit ? 'true' : 'false');

                btn.addEventListener('click', function () {
                    state.unit = u;
                    unitBtns.forEach(function (b) { b.classList.remove('is-active'); b.setAttribute('aria-pressed', 'false'); });
                    btn.classList.add('is-active');
                    btn.setAttribute('aria-pressed', 'true');
                    saveState();
                    updateView();
                });
            });

            // Mode Switcher (Month vs Route Heatmap)
            var modeBtns = root.querySelectorAll('.vg-sm-mode-btn');
            var monthPanel = document.getElementById('vg-sm-month-panel');
            var routePanel = document.getElementById('vg-sm-route-panel');

            modeBtns.forEach(function (btn, idx) {
                btn.setAttribute('tabindex', btn.getAttribute('aria-selected') === 'true' ? '0' : '-1');
                btn.addEventListener('click', function () {
                    var m = btn.getAttribute('data-mode');
                    modeBtns.forEach(function (b) {
                        b.classList.remove('is-active');
                        b.setAttribute('aria-selected', 'false');
                        b.setAttribute('tabindex', '-1');
                    });
                    btn.classList.add('is-active');
                    btn.setAttribute('aria-selected', 'true');
                    btn.setAttribute('tabindex', '0');

                    if (m === 'route') {
                        if (monthPanel) monthPanel.hidden = true;
                        if (routePanel) routePanel.hidden = false;
                    } else {
                        if (monthPanel) monthPanel.hidden = false;
                        if (routePanel) routePanel.hidden = true;
                    }
                });

                btn.addEventListener('keydown', function (e) {
                    var targetIdx = -1;
                    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
                        targetIdx = (idx + 1) % modeBtns.length;
                    } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
                        targetIdx = (idx - 1 + modeBtns.length) % modeBtns.length;
                    } else if (e.key === 'Home') {
                        targetIdx = 0;
                    } else if (e.key === 'End') {
                        targetIdx = modeBtns.length - 1;
                    }
                    if (targetIdx !== -1) {
                        e.preventDefault();
                        modeBtns[targetIdx].focus();
                        modeBtns[targetIdx].click();
                    }
                });
            });

            // Copy Action
            var copyBtn = document.getElementById('vg-sm-copy-btn');
            if (copyBtn) {
                copyBtn.addEventListener('click', function () {
                    var m = DATA[state.currentMonth];
                    if (!m) return;

                    var isFahrenheit = (String(state.unit || 'c').toUpperCase() === 'F');
                    var northTemp = isFahrenheit ? m.north.temp_f : m.north.temp_c;
                    var centralTemp = isFahrenheit ? m.central.temp_f : m.central.temp_c;
                    var southTemp = isFahrenheit ? m.south.temp_f : m.south.temp_c;

                    var text = [
                        'Vietnam Weather & Packing Summary (VietnamGuide.net)',
                        '====================================================',
                        'Month: ' + m.name + ' (' + m.season_label + ')',
                        'Summary: ' + m.verdict,
                        '',
                        'REGIONAL WEATHER:',
                        '- North Vietnam: ' + northTemp + ' (' + m.north.status + ') - Swimming: ' + m.north.swimming,
                        '- Central Vietnam: ' + centralTemp + ' (' + m.central.status + ') - Sea: ' + m.central.swimming,
                        '- South Vietnam: ' + southTemp + ' (' + m.south.status + ') - Islands: ' + m.south.swimming,
                        '',
                        'HOLIDAYS & EVENTS:',
                        '- ' + m.radar.event + ': ' + m.radar.note,
                        '',
                        'PACKING CHECKLIST FOR ' + m.name.toUpperCase() + ':',
                    ];

                    m.checklist.forEach(function (item, idx) {
                        var isChecked = !!(state.checkedItems[state.currentMonth + '_' + idx] || state.checkedItems[state.month + '_' + idx]);
                        text.push((isChecked ? '[x] ' : '[ ] ') + item.name + ' (' + (item.source === 'bring' ? 'Bring from home' : 'Buy in Vietnam') + ') - ' + item.note);
                    });

                    text.push('');
                    text.push('Source: https://vietnamguide.net/plan/best-time-to-visit-vietnam/');

                    var summaryStr = text.join('\n');
                    if (navigator.clipboard && navigator.clipboard.writeText) {
                        navigator.clipboard.writeText(summaryStr).then(function () {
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
                            fallbackCopy(summaryStr);
                        });
                    } else {
                        fallbackCopy(summaryStr);
                    }
                });
            }

            // Print / PDF Action
            var printBtn = document.getElementById('vg-sm-print-btn');
            if (printBtn) {
                printBtn.addEventListener('click', function () {
                    window.print();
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

            var shareLinkBtn = document.getElementById('vg-sm-share-link');
            if (shareLinkBtn) {
                shareLinkBtn.addEventListener('click', function () {
                    var url = window.location.href;
                    if (navigator.clipboard && navigator.clipboard.writeText) {
                        navigator.clipboard.writeText(url).then(function () {
                            showToast('Link copied to clipboard.');
                            if (typeof window.vgTrack === 'function') {
                                window.vgTrack('vg_share_plan', { tool: 'season_matrix', channel: 'copy_link' });
                            }
                        }).catch(function () {
                            fallbackCopy(url);
                        });
                    } else {
                        fallbackCopy(url);
                    }
                });
            }

            var waBtnEl = document.getElementById('vg-sm-share-wa');
            if (waBtnEl) {
                waBtnEl.addEventListener('click', function () {
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'season_matrix', channel: 'whatsapp' });
                    }
                });
            }

            var tgBtnEl = document.getElementById('vg-sm-share-tg');
            if (tgBtnEl) {
                tgBtnEl.addEventListener('click', function () {
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'season_matrix', channel: 'telegram' });
                    }
                });
            }

            var qrBtnEl = document.getElementById('vg-sm-share-qr');
            if (qrBtnEl) {
                qrBtnEl.addEventListener('click', function () {
                    if (typeof window.vgOpenQrModal === 'function') {
                        window.vgOpenQrModal(window.location.href, ((document.getElementById('vg-season-matrix') && document.getElementById('vg-season-matrix').getAttribute('data-vg-qr-title')) || 'Vietnam Season & Climate Guide'));
                    }
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'season_matrix', channel: 'qr_code' });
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

            // Reset Checklist Action
            var resetBtn = document.getElementById('vg-sm-reset-btn');
            if (resetBtn) {
                resetBtn.addEventListener('click', function () {
                    var m = DATA[state.currentMonth];
                    if (!m) return;
                    for (var i = 0; i < m.checklist.length; i++) {
                        delete state.checkedItems[state.currentMonth + '_' + i];
                    }
                    saveState();
                    renderChecklist(m.checklist);
                });
            }

            // Initial render
            updateView(true);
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
