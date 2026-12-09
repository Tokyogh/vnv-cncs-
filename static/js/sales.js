/**
 * ES: Mejora progresiva para autocompletar clientes en ventas rápidas.
 * EN: Progressive enhancement for quick-sale customer identity lookup.
 */
(function () {
  "use strict";

  const panel = document.querySelector("[data-quick-customer]");
  const trigger = panel && panel.querySelector("[data-identity-lookup]");
  if (!panel || !trigger) return;

  const status = panel.querySelector("[data-identity-lookup-status]");
  const form = panel.closest("form");
  const field = (name) => form.querySelector(`[name="${name}"]`);

  trigger.addEventListener("click", async function () {
    const identificationType = field("quick_identification_type");
    const identificationNumber = field("quick_identification_number");
    if (!identificationType.value || !identificationNumber.value.trim()) {
      status.textContent = "Selecciona el tipo e ingresa la identificación.";
      identificationNumber.focus();
      return;
    }
    trigger.disabled = true;
    status.textContent = "Consultando…";
    const payload = new FormData();
    payload.append("identification_type", identificationType.value);
    payload.append("identification_number", identificationNumber.value.trim());
    try {
      const response = await fetch(panel.dataset.identityLookupUrl, {
        method: "POST",
        headers: { "X-CSRFToken": field("csrfmiddlewaretoken").value },
        body: payload,
        credentials: "same-origin",
      });
      const result = await response.json();
      if (!response.ok || !result.configured || !result.found) {
        status.textContent = result.detail || "No se encontraron datos; continúa manualmente.";
        return;
      }
      field("quick_customer_type").value = result.customer_type || "natural";
      field("quick_first_name").value = result.first_name || "";
      field("quick_last_name").value = result.last_name || "";
      field("quick_business_name").value = result.business_name || "";
      status.textContent = "Datos recuperados. Verifícalos antes de guardar.";
    } catch (_error) {
      status.textContent = "La consulta no está disponible; continúa manualmente.";
    } finally {
      trigger.disabled = false;
    }
  });
})();
