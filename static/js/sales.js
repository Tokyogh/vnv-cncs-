/** Progressive commercial-form adaptation and identity lookup. */
(function () {
  "use strict";
  const form = document.querySelector("[data-sales-form]");
  if (!form) return;
  const field = (name) => form.querySelector(`[name="${name}"]`);
  const wrapper = (name) => field(name) && field(name).closest(".form-field");
  const panel = form.querySelector("[data-quick-customer]");
  const trigger = panel && panel.querySelector("[data-identity-lookup]");
  const status = panel && panel.querySelector("[data-identity-lookup-status]");
  const customerDataNode = document.getElementById("sale-customer-data");
  let customers = {};
  try { customers = customerDataNode ? JSON.parse(customerDataNode.textContent) : {}; } catch (_error) { customers = {}; }
  const parseAmount = (raw) => {
    if (raw === null || raw === undefined) return 0;
    const text = String(raw).replace(/\u00a0|\u202f/g, " ").trim();
    if (!text) return 0;
    if (/^[+-]?\d{1,3}[.,]\d{3}$/.test(text)) return null;
    let normalized = null;
    if (/^[+-]?\d+$/.test(text)) {
      normalized = text;
    } else if (/^[+-]?\d{1,3}(?:\.\d{3})+,\d+$/.test(text)) {
      normalized = text.replace(/\./g, "").replace(",", ".");
    } else if (/^[+-]?\d{1,3}(?:,\d{3})+\.\d+$/.test(text)) {
      normalized = text.replace(/,/g, "");
    } else if (/^[+-]?\d{1,3}(?:\s\d{3})+[.,]\d+$/.test(text)) {
      normalized = text.replace(/\s+/g, "").replace(",", ".");
    } else if (/^[+-]?\d{1,3}(?:\.\d{3}){2,}$/.test(text) || /^[+-]?\d{1,3}(?:,\d{3}){2,}$/.test(text) || /^[+-]?\d{1,3}(?:\s\d{3})+$/.test(text)) {
      normalized = text.replace(/[.,\s]/g, "");
    } else if (/^[+-]?(?:\d+[.,]\d+|[.,]\d+)$/.test(text)) {
      normalized = text.replace(",", ".");
    }
    if (normalized === null) return null;
    const value = Number(normalized);
    return Number.isFinite(value) ? value : null;
  };
  const roundMoney = (value) => {
    const cents = Math.round((value || 0) * 100);
    return cents / 100;
  };
  const formatMoneyEcuador = (value) => {
    const cents = Math.round((value || 0) * 100);
    const sign = cents < 0 ? "-" : "";
    const absCents = Math.abs(cents);
    const intPart = Math.floor(absCents / 100);
    const decPart = absCents % 100;
    const intStr = intPart.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    return `${sign}${intStr},${decPart.toString().padStart(2, "0")}`;
  };
  const money = (value) => `$${formatMoneyEcuador(value)}`;

  function updateOperationFields() {
    const kindField = field("kind");
    if (!kindField) return;
    const kind = kindField.value;
    const quoteDate = wrapper("valid_until");
    const reservationDate = wrapper("reserved_until");
    if (quoteDate) quoteDate.hidden = kind !== "quote";
    if (reservationDate) reservationDate.hidden = kind !== "reservation";
    if (kind !== "quote" && field("valid_until")) field("valid_until").value = "";
    if (kind !== "reservation" && field("reserved_until")) field("reserved_until").value = "";
    const heading = form.querySelector("[data-operation-heading]");
    if (heading) heading.textContent = {
      quote: "Datos de la cotización",
      reservation: "Datos de la reserva",
      sale: "Datos de la venta",
    }[kind] || "Datos de la operación";
  }

  function updateVehicles() {
    const branchId = field("branch").value;
    const vehicle = field("vehicle");
    Array.from(vehicle.options).forEach((option) => {
      if (!option.value) return;
      const unavailable = Boolean(branchId && option.dataset.branchId !== branchId);
      option.dataset.locationHidden = unavailable ? "true" : "false";
      option.hidden = unavailable;
      option.disabled = unavailable;
    });
    const selected = vehicle.selectedOptions[0];
    if (selected && selected.disabled) vehicle.value = "";
    vehicle.dispatchEvent(new CustomEvent("vinova:options-changed"));
    const active = vehicle.selectedOptions[0];
    field("vehicle_price").value = active && active.value ? (active.dataset.price || "0.00") : "0.00";
    updateTotals();
  }

  function updateCustomer() {
    const customer = customers[field("customer").value] || null;
    const values = {
      quick_customer_type: customer && customer.type,
      quick_identification_type: customer && customer.identification_type,
      quick_identification_number: customer && customer.identification,
      quick_first_name: customer && customer.first_name,
      quick_last_name: customer && customer.last_name,
      quick_business_name: customer && customer.business_name,
      quick_email: customer && customer.email,
      quick_phone: customer && customer.phone,
    };
    Object.keys(values).forEach((name) => {
      const input = field(name);
      if (customer) input.value = values[name] || "";
      input.readOnly = Boolean(customer);
      if (input.tagName === "SELECT") input.disabled = Boolean(customer);
    });
    field("quick_create_profile").disabled = Boolean(customer);
    if (customer) field("quick_create_profile").checked = false;
    if (trigger) trigger.disabled = Boolean(customer);
    if (status) status.textContent = customer ? "Datos autocompletados desde el expediente seleccionado." : "Sin expediente seleccionado: registra los datos comerciales manualmente.";
  }

  function updateTotals() {
    const parsedPrice = parseAmount(field("vehicle_price").value);
    const price = roundMoney(Math.max(parsedPrice === null ? 0 : parsedPrice, 0));
    const parsedDiscount = parseAmount(field("vehicle_discount").value);
    const discount = roundMoney(Math.min(Math.max(parsedDiscount === null ? 0 : parsedDiscount, 0), price));
    const subtotal = roundMoney(Math.max(price - discount, 0));
    const rawTaxRate = field("tax_rate").value;
    const parsedTaxRate = rawTaxRate && String(rawTaxRate).trim() ? parseAmount(rawTaxRate) : 15;
    const taxRate = parsedTaxRate === null ? 0 : Math.max(parsedTaxRate, 0);
    const tax = roundMoney(subtotal * (taxRate / 100));
    const values = {price, discount, subtotal, tax, final: roundMoney(subtotal + tax)};
    Object.keys(values).forEach((key) => {
      const output = form.querySelector(`[data-total-${key}]`);
      if (output) output.textContent = money(values[key]);
    });
  }

  if (field("kind")) field("kind").addEventListener("change", updateOperationFields);
  field("branch").addEventListener("change", updateVehicles);
  field("vehicle").addEventListener("change", updateVehicles);
  field("customer").addEventListener("change", updateCustomer);
  field("vehicle_discount").addEventListener("input", updateTotals);
  field("tax_rate").addEventListener("input", updateTotals);

  if (trigger) trigger.addEventListener("click", async function () {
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
      const response = await fetch(panel.dataset.identityLookupUrl, {method: "POST", headers: {"X-CSRFToken": field("csrfmiddlewaretoken").value}, body: payload, credentials: "same-origin"});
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

  updateOperationFields();
  updateVehicles();
  updateCustomer();
  updateTotals();
})();
