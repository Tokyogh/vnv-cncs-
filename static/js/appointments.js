/* ES: Estados contextuales de validación para solicitudes de citas. */
/* EN: Contextual validation states for appointment requests. */

(() => {
  "use strict";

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
