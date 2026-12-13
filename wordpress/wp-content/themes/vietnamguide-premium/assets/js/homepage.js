(function () {
  'use strict';

  document.documentElement.classList.add('vg-js');

  var header = document.querySelector('[data-vg-header]');
  var menuToggle = document.querySelector('[data-vg-menu-toggle]');
  var navigation = document.querySelector('[data-vg-navigation]');
  var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var desktopViewport = window.matchMedia('(min-width: 961px)');

  function closeMenu() {
    if (menuToggle) {
      menuToggle.setAttribute('aria-expanded', 'false');
    }

    if (navigation) {
      navigation.classList.remove('is-open');
    }

    document.body.classList.remove('vg-menu-open');
  }

  function handleViewportChange(event) {
    if (event.matches) {
      closeMenu();
    }
  }

  if (desktopViewport.addEventListener) {
    desktopViewport.addEventListener('change', handleViewportChange);
  } else if (desktopViewport.addListener) {
    desktopViewport.addListener(handleViewportChange);
  }

  if (menuToggle && navigation) {
    menuToggle.addEventListener('click', function () {
      var isOpen = menuToggle.getAttribute('aria-expanded') === 'true';

      menuToggle.setAttribute('aria-expanded', String(!isOpen));
      navigation.classList.toggle('is-open', !isOpen);
      document.body.classList.toggle('vg-menu-open', !isOpen);
      if (!isOpen) {
        var firstNavLink = navigation.querySelector('a[href], button:not([disabled])');
        if (firstNavLink && typeof firstNavLink.focus === 'function') {
          firstNavLink.focus();
        }
      }
    });

    navigation.querySelectorAll('a').forEach(function (anchor) {
      anchor.addEventListener('click', closeMenu);
    });
  }

  var megaParents = document.querySelectorAll('.vg-has-megamenu');
  megaParents.forEach(function (parent) {
    var trigger = parent.querySelector(':scope > a');
    if (trigger) {
      trigger.setAttribute('aria-haspopup', 'true');
      trigger.setAttribute('aria-expanded', 'false');
    }
    parent.addEventListener('mouseenter', function () {
      parent.classList.remove('is-dismissed');
      if (trigger) trigger.setAttribute('aria-expanded', 'true');
    });
    parent.addEventListener('mouseleave', function () {
      parent.classList.remove('is-dismissed');
      if (trigger) trigger.setAttribute('aria-expanded', 'false');
    });
    parent.addEventListener('focusin', function () {
      parent.classList.remove('is-dismissed');
      if (trigger) trigger.setAttribute('aria-expanded', 'true');
    });
    parent.addEventListener('focusout', function (ev) {
      if (!parent.contains(ev.relatedTarget)) {
        parent.classList.remove('is-dismissed');
        if (trigger) trigger.setAttribute('aria-expanded', 'false');
      }
    });
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      if (menuToggle && menuToggle.getAttribute('aria-expanded') === 'true') {
        event.preventDefault();
        closeMenu();
        menuToggle.focus();
        return;
      }
      var activeMega = document.activeElement && document.activeElement.closest
        ? document.activeElement.closest('.vg-has-megamenu')
        : null;
      var hoveredMega = document.querySelector('.vg-has-megamenu:hover');
      var targetMega = activeMega || hoveredMega;
      if (targetMega) {
        event.preventDefault();
        targetMega.classList.add('is-dismissed');
        var megaTrigger = targetMega.querySelector(':scope > a');
        if (megaTrigger) {
          megaTrigger.setAttribute('aria-expanded', 'false');
          if (activeMega) {
            megaTrigger.focus();
          }
        }
        return;
      }
    }

    if (
      event.key === 'Tab' &&
      menuToggle &&
      navigation &&
      menuToggle.getAttribute('aria-expanded') === 'true'
    ) {
      var navFocusables = Array.prototype.slice.call(
        navigation.querySelectorAll('a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])')
      ).filter(function (el) {
        return el.offsetParent !== null;
      });
      if (navFocusables.length > 0) {
        var firstEl = menuToggle;
        var lastEl = navFocusables[navFocusables.length - 1];
        if (event.shiftKey && document.activeElement === firstEl) {
          event.preventDefault();
          lastEl.focus();
        } else if (!event.shiftKey && document.activeElement === lastEl) {
          event.preventDefault();
          firstEl.focus();
        }
      }
    }
  });

  function updateHeader() {
    if (header) {
      header.classList.toggle('is-scrolled', window.scrollY > 32);
    }
  }

  updateHeader();
  window.addEventListener('scroll', updateHeader, { passive: true });

  var revealItems = document.querySelectorAll('[data-vg-reveal]');
  revealItems.forEach(function (item) {
    item.classList.add('is-visible');
  });

  var backToTop = document.querySelector('[data-vg-back-to-top]');
  if (backToTop) {
    function toggleBackToTop() {
      backToTop.classList.toggle('is-visible', window.scrollY > 480);
    }
    window.addEventListener('scroll', toggleBackToTop, { passive: true });
    toggleBackToTop();
    backToTop.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: reducedMotion ? 'auto' : 'smooth' });
      var main = document.getElementById('main');
      if (main && main.focus) {
        main.focus({ preventScroll: true });
      }
    });
  }

  function announceA11y(message) {
    var announcer = document.getElementById('vg-a11y-announcer');
    if (!announcer) {
      announcer = document.createElement('div');
      announcer.id = 'vg-a11y-announcer';
      announcer.className = 'vg-sr-only';
      announcer.setAttribute('aria-live', 'polite');
      announcer.setAttribute('aria-atomic', 'true');
      document.body.appendChild(announcer);
    }
    announcer.textContent = '';
    setTimeout(function () {
      announcer.textContent = message;
    }, 40);
  }

  function fallbackCopyText(text, onSuccess, onError) {
    try {
      var textarea = document.createElement('textarea');
      textarea.value = text;
      textarea.setAttribute('readonly', '');
      textarea.style.position = 'fixed';
      textarea.style.opacity = '0';
      textarea.style.left = '-9999px';
      document.body.appendChild(textarea);
      textarea.select();
      var successful = document.execCommand('copy');
      document.body.removeChild(textarea);
      if (successful) {
        onSuccess();
      } else if (onError) {
        onError();
      }
    } catch (err) {
      if (onError) {
        onError();
      }
    }
  }

  function copyCurrentUrl(onSuccess, onError) {
    var url = window.location.href;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(onSuccess).catch(function () {
        fallbackCopyText(url, onSuccess, onError);
      });
    } else {
      fallbackCopyText(url, onSuccess, onError);
    }
  }

  document.addEventListener('click', function (e) {
    var target = e.target;
    var copyBtn = target && target.closest ? target.closest('[data-vg-copy-link]') : null;
    if (!copyBtn) {
      return;
    }
    copyCurrentUrl(function () {
      var textSpan = copyBtn.querySelector('.vg-copy-link__text');
      if (textSpan) {
        if (!copyBtn.dataset.vgOrigLabel) {
          copyBtn.dataset.vgOrigLabel = textSpan.textContent;
        }
        if (copyBtn._vgCopyTimer) {
          clearTimeout(copyBtn._vgCopyTimer);
        }
        textSpan.textContent = 'Link copied';
        copyBtn.classList.add('is-copied');
        announceA11y('Link copied to clipboard');
        copyBtn._vgCopyTimer = setTimeout(function () {
          textSpan.textContent = copyBtn.dataset.vgOrigLabel || 'Copy link';
          copyBtn.classList.remove('is-copied');
        }, 2400);
      }
    });
  });

  document.addEventListener('keydown', function (e) {
    var active = document.activeElement;
    var activeTag = active ? active.tagName : '';
    var isEditable = Boolean(active && (active.isContentEditable || ['INPUT', 'TEXTAREA', 'SELECT'].indexOf(activeTag) !== -1));
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey && !isEditable) {
      var searchInput = document.querySelector('.search-field, .wp-block-search__input, input[type="search"]');
      if (searchInput) {
        e.preventDefault();
        searchInput.focus();
        searchInput.select();
      }
    }
  });
}());
