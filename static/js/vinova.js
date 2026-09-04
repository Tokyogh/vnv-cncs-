(function () {
  'use strict';

  var THEME_KEY = 'vinova-theme';

  function getSystemTheme() {
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function getStoredTheme() {
    try { return localStorage.getItem(THEME_KEY) || null; } catch (e) { return null; }
  }

  function applyTheme(theme) {
    var resolved = theme === 'system' ? getSystemTheme() : theme;
    document.documentElement.setAttribute('data-theme', resolved);
    try { if (theme === 'system') localStorage.removeItem(THEME_KEY); else localStorage.setItem(THEME_KEY, theme); } catch (e) {}
    var darkLabel = 'Cambiar a modo claro';
    var lightLabel = 'Cambiar a modo oscuro';
    document.querySelectorAll('[data-theme-toggle]').forEach(function (t) {
      var isDark = resolved === 'dark';
      t.setAttribute('aria-label', isDark ? darkLabel : lightLabel);
      t.setAttribute('title', isDark ? darkLabel : lightLabel);
    });
  }

  function initTheme() {
    var stored = getStoredTheme();
    applyTheme(stored || 'system');
    if (window.matchMedia) {
      window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function () {
        if (!getStoredTheme()) applyTheme('system');
      });
    }
  }

  function bootThemeToggle(scope) {
    (scope || document).querySelectorAll('[data-theme-toggle]').forEach(function (toggle) {
      if (toggle.dataset.themeInit) return;
      toggle.dataset.themeInit = 'true';
      toggle.addEventListener('click', function () {
        var current = document.documentElement.getAttribute('data-theme');
        applyTheme(current === 'dark' ? 'light' : 'dark');
      });
    });
  }

  function normalize(value) {
    return (value || '')
      .toString()
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '');
  }

  function enhanceSelect(select) {
    if (!select || select.dataset.enhancedSearch === 'true') return;
    select.dataset.enhancedSearch = 'true';

    const wrapper = document.createElement('div');
    wrapper.className = 'searchable-select-wrap';

    const input = document.createElement('input');
    input.type = 'search';
    input.className = 'form-control searchable-select-input';
    input.placeholder = select.dataset.searchPlaceholder || 'Buscar en la lista...';
    input.autocomplete = 'off';
    input.setAttribute('aria-label', input.placeholder);

    select.parentNode.insertBefore(wrapper, select);
    wrapper.appendChild(input);
    wrapper.appendChild(select);

    const original = [...select.options].map((option) => ({
      value: option.value,
      text: option.text,
      option,
    }));

    original.forEach(({ option }) => {
      if (option.disabled) option.dataset.originalDisabled = 'true';
    });

    function filter() {
      const query = normalize(input.value);
      let visible = 0;
      original.forEach(({ option, text, value }) => {
        const keep = !query || normalize(text).includes(query) || normalize(value).includes(query);
        option.hidden = !keep;
        option.disabled = option.dataset.originalDisabled === 'true';
        if (keep) visible += 1;
      });
      wrapper.dataset.empty = visible ? 'false' : 'true';
    }

    input.addEventListener('input', filter);
    if (select.multiple) {
      const help = document.createElement('small');
      help.className = 'searchable-select-help';
      help.textContent = 'Puedes mantener Ctrl presionado para seleccionar varios elementos.';
      wrapper.appendChild(help);
    }
  }

  function bootSearchableSelects(scope) {
    (scope || document)
      .querySelectorAll('select[data-searchable-select="true"]')
      .forEach(enhanceSelect);
  }

  function bootImportForm(scope) {
    const root = scope || document;
    const typeSelect = root.querySelector('#id_import_type') || document.getElementById('id_import_type');
    if (!typeSelect || typeSelect.dataset.vinovaImportReady === 'true') return;
    typeSelect.dataset.vinovaImportReady = 'true';

    const form = typeSelect.closest('form') || document;
    const vehicleFields = form.querySelectorAll('.vehicle-only-field');
    function updateVehicleFields() {
      const visible = typeSelect.value === 'vehicles';
      vehicleFields.forEach((field) => {
        field.hidden = !visible;
        const checkbox = field.querySelector('input[type="checkbox"]');
        if (checkbox && !visible) checkbox.checked = false;
      });
    }
    typeSelect.addEventListener('change', updateVehicleFields);
    updateVehicleFields();
  }

  function modalRoot() {
    return document.getElementById('modal-root');
  }

  function closeModal() {
    const root = modalRoot();
    if (!root) return;
    const returnFocusId = root.dataset.returnFocusId;
    root.innerHTML = '';
    document.body.classList.remove('modal-open');
    if (returnFocusId) {
      const trigger = document.getElementById(returnFocusId);
      if (trigger) trigger.focus();
    }
    delete root.dataset.returnFocusId;
  }

  function activateModalTab(modal, tabName) {
    modal.querySelectorAll('[data-modal-tab]').forEach((button) => {
      const selected = button.dataset.modalTab === tabName;
      button.classList.toggle('active', selected);
      button.setAttribute('aria-selected', selected ? 'true' : 'false');
      button.tabIndex = selected ? 0 : -1;
    });
    modal.querySelectorAll('[data-modal-panel]').forEach((panel) => {
      panel.hidden = panel.dataset.modalPanel !== tabName;
    });
  }

  function activateGalleryImage(modal, selectedIndex) {
    const images = [...modal.querySelectorAll('[data-gallery-image]')];
    const buttons = [...modal.querySelectorAll('[data-gallery-thumb]')];
    images.forEach((image, index) => {
      image.hidden = index !== selectedIndex;
    });
    buttons.forEach((button, index) => {
      const selected = index === selectedIndex;
      button.classList.toggle('active', selected);
      button.setAttribute('aria-current', selected ? 'true' : 'false');
    });
  }

  function trapModalFocus(event, modal) {
    if (event.key !== 'Tab') return;
    const focusable = [...modal.querySelectorAll(
      'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
    )].filter((element) => !element.hidden && element.offsetParent !== null);
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  function bootVehicleModal(scope) {
    const root = modalRoot();
    const modal = (scope || document).querySelector('[data-vinova-modal]')
      || (root && root.querySelector('[data-vinova-modal]'));
    if (!modal || modal.dataset.vinovaModalReady === 'true') return;
    modal.dataset.vinovaModalReady = 'true';
    document.body.classList.add('modal-open');

    activateModalTab(modal, 'gallery');
    activateGalleryImage(modal, 0);

    modal.addEventListener('click', (event) => {
      const closeButton = event.target.closest('[data-modal-close]');
      if (closeButton) {
        closeModal();
        return;
      }
      const tabButton = event.target.closest('[data-modal-tab]');
      if (tabButton) {
        activateModalTab(modal, tabButton.dataset.modalTab);
        tabButton.focus();
        return;
      }
      const thumb = event.target.closest('[data-gallery-thumb]');
      if (thumb) {
        const buttons = [...modal.querySelectorAll('[data-gallery-thumb]')];
        activateGalleryImage(modal, buttons.indexOf(thumb));
      }
    });

    modal.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        event.preventDefault();
        closeModal();
        return;
      }
      const selectedTab = event.target.closest('[data-modal-tab]');
      if (selectedTab && ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) {
        event.preventDefault();
        const tabs = [...modal.querySelectorAll('[data-modal-tab]')];
        const current = tabs.indexOf(selectedTab);
        let next = current;
        if (event.key === 'ArrowRight') next = (current + 1) % tabs.length;
        if (event.key === 'ArrowLeft') next = (current - 1 + tabs.length) % tabs.length;
        if (event.key === 'Home') next = 0;
        if (event.key === 'End') next = tabs.length - 1;
        activateModalTab(modal, tabs[next].dataset.modalTab);
        tabs[next].focus();
        return;
      }
      trapModalFocus(event, modal);
    });

    const backdrop = modal.closest('.modal-backdrop');
    if (backdrop) {
      backdrop.addEventListener('mousedown', (event) => {
        if (event.target === backdrop) closeModal();
      });
    }

    const closeButton = modal.querySelector('[data-modal-close]');
    if (closeButton) closeButton.focus();
  }

  function boot(scope) {
    bootSearchableSelects(scope);
    bootImportForm(scope);
    bootVehicleModal(scope);
    bootThemeToggle(scope);
  }

  document.addEventListener('click', (event) => {
    const printButton = event.target.closest('[data-print-page]');
    if (printButton) {
      window.print();
      return;
    }

    const modalTrigger = event.target.closest('[hx-target="#modal-root"]');
    if (modalTrigger) {
      if (!modalTrigger.id) modalTrigger.id = `vinova-modal-trigger-${Date.now()}`;
      const root = modalRoot();
      if (root) root.dataset.returnFocusId = modalTrigger.id;
    }
  });

  document.addEventListener('submit', (event) => {
    const form = event.target.closest('form[data-confirm]');
    if (form && !window.confirm(form.dataset.confirm)) event.preventDefault();
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && modalRoot() && modalRoot().children.length) closeModal();
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { initTheme(); boot(document); });
  } else {
    initTheme();
    boot(document);
  }

  document.body.addEventListener('htmx:afterSwap', (event) => boot(event.detail && event.detail.target));
})();
