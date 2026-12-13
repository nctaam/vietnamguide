/**
 * VietnamGuide Interactive Visa & E-Visa Checker (toolkit-visa-checker.js)
 */
(function () {
    'use strict';
    function init() {
const vcRootEl = document.getElementById('vg-visa-checker');
        const vcCfg = (window.VGToolkit ? window.VGToolkit.parseConfig(vcRootEl) : {});
        const dataset = (window.VGToolkit ? window.VGToolkit.parseJsonScript('vg-visa-checker-raw-data') : null) || {};
        if (!dataset || !dataset.countries) return;

        // Elements
        const root = document.getElementById('vg-visa-checker') || document;
        const countrySelect = document.getElementById('vg-vc-country-select');
        const durationSlider = document.getElementById('vg-vc-duration-slider');
        const durationVal = document.getElementById('vg-vc-duration-val');
        const toggleButtons = root.querySelectorAll('.vg-vc-toggle-btn');
        const chips = root.querySelectorAll('.vg-vc-chip');

        const verdictCard = document.getElementById('vg-vc-verdict-card');
        const statusBadge = document.getElementById('vg-vc-status-badge');
        const statusText = document.getElementById('vg-vc-status-text');
        const verdictTitle = document.getElementById('vg-vc-verdict-title');
        const verdictDesc = document.getElementById('vg-vc-verdict-desc');
        const costAmount = document.getElementById('vg-vc-cost-amount');
        const costSub = document.getElementById('vg-vc-cost-sub');
        const maxDaysRule = document.getElementById('vg-vc-max-days-rule');

        const arrivalInput = document.getElementById('vg-vc-arrival-date');
        const minExpiryDateEl = document.getElementById('vg-vc-min-expiry-date');
        const copyBtn = document.getElementById('vg-vc-copy-summary');
        const copyLabel = document.getElementById('vg-vc-copy-label');

        let currentCountry = 'GB';
        let currentDuration = 14;
        let currentEntry = 'single';

        function calculatePassportExpiry() {
            if (!arrivalInput || !minExpiryDateEl) return;
            const arrivalVal = arrivalInput.value;
            if (!arrivalVal) return;

            var parts = arrivalVal.split('-');
            if (parts.length !== 3) return;
            var arrival = new Date(parseInt(parts[0], 10), parseInt(parts[1], 10) - 1, parseInt(parts[2], 10));
            if (isNaN(arrival.getTime())) return;

            // Add 6 calendar months in local time
            var minExpiry = new Date(arrival.getTime());
            minExpiry.setMonth(minExpiry.getMonth() + 6);
            const options = { year: 'numeric', month: 'short', day: 'numeric' };
            minExpiryDateEl.textContent = minExpiry.toLocaleDateString('en-US', options);
        }

        function updateVisaStatus(isInitial) {
            const countryInfo = dataset.countries[currentCountry] || {
                name: 'Your Country',
                flag: 'INTL',
                cat: 'evisa_90',
                days: 90
            };

            const cat = countryInfo.cat;
            const exemptionDays = countryInfo.days || 0;
            const isExempt = cat.startsWith('exemption_') && (currentDuration <= exemptionDays) && (currentEntry === 'single');

            if (durationSlider) {
                durationSlider.setAttribute('aria-valuenow', String(currentDuration));
            }

            // Reset verdict classes
            verdictCard.classList.remove('status-exempt', 'status-evisa', 'status-warning');

            if (isExempt) {
                // VISA EXEMPTION
                verdictCard.classList.add('status-exempt');
                statusText.textContent = `${exemptionDays}-Day Visa Exemption Eligible`;
                verdictTitle.textContent = `No Visa Required for your ${currentDuration}-day trip!`;
                verdictDesc.textContent = currentCountry === 'BY'
                    ? `As a citizen of Belarus, you are eligible for bilateral visa-free entry for up to 30 days per entry (maximum 90 cumulative days per calendar year under the agreement effective January 30, 2025). You do not need an E-visa for stays within this limit, provided you hold a confirmed outbound ticket.`
                    : `As a citizen of ${countryInfo.name}, you are eligible for unilateral or bilateral visa-free entry for up to ${exemptionDays} days. You do not need to apply for an E-visa or pay visa fees, provided you have a confirmed outbound ticket.`;
                costAmount.textContent = '$0 USD';
                costSub.textContent = `Save $25–$50 USD. Enter with your passport and onward ticket.`;
                if (maxDaysRule) maxDaysRule.textContent = exemptionDays;
            } else if (cat.startsWith('exemption_') && currentDuration > exemptionDays) {
                // EXEMPT NATIONALITY BUT STAY EXCEEDS EXEMPTION LIMIT -> REQUIRES E-VISA
                verdictCard.classList.add('status-warning');
                statusText.textContent = `90-Day E-Visa Required (Stay Exceeds ${exemptionDays} Days)`;
                verdictTitle.textContent = `Apply for a 90-Day E-Visa Before Departure`;
                verdictDesc.textContent = `While ${countryInfo.name} citizens enjoy a ${exemptionDays}-day visa exemption, your planned stay of ${currentDuration} days exceeds this limit. You must apply for an official 90-day Vietnam E-visa online before your flight.`;
                costAmount.textContent = currentEntry === 'multiple' ? '$50 USD' : '$25 USD';
                costSub.textContent = `Official government fee on the official portal (${currentEntry === 'multiple' ? 'Multiple Entry' : 'Single Entry'}).`;
                if (maxDaysRule) maxDaysRule.textContent = '90';
            } else if (cat.startsWith('exemption_') && currentEntry === 'multiple') {
                // EXEMPT NATIONALITY BUT MULTIPLE ENTRY -> RECOMMEND E-VISA
                verdictCard.classList.add('status-warning');
                statusText.textContent = `E-Visa Recommended for Multi-Border Travel`;
                verdictTitle.textContent = `90-Day Multiple-Entry E-Visa Recommended`;
                verdictDesc.textContent = `If you plan to exit Vietnam into Cambodia/Laos and re-enter, consecutive visa-free entries are permitted but require re-inspection and tickets at each crossing. A 90-day multiple-entry E-visa ($50 USD) eliminates re-entry paperwork and transit delays.`;
                costAmount.textContent = '$50 USD';
                costSub.textContent = 'Official 90-day Multiple Entry E-visa fee.';
                if (maxDaysRule) maxDaysRule.textContent = '90';
            } else if (cat === 'evisa_90_china') {
                // CHINA E-PASSPORT SPECIAL NOTE
                verdictCard.classList.add('status-evisa');
                statusText.textContent = '90-Day E-Visa Required (Loose-Leaf Visa)';
                verdictTitle.textContent = '90-Day E-Visa Eligible';
                verdictDesc.textContent = `Chinese citizens holding ordinary electronic passports (with 'E' prefix) can apply for 90-day single/multiple entry E-visas online. Note that immigration officers at border control will issue a separate loose-leaf visa sticker upon arrival.`;
                costAmount.textContent = currentEntry === 'multiple' ? '$50 USD' : '$25 USD';
                costSub.textContent = 'Official government fee on evisa.gov.vn';
                if (maxDaysRule) maxDaysRule.textContent = '90';
            } else if (cat === 'evisa_90_timor') {
                // TIMOR-LESTE ASEAN 11TH MEMBER — BILATERAL AGREEMENT SIGNED JUNE 9, 2026 PENDING ENTRY INTO FORCE
                verdictCard.classList.add('status-evisa');
                statusText.textContent = '90-Day E-Visa Required (Exemption Pending Activation)';
                verdictTitle.textContent = 'Apply for a 90-Day Vietnam E-Visa Until Bilateral Activation';
                verdictDesc.textContent = `Timor-Leste became ASEAN's 11th member in October 2025 and signed a bilateral ordinary-passport visa exemption agreement with Vietnam on June 9, 2026. Because formal domestic ratification and an official entry-into-force notice are still pending, Timor-Leste ordinary passport holders currently require a 90-day E-visa via evisa.gov.vn (diplomatic/official passports are separately exempt).`;
                costAmount.textContent = currentEntry === 'multiple' ? '$50 USD' : '$25 USD';
                costSub.textContent = 'Official government fee on evisa.gov.vn until the bilateral agreement takes effect.';
                if (maxDaysRule) maxDaysRule.textContent = '90';
            } else {
                // UNIVERSAL E-VISA
                verdictCard.classList.add('status-evisa');
                statusText.textContent = '90-Day E-Visa Required';
                verdictTitle.textContent = `Apply for a 90-Day Vietnam E-Visa`;
                verdictDesc.textContent = `Citizens of ${countryInfo.name} are eligible for Vietnam's universal 90-day E-visa across 83 approved border gates under Resolutions 127/NQ-CP & 389/NQ-CP. Processing takes 3–5 working days directly through the official Vietnam Immigration Department portal.`;
                costAmount.textContent = currentEntry === 'multiple' ? '$50 USD' : '$25 USD';
                costSub.textContent = `Official fee for ${currentEntry === 'multiple' ? 'Multiple Entry ($50)' : 'Single Entry ($25)'}. No intermediary agency surcharges.`;
                if (maxDaysRule) maxDaysRule.textContent = '90';
            }

            // Update Cross-Tool Contextual Links
            var itinLink = document.getElementById('vg-vc-ns-itinerary');
            var itinTitle = document.getElementById('vg-vc-ns-itinerary-title');
            var costLink = document.getElementById('vg-vc-ns-cost');
            if (itinLink && itinTitle) {
                if (currentDuration <= 8) {
                    itinLink.href = (vcCfg.itin7 || '/itineraries/7-days-in-vietnam/');
                    itinTitle.textContent = '7-Day Northern Highlights Route';
                } else if (currentDuration <= 12) {
                    itinLink.href = (vcCfg.itin10 || '/itineraries/10-days-in-vietnam/');
                    itinTitle.textContent = '10-Day Classic North-to-South Route';
                } else if (currentDuration <= 18) {
                    itinLink.href = (vcCfg.itin14 || '/itineraries/14-days-in-vietnam/');
                    itinTitle.textContent = '14-Day Balanced Cross-Country Route';
                } else {
                    itinLink.href = (vcCfg.itin21 || '/itineraries/21-days-in-vietnam/');
                    itinTitle.textContent = '21-Day In-Depth Route';
                }
            }
            if (costLink) {
                costLink.href = (vcCfg.costUrl || '/plan/vietnam-travel-cost/') + '?days=' + currentDuration;
            }

            // Save state to storage and sync URL
            setSafeStorage('vg_user_nationality', currentCountry);
            setSafeStorage('vg_user_duration', currentDuration);
            setSafeStorage('vg_user_entry', currentEntry);
            if (!isInitial) { syncUrlParams({ nationality: currentCountry, days: currentDuration, entry: currentEntry }); }

            // Update WhatsApp and Telegram share links dynamically
            const shareUrl = window.location.href;
            const shareMsg = `Vietnam Entry & Visa Requirements for ${countryInfo.name} (${currentDuration} days): ${statusText.textContent}. Fee: ${costAmount.textContent}. Full requirements: ${shareUrl}`;
            const waBtn = document.getElementById('vg-vc-share-wa');
            const tgBtn = document.getElementById('vg-vc-share-tg');
            if (waBtn) waBtn.href = 'https://api.whatsapp.com/send?text=' + encodeURIComponent(shareMsg);
            if (tgBtn) tgBtn.href = 'https://t.me/share/url?url=' + encodeURIComponent(shareUrl) + '&text=' + encodeURIComponent(shareMsg);

            // Telemetry dispatch
            if (!isInitial && typeof window.vgTrack === 'function') {
                window.vgTrack('vg_visa_check', {
                    country: currentCountry,
                    duration: currentDuration,
                    entry: currentEntry,
                    is_exempt: isExempt
                });
            }

            var ariaStatus = document.getElementById('vg-vc-aria-status');
            if (ariaStatus) {
                ariaStatus.textContent = 'Visa requirements updated: ' + statusText.textContent + ' for ' + countryInfo.name + '. Estimated fee: ' + costAmount.textContent + '.';
            }
        }

        // Country Select Listener
        if (countrySelect) {
            countrySelect.addEventListener('change', function () {
                currentCountry = this.value;
                chips.forEach(c => {
                    const isActive = c.getAttribute('data-country') === currentCountry;
                    c.classList.toggle('active', isActive);
                    c.setAttribute('aria-pressed', isActive ? 'true' : 'false');
                });
                updateVisaStatus();
            });
        }

        // Fast Chips Listener & Keyboard Navigation
        chips.forEach((chip, idx) => {
            chip.addEventListener('click', function () {
                chips.forEach(c => {
                    c.classList.remove('active');
                    c.setAttribute('aria-pressed', 'false');
                });
                this.classList.add('active');
                this.setAttribute('aria-pressed', 'true');
                currentCountry = this.getAttribute('data-country');
                if (countrySelect) countrySelect.value = currentCountry;
                updateVisaStatus();
            });

            chip.addEventListener('keydown', function (e) {
                let targetIdx = -1;
                if (e.key === 'ArrowRight' || e.key === 'ArrowDown') targetIdx = (idx + 1) % chips.length;
                else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') targetIdx = (idx - 1 + chips.length) % chips.length;
                if (targetIdx !== -1) {
                    e.preventDefault();
                    chips[targetIdx].focus();
                    chips[targetIdx].click();
                }
            });
        });

        // Duration Slider Listener
        if (durationSlider && durationVal) {
            durationSlider.addEventListener('input', function () {
                currentDuration = parseInt(this.value, 10);
                durationVal.textContent = currentDuration + ' days';
                updateVisaStatus();
            });
        }

        // Entry Mode Buttons Listener & Keyboard Navigation
        toggleButtons.forEach((btn, idx) => {
            btn.addEventListener('click', function () {
                toggleButtons.forEach(b => {
                    b.classList.remove('active');
                    b.setAttribute('aria-checked', 'false');
                });
                this.classList.add('active');
                this.setAttribute('aria-checked', 'true');
                currentEntry = this.getAttribute('data-entry');
                updateVisaStatus();
            });

            btn.addEventListener('keydown', function (e) {
                let targetIdx = -1;
                if (e.key === 'ArrowRight' || e.key === 'ArrowDown') targetIdx = (idx + 1) % toggleButtons.length;
                else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') targetIdx = (idx - 1 + toggleButtons.length) % toggleButtons.length;
                if (targetIdx !== -1) {
                    e.preventDefault();
                    toggleButtons[targetIdx].focus();
                    toggleButtons[targetIdx].click();
                }
            });
        });

        // Date Picker Listener
        if (arrivalInput) {
            arrivalInput.addEventListener('change', calculatePassportExpiry);
        }

        // Copy Summary Action
        if (copyBtn && copyLabel) {
            copyBtn.addEventListener('click', function () {
                const countryInfo = dataset.countries[currentCountry] || { name: 'Traveler' };
                const summaryText = [
                    '=== VIETNAM TRAVEL ENTRY REQUIREMENTS ===',
                    `• Nationality: ${countryInfo.name}`,
                    `• Planned Stay: ${currentDuration} days (${currentEntry === 'multiple' ? 'Multiple Entry' : 'Single Entry'})`,
                    `• Status: ${statusText.textContent}`,
                    `• Official Fee: ${costAmount.textContent}`,
                    `• Passport Validity: Minimum 6 months beyond arrival date`,
                    `• Blank Pages: At least 2 blank endorsement pages`,
                    `• Outbound Ticket: Confirmed departure flight ticket required`,
                    `• Official Portal: https://evisa.gov.vn/ (or https://thithucdientu.gov.vn/)`,
                    '• Verified by VietnamGuide.net'
                ].join('\n');

                function markSummaryCopied() {
                    if (!copyLabel) return;
                    const orig = copyLabel.textContent;
                    copyLabel.textContent = 'Copied to Clipboard!';
                    copyBtn.classList.add('copied');
                    setTimeout(() => {
                        copyLabel.textContent = orig;
                        copyBtn.classList.remove('copied');
                    }, 2500);
                }

                if (navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(summaryText).then(() => {
                        markSummaryCopied();
                    }).catch(() => {
                        fallbackCopy(summaryText, markSummaryCopied);
                    });
                } else {
                    fallbackCopy(summaryText, markSummaryCopied);
                }
            });
        }

        function fallbackCopy(text, onSuccess) {
            const ta = document.createElement('textarea');
            ta.value = text;
            ta.style.position = 'fixed';
            ta.style.left = '-9999px';
            document.body.appendChild(ta);
            ta.select();
            try {
                document.execCommand('copy');
                if (typeof onSuccess === 'function') {
                    onSuccess();
                } else if (copyLabel) {
                    const orig = copyLabel.textContent;
                    copyLabel.textContent = 'Copied to Clipboard!';
                    setTimeout(() => { copyLabel.textContent = orig; }, 2500);
                }
            } catch (e) {
                alert('Could not auto-copy. Please manually copy the requirements.');
            }
            document.body.removeChild(ta);
        }

        function showToast(msg) {
            let toast = document.getElementById('vg-global-toast');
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
            setTimeout(() => { toast.classList.remove('is-active'); }, 3000);
        }

        const shareLinkBtn = document.getElementById('vg-vc-share-link');
        if (shareLinkBtn) {
            shareLinkBtn.addEventListener('click', function () {
                const url = window.location.href;
                function onShareLinkSuccess() {
                    showToast('Link copied to clipboard.');
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'visa_checker', channel: 'copy_link' });
                    }
                }
                if (navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(url).then(() => {
                        onShareLinkSuccess();
                    }).catch(() => {
                        fallbackCopy(url, onShareLinkSuccess);
                    });
                } else {
                    fallbackCopy(url, onShareLinkSuccess);
                }
            });
        }

        const waBtnEl = document.getElementById('vg-vc-share-wa');
        if (waBtnEl) {
            waBtnEl.addEventListener('click', function () {
                if (typeof window.vgTrack === 'function') {
                    window.vgTrack('vg_share_plan', { tool: 'visa_checker', channel: 'whatsapp' });
                }
            });
        }

        const tgBtnEl = document.getElementById('vg-vc-share-tg');
        if (tgBtnEl) {
            tgBtnEl.addEventListener('click', function () {
                if (typeof window.vgTrack === 'function') {
                    window.vgTrack('vg_share_plan', { tool: 'visa_checker', channel: 'telegram' });
                }
            });
        }

        const qrBtnEl = document.getElementById('vg-vc-share-qr');
        if (qrBtnEl) {
            qrBtnEl.addEventListener('click', function () {
                if (typeof window.vgOpenQrModal === 'function') {
                    window.vgOpenQrModal(window.location.href, (vcCfg.qrTitle || 'Vietnam Visa Entry Plan'));
                }
                if (typeof window.vgTrack === 'function') {
                    window.vgTrack('vg_share_plan', { tool: 'visa_checker', channel: 'qr_code' });
                }
            });
        }

        // Storage helper with localStorage fallback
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

        // URL query parameter state sync via history.replaceState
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

        // Restore from URL query params first, then safe storage
        try {
            var urlParams = new URLSearchParams(window.location.search);
            var queryCountry = (urlParams.get('nationality') || urlParams.get('country') || '').toUpperCase();
            var storedCountry = queryCountry || getSafeStorage('vg_user_nationality');
            if (storedCountry && dataset.countries[storedCountry]) {
                currentCountry = storedCountry;
                if (countrySelect) countrySelect.value = currentCountry;
                chips.forEach(c => {
                    const isActive = c.getAttribute('data-country') === currentCountry;
                    c.classList.toggle('active', isActive);
                    c.setAttribute('aria-pressed', isActive ? 'true' : 'false');
                });
            }

            var queryDays = parseInt(urlParams.get('days') || urlParams.get('duration'), 10);
            var storedDays = (!isNaN(queryDays) && queryDays >= 1 && queryDays <= 90)
                ? queryDays
                : parseInt(getSafeStorage('vg_user_duration'), 10);

            if (!isNaN(storedDays) && storedDays >= 1 && storedDays <= 90) {
                currentDuration = storedDays;
                if (durationSlider) durationSlider.value = currentDuration;
                if (durationVal) durationVal.textContent = currentDuration + ' days';
            }
            var qEntry = (urlParams.get('entry') || getSafeStorage('vg_user_entry') || '').toLowerCase();
            if (qEntry === 'single' || qEntry === 'multiple') {
                currentEntry = qEntry;
                toggleButtons.forEach(function (b) {
                    var isMatchEntry = b.getAttribute('data-entry') === currentEntry;
                    b.classList.toggle('active', isMatchEntry);
                    b.setAttribute('aria-checked', isMatchEntry ? 'true' : 'false');
                });
            }
        } catch(e) {}

        // Initialize
        calculatePassportExpiry();
        updateVisaStatus(true);
    }
    if (window.VGToolkit && typeof window.VGToolkit.onReady === 'function') {
        window.VGToolkit.onReady(init);
    } else if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
