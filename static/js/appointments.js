/* ES: Estados contextuales de validación para solicitudes de citas. */
/* EN: Contextual validation states for appointment requests. */

(() => {
  "use strict";

  /* ES: El selector de vehículo solo lista los de la sede elegida; el buscador respeta el filtro
     (locationHidden) y el servidor sigue rechazando vehículos de otra sucursal. */
  /* EN: The vehicle select only lists the chosen branch's vehicles; search honours the filter
     (locationHidden) and the server still rejects vehicles from another branch. */
  document.querySelectorAll("form[data-vehicle-branch-filter]").forEach((scope) => {
    const branchSelect = scope.querySelector('select[name="branch"]');
    const vehicleSelect = scope.querySelector('select[name="vehicle"]');
    if (!branchSelect || !vehicleSelect) return;
    const hoursText = scope.querySelector("[data-branch-hours]");
    let emptyNote = null;

    const ensureEmptyNote = () => {
      if (emptyNote) return emptyNote;
      emptyNote = document.createElement("small");
      emptyNote.className = "branch-vehicle-empty";
      emptyNote.setAttribute("role", "status");
      emptyNote.hidden = true;
      const anchor = vehicleSelect.closest(".searchable-select-wrap") || vehicleSelect;
      anchor.insertAdjacentElement("afterend", emptyNote);
      return emptyNote;
    };

    const applyBranch = () => {
      const branchId = branchSelect.value;
      let visible = 0;
      Array.from(vehicleSelect.options).forEach((option) => {
        if (!option.value) return;
        const matches = Boolean(branchId) && option.dataset.branch === branchId;
        option.dataset.locationHidden = matches ? "false" : "true";
        option.hidden = !matches;
        option.disabled = !matches;
        if (matches) visible += 1;
      });
      const selected = vehicleSelect.selectedOptions[0];
      if (selected && selected.value && selected.dataset.locationHidden === "true") vehicleSelect.value = "";
      vehicleSelect.dispatchEvent(new CustomEvent("vinova:options-changed"));
      const note = ensureEmptyNote();
      note.textContent = !branchId
        ? "Elige primero una sede para ver sus vehículos."
        : "Esta sede no tiene vehículos disponibles en este momento. El vehículo es opcional: puedes enviar la solicitud sin elegir uno.";
      note.hidden = visible > 0;
      const chosen = branchSelect.selectedOptions[0];
      if (hoursText && chosen && chosen.dataset.hours) hoursText.textContent = chosen.dataset.hours;
    };

    branchSelect.addEventListener("change", applyBranch);
    /* ES: Esperar a que vinova.js añada el buscador. EN: Wait for vinova.js to add the search box. */
    window.requestAnimationFrame(applyBranch);
  });

  const form = document.querySelector("[data-contextual-validation]");
  if (!form) return;

  const province = form.querySelector('[name="province"]');
  const city = form.querySelector('[name="city"]');
  const branch = form.querySelector('[name="branch"]');
  const normalize = (value) => String(value || "").trim().toLocaleLowerCase("es-EC");

  const suggestBranch = () => {
    if (!province || !city || !branch) return;
    const selectedProvince = normalize(province.value);
    const selectedCity = normalize(city.value);
    const options = Array.from(branch.options).filter((option) => option.value);
    const exact = options.find((option) =>
      selectedProvince && selectedCity &&
      normalize(option.dataset.province) === selectedProvince &&
      normalize(option.dataset.city) === selectedCity
    );
    const sameCity = options.find((option) =>
      selectedCity && normalize(option.dataset.city) === selectedCity
    );
    const sameProvince = options.find((option) =>
      selectedProvince && normalize(option.dataset.province) === selectedProvince
    );
    branch.value = (exact || sameCity || sameProvince || {}).value || "";
    branch.dispatchEvent(new Event("change", { bubbles: true }));
    branch.dispatchEvent(new CustomEvent("vinova:options-changed"));
  };

  [province, city].forEach((locationField) => {
    if (locationField) locationField.addEventListener("change", suggestBranch);
  });

  const markField = (field) => {
    if (!field.matches("input, select, textarea") || field.type === "hidden") return;
    if (!field.dataset.interacted) return;
    field.classList.toggle("is-valid", field.checkValidity() && Boolean(field.value));
    field.classList.toggle("is-invalid", !field.checkValidity());
  };

  form.addEventListener("change", (event) => {
    event.target.dataset.interacted = "true";
    markField(event.target);
  });
  form.addEventListener("blur", (event) => {
    event.target.dataset.interacted = "true";
    markField(event.target);
  }, true);
  form.addEventListener("submit", () => {
    form.querySelectorAll("input, select, textarea").forEach((field) => {
      field.dataset.interacted = "true";
      markField(field);
    });
  });
})();
