(function () {
  'use strict';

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

  let drawerReturnFocus = null;

  function drawerUsesOverlay(drawer) {
    return window.matchMedia(drawer.dataset.drawerQuery || '(max-width: 900px)').matches;
  }

  function drawerOverlay(drawer) {
    return document.querySelector(`[data-drawer-overlay="${drawer.id}"]`);
  }

  function updateDrawerScrollLock() {
    document.body.classList.toggle('drawer-open', Boolean(document.querySelector('[data-drawer].is-open')));
  }

  function closeDrawer(drawer, restoreFocus) {
    if (!drawer) return;
    drawer.classList.remove('is-open');
    const overlay = drawerOverlay(drawer);
    if (overlay) overlay.classList.remove('is-active');
    document.querySelectorAll(`[data-drawer-open="${drawer.id}"]`).forEach((trigger) => {
      trigger.setAttribute('aria-expanded', 'false');
    });
    if (drawerUsesOverlay(drawer)) drawer.setAttribute('aria-hidden', 'true');
    else drawer.removeAttribute('aria-hidden');
    updateDrawerScrollLock();
    if (restoreFocus && drawerReturnFocus && document.contains(drawerReturnFocus)) drawerReturnFocus.focus();
    drawerReturnFocus = null;
  }

  function openDrawer(drawer, trigger) {
    if (!drawer || !drawerUsesOverlay(drawer)) return;
    document.querySelectorAll('[data-drawer].is-open').forEach((open) => closeDrawer(open, false));
    drawerReturnFocus = trigger;
    drawer.classList.add('is-open');
    drawer.setAttribute('aria-hidden', 'false');
    const overlay = drawerOverlay(drawer);
    if (overlay) overlay.classList.add('is-active');
    document.querySelectorAll(`[data-drawer-open="${drawer.id}"]`).forEach((button) => {
      button.setAttribute('aria-expanded', 'true');
    });
    updateDrawerScrollLock();
    const first = drawer.querySelector('[data-drawer-close], a[href], button:not([disabled])');
    if (first) first.focus();
  }

  function syncDrawers() {
    document.querySelectorAll('[data-drawer]').forEach((drawer) => {
      if (drawerUsesOverlay(drawer)) {
        if (!drawer.classList.contains('is-open')) drawer.setAttribute('aria-hidden', 'true');
      } else {
        closeDrawer(drawer, false);
        drawer.removeAttribute('aria-hidden');
      }
    });
  }

  function trapDrawerFocus(event, drawer) {
    if (event.key !== 'Tab') return;
    const focusable = [...drawer.querySelectorAll(
      'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
    )].filter((element) => element.offsetParent !== null);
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

  function bootDrawers() {
    if (document.documentElement.dataset.vinovaDrawersReady === 'true') return;
    document.documentElement.dataset.vinovaDrawersReady = 'true';
    syncDrawers();
    window.addEventListener('resize', syncDrawers);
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

  function bootAutoSubmit(scope) {
    (scope || document).querySelectorAll('[data-auto-submit]').forEach((control) => {
      if (control.dataset.autoSubmitReady) return;
      control.dataset.autoSubmitReady = '1';
      control.addEventListener('change', () => {
        const form = control.form || control.closest('form');
        if (form) form.requestSubmit();
      });
    });
  }

  function bootFavorites(scope) {
    (scope || document).querySelectorAll('[data-favorite]').forEach((button) => {
      if (button.dataset.favoriteReady) return;
      button.dataset.favoriteReady = '1';
      const key = `vinova-favorite-${button.dataset.favoriteKey || button.closest('[data-vehicle]')?.dataset.vehicle || button.id}`;
      try {
        if (window.localStorage.getItem(key) === '1') {
          button.setAttribute('aria-pressed', 'true');
        }
      } catch (error) {
        /* Almacenamiento no disponible: el control queda solo como estado visual. */
      }
      button.addEventListener('click', () => {
        const next = button.getAttribute('aria-pressed') !== 'true';
        button.setAttribute('aria-pressed', next ? 'true' : 'false');
        try {
          if (next) window.localStorage.setItem(key, '1');
          else window.localStorage.removeItem(key);
        } catch (error) {
          /* Estado visual sin persistencia. */
        }
      });
    });
  }

  function activateDetailTab(root, tabName) {
    root.querySelectorAll('[data-detail-tab]').forEach((button) => {
      const selected = button.dataset.detailTab === tabName;
      button.setAttribute('aria-selected', selected ? 'true' : 'false');
      button.tabIndex = selected ? 0 : -1;
    });
    root.querySelectorAll('[data-detail-panel]').forEach((panel) => {
      panel.hidden = panel.dataset.detailPanel !== tabName;
    });
  }

  function bootVehicleDetail(scope) {
    (scope || document).querySelectorAll('[data-detail-tabs]').forEach((root) => {
      if (root.dataset.detailTabsReady === '1') return;
      root.dataset.detailTabsReady = '1';

      root.addEventListener('click', (event) => {
        const tab = event.target.closest('[data-detail-tab]');
        if (tab && root.contains(tab)) activateDetailTab(root, tab.dataset.detailTab);
      });

      root.addEventListener('keydown', (event) => {
        const tab = event.target.closest('[data-detail-tab]');
        if (!tab || !['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(event.key)) return;
        const tabs = [...root.querySelectorAll('[data-detail-tab]')];
        const index = tabs.indexOf(tab);
        let next = index;
        if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
        if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
        if (event.key === 'Home') next = 0;
        if (event.key === 'End') next = tabs.length - 1;
        event.preventDefault();
        activateDetailTab(root, tabs[next].dataset.detailTab);
        tabs[next].focus();
      });
    });

    (scope || document).querySelectorAll('[data-gallery-stage]').forEach((stage) => {
      if (stage.dataset.galleryStageReady === '1') return;
      stage.dataset.galleryStageReady = '1';
      const rail = stage.closest('.vehicle-gallery');
      if (!rail) return;

      const select = (index) => {
        [...stage.querySelectorAll('[data-gallery-image]')].forEach((image, position) => {
          image.hidden = position !== index;
        });
        [...rail.querySelectorAll('[data-gallery-thumb]')].forEach((button, position) => {
          const active = position === index;
          button.classList.toggle('is-active', active);
          button.setAttribute('aria-current', active ? 'true' : 'false');
        });
      };

      rail.addEventListener('click', (event) => {
        const thumb = event.target.closest('[data-gallery-thumb]');
        if (!thumb || !rail.contains(thumb)) return;
        select([...rail.querySelectorAll('[data-gallery-thumb]')].indexOf(thumb));
      });

      const toggle = rail.querySelector('[data-stage-toggle="3d"]');
      const model = rail.querySelector('[data-stage-3d]');
      if (toggle && model) {
        toggle.addEventListener('click', () => {
          const next = toggle.getAttribute('aria-pressed') !== 'true';
          toggle.setAttribute('aria-pressed', next ? 'true' : 'false');
          model.hidden = !next;
          const media = rail.querySelector('[data-gallery-stage]');
          if (media) media.hidden = next;
        });
      }
    });
  }

  function boot(scope) {
    bootDrawers();
    bootSearchableSelects(scope);
    bootImportForm(scope);
    bootVehicleModal(scope);
    bootAutoSubmit(scope);
    bootFavorites(scope);
    bootVehicleDetail(scope);
  }

  document.addEventListener('click', (event) => {
    const drawerTrigger = event.target.closest('[data-drawer-open]');
    if (drawerTrigger) {
      openDrawer(document.getElementById(drawerTrigger.dataset.drawerOpen), drawerTrigger);
      return;
    }

    const drawerClose = event.target.closest('[data-drawer-close]');
    if (drawerClose) {
      closeDrawer(drawerClose.closest('[data-drawer]'), true);
      return;
    }

    const overlay = event.target.closest('[data-drawer-overlay]');
    if (overlay) {
      closeDrawer(document.getElementById(overlay.dataset.drawerOverlay), true);
      return;
    }

    const drawerLink = event.target.closest('[data-drawer] a[href]');
    if (drawerLink) {
      const drawer = drawerLink.closest('[data-drawer]');
      if (drawerUsesOverlay(drawer)) closeDrawer(drawer, false);
    }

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
    const openDrawer = document.querySelector('[data-drawer].is-open');
    if (openDrawer && event.key === 'Escape') {
      event.preventDefault();
      closeDrawer(openDrawer, true);
      return;
    }
    if (openDrawer) trapDrawerFocus(event, openDrawer);
    if (event.key === 'Escape' && modalRoot() && modalRoot().children.length) closeModal();
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { boot(document); });
  } else {
    boot(document);
  }

  document.body.addEventListener('htmx:afterSwap', (event) => boot(event.detail && event.detail.target));
})();
