/**
 * VietnamGuide Interactive Packing Checklist (toolkit-packing-checklist.js)
 */
(function () {
    'use strict';
    function init() {
var widget = document.getElementById('vg-packing-checklist');
            if (!widget) return;

            var STORAGE_KEY = 'vg_packed_items';
            var SESSION_KEY = 'vg_checklist_active_filter';
            var packedState = {};

            // Safe localStorage reader
            try {
                var stored = localStorage.getItem(STORAGE_KEY);
                if (stored) {
                    packedState = JSON.parse(stored) || {};
                }
            } catch (e) {
                packedState = {};
            }

            var checkboxes = widget.querySelectorAll('[data-vg-checklist-box]');
            var items = widget.querySelectorAll('.vg-checklist-item');
            var filterTabs = widget.querySelectorAll('[data-vg-checklist-filter]');
            var progressBar = widget.querySelector('[data-vg-checklist-bar]');
            var counterEl = widget.querySelector('[data-vg-checklist-counter]');
            var liveAnnouncer = widget.querySelector('.vg-checklist-live-announcer');
            var resetBtn = widget.querySelector('[data-vg-checklist-reset]');
            var printBtn = widget.querySelector('[data-vg-print]');

            var totalCount = checkboxes.length;

            // Apply saved packed state
            checkboxes.forEach(function(box) {
                var id = box.getAttribute('data-vg-checklist-box');
                if (id && packedState[id]) {
                    box.checked = true;
                    var parent = box.closest('.vg-checklist-item');
                    if (parent) parent.classList.add('is-packed');
                }
            });

            function updateProgress(announce) {
                var packedCount = 0;
                checkboxes.forEach(function(box) {
                    if (box.checked) packedCount++;
                });

                var pct = totalCount > 0 ? Math.round((packedCount / totalCount) * 100) : 0;
                pct = Math.max(0, Math.min(100, pct));

                if (progressBar) {
                    progressBar.style.width = pct + '%';
                    progressBar.setAttribute('aria-valuenow', String(pct));
                }

                if (counterEl) {
                    counterEl.textContent = packedCount + ' of ' + totalCount + ' items packed (' + pct + '%)';
                }

                if (announce && liveAnnouncer) {
                    liveAnnouncer.textContent = packedCount + ' of ' + totalCount + ' items packed, ' + pct + ' percent complete.';
                }

                // Update WhatsApp and Telegram share links dynamically
                var shareUrl = window.location.href;
                var shareMsg = 'Vietnam Route Packing Checklist (' + packedCount + ' of ' + totalCount + ' packed, ' + pct + '%): ' + shareUrl;
                var waBtn = document.getElementById('vg-checklist-share-wa');
                var tgBtn = document.getElementById('vg-checklist-share-tg');
                if (waBtn) waBtn.href = 'https://api.whatsapp.com/send?text=' + encodeURIComponent(shareMsg);
                if (tgBtn) tgBtn.href = 'https://t.me/share/url?url=' + encodeURIComponent(shareUrl) + '&text=' + encodeURIComponent(shareMsg);
            }

            function saveState() {
                try {
                    localStorage.setItem(STORAGE_KEY, JSON.stringify(packedState));
                } catch (e) {}
            }

            // Checkbox event handling
            checkboxes.forEach(function(box) {
                box.addEventListener('change', function() {
                    var id = box.getAttribute('data-vg-checklist-box');
                    var parent = box.closest('.vg-checklist-item');
                    if (box.checked) {
                        packedState[id] = true;
                        if (parent) parent.classList.add('is-packed');
                    } else {
                        delete packedState[id];
                        if (parent) parent.classList.remove('is-packed');
                    }
                    saveState();
                    updateProgress(true);

                    // Telemetry dispatch
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_checklist_toggle', {
                            item_id: id,
                            packed: box.checked
                        });
                    }
                });
            });

            // Filter functionality
            var itemsPanel = document.getElementById('vg-checklist-items-panel');
            function applyFilter(category, updateUrl) {
                filterTabs.forEach(function(tab) {
                    var tabCat = tab.getAttribute('data-vg-checklist-filter');
                    var isActive = tabCat === category;
                    tab.classList.toggle('is-active', isActive);
                    tab.setAttribute('aria-selected', isActive ? 'true' : 'false');
                    tab.setAttribute('tabindex', isActive ? '0' : '-1');
                    if (isActive && itemsPanel && tab.id) {
                        itemsPanel.setAttribute('aria-labelledby', tab.id);
                    }
                });

                items.forEach(function(item) {
                    var itemCat = item.getAttribute('data-vg-checklist-cat');
                    if (category === 'all' || itemCat === category) {
                        item.style.display = '';
                    } else {
                        item.style.display = 'none';
                    }
                });

                try {
                    sessionStorage.setItem(SESSION_KEY, category);
                } catch (e) {}

                if (updateUrl && window.history && window.history.replaceState) {
                    try {
                        var url = new URL(window.location.href);
                        if (category === 'all') {
                            url.searchParams.delete('pack_cat');
                        } else {
                            url.searchParams.set('pack_cat', category);
                        }
                        window.history.replaceState({}, '', url.toString());
                    } catch (e) {}
                }
            }

            filterTabs.forEach(function(tab, idx) {
                tab.addEventListener('click', function() {
                    var category = tab.getAttribute('data-vg-checklist-filter');
                    applyFilter(category, true);
                });
                tab.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        var category = tab.getAttribute('data-vg-checklist-filter');
                        applyFilter(category, true);
                    } else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft' || e.key === 'Home' || e.key === 'End') {
                        e.preventDefault();
                        var nextIdx = idx;
                        if (e.key === 'ArrowRight') nextIdx = (idx + 1) % filterTabs.length;
                        else if (e.key === 'ArrowLeft') nextIdx = (idx - 1 + filterTabs.length) % filterTabs.length;
                        else if (e.key === 'Home') nextIdx = 0;
                        else if (e.key === 'End') nextIdx = filterTabs.length - 1;
                        var nextTab = filterTabs[nextIdx];
                        if (nextTab) {
                            nextTab.focus();
                            applyFilter(nextTab.getAttribute('data-vg-checklist-filter'), true);
                        }
                    }
                });
            });

            // Reset action (non-blocking)
            if (resetBtn) {
                resetBtn.addEventListener('click', function() {
                    packedState = {};
                    checkboxes.forEach(function(box) {
                        box.checked = false;
                        var parent = box.closest('.vg-checklist-item');
                        if (parent) parent.classList.remove('is-packed');
                    });
                    saveState();
                    updateProgress(true);
                    if (liveAnnouncer) {
                        liveAnnouncer.textContent = 'Packing checklist reset. 0 of ' + totalCount + ' items packed.';
                    }
                });
            }

            // Print action
            if (printBtn) {
                printBtn.addEventListener('click', function(e) {
                    if (e) e._vgPrinted = true;
                    window.print();
                });
            }

            function showToast(msg) {
                var toast = document.getElementById('vg-cl-share-toast') || document.getElementById('vg-global-toast');
                if (!toast) {
                    toast = document.createElement('div');
                    toast.id = 'vg-cl-share-toast';
                    toast.className = 'vg-toast';
                    toast.setAttribute('role', 'status');
                    toast.setAttribute('aria-live', 'polite');
                    document.body.appendChild(toast);
                }
                toast.textContent = msg;
                toast.classList.add('is-active');
                setTimeout(function () { toast.classList.remove('is-active'); }, 3000);
            }

            function fallbackCopy(str) {
                var ta = document.createElement('textarea');
                ta.value = str;
                ta.style.position = 'fixed';
                ta.style.left = '-9999px';
                document.body.appendChild(ta);
                ta.select();
                try {
                    document.execCommand('copy');
                    showToast('Link copied to clipboard.');
                } catch (e) {}
                document.body.removeChild(ta);
            }

            var shareLinkBtn = document.getElementById('vg-checklist-share-link') || document.getElementById('vg-cl-share-link');
            if (shareLinkBtn) {
                shareLinkBtn.addEventListener('click', function () {
                    var url = window.location.href;
                    if (navigator.clipboard && navigator.clipboard.writeText) {
                        navigator.clipboard.writeText(url).then(function () {
                            showToast('Link copied to clipboard.');
                            if (typeof window.vgTrack === 'function') {
                                window.vgTrack('vg_share_plan', { tool: 'packing_checklist', channel: 'copy_link' });
                            }
                        }).catch(function () {
                            fallbackCopy(url);
                        });
                    } else {
                        fallbackCopy(url);
                    }
                });
            }

            var waBtnEl = document.getElementById('vg-checklist-share-wa');
            if (waBtnEl) {
                waBtnEl.addEventListener('click', function () {
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'packing_checklist', channel: 'whatsapp' });
                    }
                });
            }

            var tgBtnEl = document.getElementById('vg-checklist-share-tg');
            if (tgBtnEl) {
                tgBtnEl.addEventListener('click', function () {
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'packing_checklist', channel: 'telegram' });
                    }
                });
            }

            var qrBtnEl = document.getElementById('vg-checklist-share-qr');
            if (qrBtnEl) {
                qrBtnEl.addEventListener('click', function () {
                    if (typeof window.vgOpenQrModal === 'function') {
                        window.vgOpenQrModal(window.location.href, ((document.getElementById('vg-packing-checklist') && document.getElementById('vg-packing-checklist').getAttribute('data-vg-qr-title')) || 'Vietnam Route Packing Checklist'));
                    }
                    if (typeof window.vgTrack === 'function') {
                        window.vgTrack('vg_share_plan', { tool: 'packing_checklist', channel: 'qr_code' });
                    }
                });
            }

            // Initial URL, Session, or Shortcode attribute filter restore with category allowlist validation
            var allowedCategories = ['all', 'documents', 'electronics', 'clothing', 'medical', 'adventure'];
            var attrCategory = widget.getAttribute('data-default-category') || 'all';
            var initialFilter = allowedCategories.indexOf(attrCategory) !== -1 ? attrCategory : 'all';
            try {
                var urlParams = new URLSearchParams(window.location.search);
                var urlFilter = urlParams.get('pack_cat');
                if (urlFilter && allowedCategories.indexOf(urlFilter) !== -1) {
                    initialFilter = urlFilter;
                } else {
                    var sessionFilter = sessionStorage.getItem(SESSION_KEY);
                    if (sessionFilter && allowedCategories.indexOf(sessionFilter) !== -1) initialFilter = sessionFilter;
                }
            } catch (e) {}

            applyFilter(initialFilter, false);
            updateProgress(false);
    }
    if (window.VGToolkit && typeof window.VGToolkit.onReady === 'function') {
        window.VGToolkit.onReady(init);
    } else if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
