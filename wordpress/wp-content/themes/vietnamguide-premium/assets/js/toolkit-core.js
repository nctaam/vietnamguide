/**
 * VietnamGuide Shared Interactive Toolkit Runtime (toolkit-core.js)
 * Single source of truth for FX benchmarks, config parsing, clipboard copy,
 * localStorage persistence, and ARIA live announcements across all 7 toolkits.
 */
(function () {
    'use strict';

    if (window.VGToolkit) {
        return;
    }

    var FX = {
        USD_TO_VND: 26000,
        USD_TO_EUR: 0.92,
        USD_TO_GBP: 0.77,
        USD_TO_AUD: 1.53
    };

    function onReady(fn) {
        if (typeof fn !== 'function') {
            return;
        }
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', fn);
        } else {
            fn();
        }
    }

    function parseConfig(el, attrName) {
        if (!el) {
            return {};
        }
        try {
            var raw = el.getAttribute(attrName || 'data-vg-config');
            return raw ? JSON.parse(raw) : {};
        } catch (err) {
            return {};
        }
    }

    function parseJsonScript(idOrEl) {
        var el = typeof idOrEl === 'string' ? document.getElementById(idOrEl) : idOrEl;
        if (!el) {
            return null;
        }
        try {
            return JSON.parse(el.textContent || '{}');
        } catch (err) {
            return null;
        }
    }

    function fallbackCopy(text, callback) {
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
            if (typeof callback === 'function') {
                callback(true);
            }
        } catch (err) {
            if (typeof callback === 'function') {
                callback(false);
            }
        }
    }

    function copyText(text, callback) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(text).then(function () {
                if (typeof callback === 'function') {
                    callback(true);
                }
            }).catch(function () {
                fallbackCopy(text, callback);
            });
        } else {
            fallbackCopy(text, callback);
        }
    }

    function openQr(url, title) {
        if (typeof window.vgOpenQrModal === 'function') {
            window.vgOpenQrModal(url || window.location.href, title || 'Vietnam Travel Plan');
        }
    }

    function storageGet(key, fallback) {
        try {
            var val = window.localStorage.getItem(key);
            return val === null ? fallback : val;
        } catch (err) {
            return fallback;
        }
    }

    function storageSet(key, value) {
        try {
            window.localStorage.setItem(key, String(value));
            return true;
        } catch (err) {
            return false;
        }
    }

    function storageRemove(key) {
        try {
            window.localStorage.removeItem(key);
        } catch (err) {}
    }

    function announce(elOrId, message) {
        var el = typeof elOrId === 'string' ? document.getElementById(elOrId) : elOrId;
        if (!el) {
            return;
        }
        el.textContent = '';
        setTimeout(function () {
            el.textContent = message;
        }, 20);
    }

    document.addEventListener('click', function (e) {
        var target = e.target;
        var printBtn = target && target.closest ? target.closest('[data-vg-print]') : null;
        if (printBtn && (!e || !e._vgPrinted) && !printBtn.hasAttribute('onclick') && typeof window.print === 'function') {
            if (e) {
                e._vgPrinted = true;
            }
            window.print();
        }
    });

    window.VGToolkit = {
        FX: FX,
        onReady: onReady,
        parseConfig: parseConfig,
        parseJsonScript: parseJsonScript,
        copyText: copyText,
        openQr: openQr,
        storageGet: storageGet,
        storageSet: storageSet,
        storageRemove: storageRemove,
        announce: announce
    };
})();
