"""Reference pages agree with the catalog they cite.

`docs/reference/capabilities/` holds one page per chosen capability, and the table under
"Running a model today" in `docs/reference/consumers.md` names each declared consumer with the
capabilities it uses. Both are read here against `catalog/`, so a chosen capability or a consumer
that changes fails until the pages agree. The capability pages' status lines name model keys and
are not checked: the catalog spec says a chosen model change needs no document edit. Each
capability page also declares the same five level-two sections in the same order.
"""

import re

from local_models.core import catalog
from local_models.core.paths import REPO

REFERENCE = REPO / "docs" / "reference"
CONSUMERS_HEADING = "## Running a model today"
CAPABILITY_KEY = re.compile(r"`([a-z]+(?:-[a-z]+)*)`")
# A repository name and filmkit's command, not capability keys.
NOT_CAPABILITIES = {"ethos-film", "supply"}
SECTIONS = (
    "## Conclusion",
    "## Measured on this host",
    "## Run it",
    "## Limits and unproved",
    "## Research",
)


def keys(cell):
    """The capability keys in one table cell: backticked keys joined by commas, or "none"."""
    if cell == "none":
        return ()
    parts = [part.strip() for part in cell.split(",")]
    found = []
    for part in parts:
        match = re.fullmatch(r"`([a-z]+(?:-[a-z]+)*)`", part)
        assert match, f"not a capability key: {part!r}"
        found.append(match[1])
    return tuple(found)


def consumers_table(text):
    assert CONSUMERS_HEADING in text, f"consumers.md: no {CONSUMERS_HEADING!r} heading"
    section = text.split(CONSUMERS_HEADING, 1)[1].split("\n## ", 1)[0]
    rows = {}
    for line in section.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 2 or cells[0] in ("Consumer", "") or set(cells[0]) <= {"-", " "}:
            continue
        rows[cells[0]] = keys(cells[1])
    return rows


def test_capability_pages_are_the_chosen_capabilities():
    c = catalog.load()
    pages = {p.stem for p in (REFERENCE / "capabilities").glob("*.md") if p.name != "README.md"}
    assert pages == {n for n, cap in c.capabilities.items() if cap.status == "chosen"}


def test_consumers_page_table_is_the_catalog_consumers():
    c = catalog.load()
    text = (REFERENCE / "consumers.md").read_text(encoding="utf-8")
    assert consumers_table(text) == {name: consumer.uses for name, consumer in c.consumers.items()}


def test_consumers_page_names_only_declared_capabilities():
    c = catalog.load()
    text = (REFERENCE / "consumers.md").read_text(encoding="utf-8")
    assert set(CAPABILITY_KEY.findall(text)) - NOT_CAPABILITIES <= set(c.capabilities)


def test_capability_pages_declare_the_five_sections():
    wrong = {}
    for page in sorted((REFERENCE / "capabilities").glob("*.md")):
        if page.name == "README.md":
            continue
        headings = tuple(
            line for line in page.read_text(encoding="utf-8").splitlines() if line.startswith("## ")
        )
        if headings != SECTIONS:
            wrong[page.name] = headings
    assert wrong == {}
