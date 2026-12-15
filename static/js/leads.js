/* ES: Filtra selecciones de test drive según compatibilidad de sucursal. */
/* EN: Filters test-drive choices by branch compatibility. */
(function () {
  'use strict';
  document.querySelectorAll('[data-test-drive-form]').forEach(function (form) {
    const branch = form.querySelector('[name="branch"]');
    const vehicle = form.querySelector('[name="vehicle"]');
    const advisor = form.querySelector('[name="advisor"]');
    if (!branch || !vehicle || !advisor) return;

    function filterSelect(select) {
      const branchId = branch.value;
      Array.from(select.options).forEach(function (option) {
        if (!option.value) return;
        const allowed = option.dataset.branchIds || '';
        const compatible = Boolean(branchId) && (allowed === '*' || allowed.split(',').includes(branchId));
        option.dataset.locationHidden = compatible ? 'false' : 'true';
        option.disabled = !compatible;
        option.hidden = !compatible;
      });
      const current = select.options[select.selectedIndex];
      if (current && current.disabled) select.value = '';
      select.dispatchEvent(new CustomEvent('vinova:options-changed'));
    }

    function refresh() {
      filterSelect(vehicle);
      filterSelect(advisor);
    }
    branch.addEventListener('change', refresh);
    refresh();
  });
})();
