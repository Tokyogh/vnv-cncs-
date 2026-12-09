/* ES: Indicadores derivados de la política real; el servidor valida al guardar. */
/* EN: Indicators derived from real policy; the server validates on submit. */

(() => {
  "use strict";

  const csrfToken = () => document.querySelector("input[name='csrfmiddlewaretoken']")?.value || "";

  document.querySelectorAll("[data-password-requirements]").forEach((root) => {
    const field = document.getElementById(root.dataset.passwordField);
    const list = root.querySelector("ul");
    if (!field || !list) return;
    let timer;
    let controller;

    const render = (requirements) => {
      list.replaceChildren(...requirements.map((requirement) => {
        const item = document.createElement("li");
        item.className = requirement.valid ? "is-met" : "is-pending";
        item.textContent = requirement.label;
        return item;
      }));
    };

    const evaluate = async () => {
      controller?.abort();
      controller = new AbortController();
      const body = new URLSearchParams({
        password: field.value,
        username: document.getElementById("id_username")?.value || "",
        email: document.getElementById("id_email")?.value || "",
        first_name: document.getElementById("id_first_name")?.value || "",
        last_name: document.getElementById("id_last_name")?.value || "",
      });
      try {
        const response = await fetch(root.dataset.endpoint, {
          method: "POST",
          headers: {"X-CSRFToken": csrfToken(), "Content-Type": "application/x-www-form-urlencoded"},
          body,
          credentials: "same-origin",
          signal: controller.signal,
        });
        if (!response.ok) return;
        render((await response.json()).requirements || []);
      } catch (error) {
        if (error.name !== "AbortError") root.dataset.unavailable = "true";
      }
    };

    const schedule = () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(evaluate, 350);
    };
    field.addEventListener("input", schedule);
    ["id_username", "id_email", "id_first_name", "id_last_name"].forEach((id) => {
      document.getElementById(id)?.addEventListener("input", schedule);
    });
    evaluate();
  });
})();
