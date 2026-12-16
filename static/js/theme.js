/* ES: Implementa interacción de navegador para static/js/theme; backend conserva la autoridad. */
/* EN: Implements browser interaction for static/js/theme; the backend remains authoritative. */
  /* ES: El tema combina preferencia local y sistema; fallos de storage mantienen una experiencia funcional. */
  /* EN: Theme state combines local and system preference; storage failures keep the experience functional. */
(function () {
  'use strict';

  const THEME_KEY = 'vinova-theme';
  /* ES: El tema combina preferencia local y sistema; fallos de storage mantienen una experiencia funcional. */
  /* EN: Theme state combines local and system preference; storage failures keep the experience functional. */

  function preferencesAllowed() {
    return Boolean(window.VinovaConsent && window.VinovaConsent.allows('preferences'));
  }

  /* ES: sessionStorage conserva la elección durante la sesión aunque no se acepten cookies opcionales;
         localStorage (persistente) solo con consentimiento de preferencias.
     EN: sessionStorage keeps the choice for the session even without optional cookies;
         localStorage (persistent) only with preferences consent. */
  function validTheme(value) {
    return value === 'dark' || value === 'light' ? value : null;
  }

  function getStoredTheme() {
    let theme = null;
    try { theme = validTheme(sessionStorage.getItem(THEME_KEY)); } catch (e) {}
    if (!theme && preferencesAllowed()) {
      try { theme = validTheme(localStorage.getItem(THEME_KEY)); } catch (e) {}
    }
    return theme;
  }

  function setStoredTheme(theme) {
    if (!validTheme(theme)) return;
    try { sessionStorage.setItem(THEME_KEY, theme); } catch (e) {}
    if (!preferencesAllowed()) return;
    try { localStorage.setItem(THEME_KEY, theme); } catch (e) {}
  }

  function currentTheme() {
    return document.documentElement.getAttribute('data-theme') || 'light';
  }

  function toggleLabel(resolved) {
    return resolved === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro';
  }

  function refreshToggleLabels() {
    const resolved = currentTheme() === 'dark' ? 'dark' : 'light';
    const label = toggleLabel(resolved);
    document.querySelectorAll('[data-theme-toggle]').forEach(function (toggle) {
      toggle.setAttribute('aria-label', label);
      toggle.setAttribute('title', label);
    });
  }

  function applyTheme(theme, persist) {
    const resolved = validTheme(theme) || 'light';
    document.documentElement.setAttribute('data-theme', resolved);
    if (persist) setStoredTheme(resolved);
    refreshToggleLabels();
  }

  function init() {
    /* ES: Sin elección previa se arranca en claro (no se sigue el tema del sistema).
       EN: Without a previous choice start in light (system theme is not followed). */
    applyTheme(getStoredTheme() || 'light', false);
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', refreshToggleLabels);
    } else {
      refreshToggleLabels();
    }
  }

  document.addEventListener('click', function (event) {
    const toggle = event.target.closest('[data-theme-toggle]');
    if (!toggle) return;
    applyTheme(currentTheme() === 'dark' ? 'light' : 'dark', true);
  });

  init();
})();
