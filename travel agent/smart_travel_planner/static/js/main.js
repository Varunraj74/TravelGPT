/**
 * Smart Travel Planner AI — Main JavaScript
 * Global utilities and interaction enhancements.
 */

'use strict';

// ── Navbar scroll effect ────────────────────────────────────────────────────
(function () {
  const nav = document.getElementById('mainNav');
  if (!nav) return;
  const onScroll = () => nav.classList.toggle('scrolled', window.scrollY > 40);
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
})();


// ── Auto-dismiss flash alerts after 5 s ─────────────────────────────────────
(function () {
  document.querySelectorAll('.alert.alert-dismissible').forEach(el => {
    setTimeout(() => {
      if (el.parentNode) {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
        bsAlert && bsAlert.close();
      }
    }, 5000);
  });
})();


// ── Active nav link highlight ───────────────────────────────────────────────
(function () {
  const path = window.location.pathname;
  document.querySelectorAll('#mainNav .nav-link').forEach(link => {
    try {
      if (link.getAttribute('href') && new URL(link.href).pathname === path) {
        link.classList.add('active');
      }
    } catch (_) {}
  });
})();


// ── Animate elements on scroll (IntersectionObserver) ──────────────────────
(function () {
  if (!('IntersectionObserver' in window)) return;
  const targets = document.querySelectorAll('.feature-card, .step-card, .dest-card, .stat-card');
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('fade-in-up');
        obs.unobserve(e.target);
      }
    });
  }, { threshold: 0.12 });
  targets.forEach(t => obs.observe(t));
})();


// ── Favourite toggle (AJAX) ─────────────────────────────────────────────────
document.querySelectorAll('[data-fav-url]').forEach(btn => {
  btn.addEventListener('click', async function () {
    try {
      const res = await fetch(this.dataset.favUrl, { method: 'POST' });
      const data = await res.json();
      const icon = this.querySelector('i');
      if (icon) {
        icon.className = data.is_favorite ? 'bi bi-heart-fill text-danger' : 'bi bi-heart';
      }
      this.title = data.is_favorite ? 'Remove from favourites' : 'Add to favourites';
    } catch (e) {
      console.warn('Favourite toggle error', e);
    }
  });
});


// ── Trip status update (AJAX) ───────────────────────────────────────────────
document.querySelectorAll('[data-status-url]').forEach(sel => {
  sel.addEventListener('change', async function () {
    try {
      await fetch(this.dataset.statusUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: this.value }),
      });
    } catch (e) {
      console.warn('Status update error', e);
    }
  });
});


// ── Weather widget auto-load ─────────────────────────────────────────────────
(function () {
  const widget = document.getElementById('weatherWidget');
  if (!widget) return;
  const { destination, startDate, endDate } = widget.dataset;
  if (!destination) return;

  const params = new URLSearchParams({ destination, start_date: startDate || '', end_date: endDate || '' });
  fetch(`/api/weather?${params}`)
    .then(r => r.json())
    .then(data => {
      widget.innerHTML = `
        <div class="d-flex align-items-center gap-2">
          <span class="fs-4">${data.daily?.[0]?.icon || '🌡️'}</span>
          <div>
            <div class="small fw-semibold">${data.destination}</div>
            <div class="x-small text-muted">${data.summary || ''}</div>
          </div>
        </div>`;
    })
    .catch(() => { widget.innerHTML = '<span class="text-muted x-small">Weather unavailable</span>'; });
})();


// ── Format currency inputs ──────────────────────────────────────────────────
document.querySelectorAll('input[name="budget"]').forEach(input => {
  input.addEventListener('blur', function () {
    const val = parseFloat(this.value.replace(/,/g, ''));
    if (!isNaN(val)) this.value = val.toFixed(0);
  });
});


// ── Tooltip init ─────────────────────────────────────────────────────────────
(function () {
  const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipEls.forEach(el => new bootstrap.Tooltip(el));
})();


// ── Confirm dangerous actions ─────────────────────────────────────────────────
document.querySelectorAll('[data-confirm]').forEach(el => {
  el.addEventListener('click', function (e) {
    if (!confirm(this.dataset.confirm)) e.preventDefault();
  });
});
