/* ES: Estados contextuales de validación para solicitudes de citas. */
/* EN: Contextual validation states for appointment requests. */

(() => {
  "use strict";

  const form = document.querySelector("[data-contextual-validation]");
  if (!form) return;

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
