from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from playwright.sync_api import Page


def select_first_nonempty(page: Page, name: str, *, required: bool = True) -> str:
    locator = page.locator(f"select[name='{name}']")
    if locator.count() == 0:
        if required:
            raise AssertionError(f"No existe el selector requerido {name!r}.")
        return ""
    values = locator.locator("option").evaluate_all(
        "options => options.map(option => ({value: option.value, disabled: option.disabled}))"
    )
    for option in values:
        value = str(option.get("value") or "")
        if value and not option.get("disabled"):
            locator.select_option(value)
            return value
    if required:
        raise AssertionError(f"El selector {name!r} no tiene opciones válidas.")
    return ""


def fill_if_present(page: Page, name: str, value: object) -> bool:
    locator = page.locator(f"[name='{name}']")
    if locator.count() == 0:
        return False
    locator.first.fill(str(value))
    return True


def select_value_if_present(page: Page, name: str, value: str) -> bool:
    locator = page.locator(f"select[name='{name}']")
    if locator.count() == 0:
        return False
    available = locator.locator(f"option[value='{value}']").count() > 0
    if available:
        locator.select_option(value)
    return available


def assert_no_overflow(page: Page) -> None:
    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 2"
    )
    if overflow:
        raise AssertionError(f"Se detectó overflow horizontal en {page.url}.")


def unlabeled_controls(page: Page) -> list[str]:
    return page.evaluate(
        """
        () => [...document.querySelectorAll('input:not([type=hidden]), select, textarea')]
          .filter(el => {
            if (el.disabled) return false;
            const id = el.id;
            const explicit = id && document.querySelector(`label[for="${CSS.escape(id)}"]`);
            const wrapped = el.closest('label');
            const aria = el.getAttribute('aria-label') || el.getAttribute('aria-labelledby');
            return !explicit && !wrapped && !aria;
          })
          .map(el => el.name || el.id || el.tagName)
        """
    )
