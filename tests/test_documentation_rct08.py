"""ES: Protege el índice central y los enlaces documentales definidos en RCT-08.

EN: Protects the central index and documentation links established in RCT-08.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

from apps.common.release_checks import REQUIRED_RELEASE_FILES


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HISTORICAL_ROOT_DOCUMENTS = {
    "QA_FULL_V200.md",
    "UI_UX_V200.md",
    "VINOVA_NEXT_CLOSURE_REPORT.md",
    "VINOVA_PRO_FINAL_REPORT.md",
    "VINOVA_PRO_MASTER_DOCUMENTATION.md",
}


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_readme_points_to_the_single_general_index():
    readme = _source("README.md")

    assert "[`INDICE.md`](INDICE.md)" in readme
    assert not (PROJECT_ROOT / "docs" / "README.md").exists()
    assert "INDICE.md" in REQUIRED_RELEASE_FILES
    assert "docs/README.md" not in REQUIRED_RELEASE_FILES
    assert list(PROJECT_ROOT.glob("**/INDICE.md")) == [PROJECT_ROOT / "INDICE.md"]


def test_general_index_describes_every_first_party_application():
    index = _source("INDICE.md")
    app_names = sorted(
        path.name
        for path in (PROJECT_ROOT / "apps").iterdir()
        if path.is_dir() and path.name != "__pycache__"
    )

    assert app_names
    for app_name in app_names:
        assert f"apps/{app_name}/" in index


def test_current_root_documents_open_with_purpose_and_scope():
    current_documents = sorted(
        path
        for path in (PROJECT_ROOT / "docs").glob("*.md")
        if path.name not in HISTORICAL_ROOT_DOCUMENTS
    )

    for path in current_documents:
        opening = path.read_text(encoding="utf-8")[:900]
        assert "**Propósito" in opening, path.relative_to(PROJECT_ROOT)


def test_first_party_markdown_relative_links_resolve():
    markdown_files = [PROJECT_ROOT / "README.md", PROJECT_ROOT / "INDICE.md"]
    markdown_files.extend((PROJECT_ROOT / "docs").rglob("*.md"))
    markdown_files.extend((PROJECT_ROOT / "installer").rglob("*.md"))

    broken: list[str] = []
    for path in markdown_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        for raw_target in MARKDOWN_LINK_RE.findall(text):
            target = raw_target.strip().strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue
            resolved = path.parent / unquote(target)
            if not resolved.exists():
                broken.append(f"{path.relative_to(PROJECT_ROOT)} -> {target}")

    assert not broken, "Enlaces relativos rotos:\n" + "\n".join(broken)
