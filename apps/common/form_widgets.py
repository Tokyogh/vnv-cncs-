from __future__ import annotations


def make_searchable_select(field, placeholder="Buscar en la lista..."):
    """Progressive enhancement for large selects.

    The form remains a normal Django select if JavaScript is disabled. With JS,
    Vinova adds a search box above the select to avoid scrolling through very
    large lists.
    """

    field.widget.attrs.setdefault("class", "form-control")
    field.widget.attrs["data-searchable-select"] = "true"
    field.widget.attrs["data-search-placeholder"] = placeholder
    return field
