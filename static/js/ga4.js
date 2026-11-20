/* ES: Inicializa GA4 con eventos cerrados y sin parámetros personales. */
/* EN: Initializes GA4 with a closed event set and no personal parameters. */

(function () {
  'use strict';

  const meta = document.querySelector('meta[name="vinova-ga4"]');
  const consent = window.VinovaConsent;
  if (!meta || !consent || !consent.allows('analytics')) return;

  const measurementId = meta.content;
  if (!/^G-[A-Z0-9]{10}$/.test(measurementId)) return;

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };

  // ES: El contrato cerrado impide emitir eventos o identificadores no autorizados.
  // EN: The closed contract prevents unauthorized events or identifiers from being sent.
  const allowedEvents = new Set((meta.dataset.events || '').split(',').filter(Boolean));
  const contractEvents = new Set([
    'page_view',
    'view_item_list',
    'view_item',
    'select_item',
    'generate_lead',
    'contact_click',
    'appointment_request',
    'finance_simulator_use',
    'add_to_wishlist',
  ]);

  function permitted(eventName) {
    return contractEvents.has(eventName) && allowedEvents.has(eventName);
  }

  function safeItemId(value) {
    const normalized = String(value || '').trim();
    return /^[A-Za-z0-9_-]{1,80}$/.test(normalized) ? normalized : '';
  }

  function track(eventName, options) {
    if (!permitted(eventName)) return false;
    const payload = { send_to: measurementId };
    const itemId = safeItemId(options && options.itemId);
    if (itemId && ['view_item', 'select_item', 'add_to_wishlist'].includes(eventName)) {
      payload.items = [{ item_id: itemId }];
    }
    window.gtag('event', eventName, payload);
    return true;
  }

  window.gtag('consent', 'default', {
    analytics_storage: 'granted',
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
  });
  window.gtag('set', {
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
  });
  window.gtag('config', measurementId, { send_page_view: false });

  if (permitted('page_view')) {
    window.gtag('event', 'page_view', {
      page_location: window.location.origin + window.location.pathname,
      page_title: document.title.slice(0, 120),
      send_to: measurementId,
    });
  }

  document.addEventListener('click', (event) => {
    const target = event.target.closest('[data-ga4-event]');
    if (!target) return;
    track(target.dataset.ga4Event, { itemId: target.dataset.ga4ItemId });
  });

  window.VinovaAnalytics = Object.freeze({ track });

  const tag = document.createElement('script');
  tag.async = true;
  tag.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(measurementId)}`;
  document.head.appendChild(tag);
})();
