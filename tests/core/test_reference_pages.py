"""Reference pages agree with the catalog they cite.

Each `docs/reference/capabilities/<capability>.md` states its status in the catalog on one line,
and `docs/reference/consumers.md` lists the declared consumers with the capabilities each uses.
Both are read here against `catalog/`, so changing a chosen model or a consumer fails until the
page agrees.
"""

import re

from local_models.core import catalog
from local_models.core.paths import REPO

REFERENCE = REPO / "docs" / "reference"
STATUS_LINE = re.compile(
    r"Status in the catalog: `(?P<status>[a-z]+)`; chosen (?P<chosen>[^;]+); "
    r"alternatives (?P<alternatives>[^.]*)\."
)


def names(text):
    """The model keys named in a status line, or empty for "none"."""
    return () if text.strip() == "none" else tuple(re.findall(r"`([^`]+)`", text))


def status_of(page):
    match = STATUS_LINE.search(page.read_text(encoding="utf-8"))
    assert match, f"{page.name}: no 'Status in the catalog' line"
    return match["status"], names(match["chosen"]), names(match["alternatives"])


def test_capability_pages_are_the_chosen_capabilities_with_the_catalog_status():
    c = catalog.load()
    pages = sorted(p for p in (REFERENCE / "capabilities").glob("*.md") if p.name != "README.md")
    assert {p.stem for p in pages} == {
        n for n, cap in c.capabilities.items() if cap.status == "chosen"
    }
    for page in pages:
        cap = c.capabilities[page.stem]
        assert status_of(page) == (cap.status, cap.chosen, cap.alternatives), page.name


def test_consumers_page_table_is_the_catalog_consumers():
    c = catalog.load()
    text = (REFERENCE / "consumers.md").read_text(encoding="utf-8")
    section = text.split("## Running a model today", 1)[1].split("\n## ", 1)[0]
    rows = {}
    for line in section.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 2 or cells[0] in ("Consumer", "") or set(cells[0]) <= {"-", " "}:
            continue
        rows[cells[0]] = names(cells[1])
    assert rows == {name: consumer.uses for name, consumer in c.consumers.items()}
