/* ==========================================================================
   Scroll Architecture & Horizontal Edge Fade Indicators Manager
   - Keeps natural vertical document scrolling (no trapping fixed-height panes)
   - Synchronizes scroll position safely on destination change
   - Adds translucent left/right scroll edge hints without blocking interaction
   - Locks scroll strictly when mobile drawer or search modal is open
   ========================================================================== */
(function (global) {
  'use strict';

  const scrollMemory = {};
  let resizeObs = null;

  function updateEdgeClasses(wrap, scroller) {
    if (!wrap || !scroller) return;
    const maxScroll = Math.max(0, scroller.scrollWidth - scroller.clientWidth);
    if (maxScroll <= 6) {
      wrap.classList.remove('can-scroll-left', 'can-scroll-right');
      return;
    }
    const left = scroller.scrollLeft;
    wrap.classList.toggle('can-scroll-left', left > 6);
    wrap.classList.toggle('can-scroll-right', left < maxScroll - 6);
  }

  function enhanceHorizontalScroll(rootEl) {
    const scope = rootEl || document;
    const targets = scope.querySelectorAll('.table-wrap, .hscroll-strip');

    if (!resizeObs && typeof global.ResizeObserver === 'function') {
      resizeObs = new global.ResizeObserver(entries => {
        entries.forEach(entry => {
          const wrap = entry.target.closest('.hscroll-wrap');
          if (wrap) updateEdgeClasses(wrap, entry.target);
        });
      });
    }

    targets.forEach(el => {
      if (el.dataset.hscrollBound === '1') {
        if (el.classList.contains('table-wrap')) {
          const isEnUpd = (document.documentElement.lang || 'en').toLowerCase().startsWith('en');
          el.setAttribute('aria-label', isEnUpd ? 'Scrollable data table' : 'Tabela de dados rolável');
        }
        const wrap = el.closest('.hscroll-wrap');
        if (wrap) updateEdgeClasses(wrap, el);
        return;
      }

      let wrap = el.parentElement && el.parentElement.classList.contains('hscroll-wrap')
        ? el.parentElement
        : null;

      if (!wrap && el.parentNode) {
        wrap = document.createElement('div');
        wrap.className = 'hscroll-wrap';
        el.parentNode.insertBefore(wrap, el);
        wrap.appendChild(el);
      }

      el.classList.add('hscroll-scroller');
      el.dataset.hscrollBound = '1';
      if (el.classList.contains('table-wrap')) {
        const isEnTbl = (document.documentElement.lang || 'en').toLowerCase().startsWith('en');
        if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '0');
        if (!el.hasAttribute('role')) el.setAttribute('role', 'region');
        if (!el.hasAttribute('aria-label')) {
          el.setAttribute('aria-label', isEnTbl ? 'Scrollable data table' : 'Tabela de dados rolável');
        }
      }

      const sync = () => updateEdgeClasses(wrap, el);
      el.addEventListener('scroll', sync, { passive: true });
      if (resizeObs) resizeObs.observe(el);
      global.requestAnimationFrame(sync);
    });
  }

  function rememberScroll(routeId) {
    if (!routeId) return;
    scrollMemory[routeId] = global.scrollY || document.documentElement.scrollTop || 0;
  }

  function syncScrollOnNavigate(routeId, focusAnchor, restoreSaved) {
    if (focusAnchor) {
      const target = document.getElementById(focusAnchor);
      if (target) {
        const y = target.getBoundingClientRect().top + (global.scrollY || 0) - 74;
        global.scrollTo({ top: Math.max(0, y), behavior: 'auto' });
        return;
      }
    }
    if (restoreSaved && routeId && typeof scrollMemory[routeId] === 'number') {
      global.scrollTo({ top: scrollMemory[routeId], behavior: 'auto' });
      return;
    }
    global.scrollTo({ top: 0, behavior: 'auto' });
  }

  function setDrawerScrollLock(locked) {
    document.body.style.overflow = locked ? 'hidden' : '';
  }

  global.addEventListener('resize', () => {
    document.querySelectorAll('.hscroll-wrap').forEach(wrap => {
      const scroller = wrap.querySelector('.hscroll-scroller');
      if (scroller) updateEdgeClasses(wrap, scroller);
    });
  }, { passive: true });

  global.WS_SCROLL_MANAGER = {
    enhanceHorizontalScroll,
    rememberScroll,
    syncScrollOnNavigate,
    setDrawerScrollLock
  };
})(window);
