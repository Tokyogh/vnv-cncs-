(function () {
  'use strict';

  const THEME_KEY = 'vinova-theme';

  function getSystemTheme() {
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function getStoredTheme() {
    try { return localStorage.getItem(THEME_KEY) || null; } catch (e) { return null; }
  }

  function setStoredTheme(theme) {
    try {
      if (theme === 'system') localStorage.removeItem(THEME_KEY);
      else localStorage.setItem(THEME_KEY, theme);
    } catch (e) {}
  }

  function currentTheme() {
    return document.documentElement.getAttribute('data-theme') || 'light';
  }

  function applyTheme(theme) {
    const resolved = theme === 'dark' || theme === 'light' ? theme : getSystemTheme();
    document.documentElement.setAttribute('data-theme', resolved);
    setStoredTheme(theme === 'dark' || theme === 'light' ? theme : 'system');
    const label = resolved === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro';
    document.querySelectorAll('[data-theme-toggle]').forEach(function (toggle) {
      toggle.setAttribute('aria-label', label);
      toggle.setAttribute('title', label);
    });
  }

  function init() {
    applyTheme(getStoredTheme() || 'system');
  }

  function syncWithSystem() {
    if (!getStoredTheme()) applyTheme('system');
  }

  document.addEventListener('click', function (event) {
    const toggle = event.target.closest('[data-theme-toggle]');
    if (!toggle) return;
    applyTheme(currentTheme() === 'dark' ? 'light' : 'dark');
  });

  if (window.matchMedia) {
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', syncWithSystem);
  }

  init();
})();