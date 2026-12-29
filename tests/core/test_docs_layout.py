"""The docs tree is the declared role layout.

`docs/README.md` names the role homes: decisions, governance, guides, reference and research.
DR-0005 keeps work records out of the tracked tree, so a page outside those homes fails here.
"""

import re

from local_models.core.paths import REPO

DOCS = REPO / "docs"
TOP_LEVEL = {"README.md", "decisions", "governance", "guides", "reference", "research"}
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
FRONT_MATTER_KEYS = ("subject", "role", "state")


def test_docs_top_level_is_the_role_homes():
    entries = {path.name for path in DOCS.iterdir() if not path.name.startswith(".")}
    assert entries == TOP_LEVEL


def test_every_docs_page_declares_subject_role_and_state():
    missing = []
    for page in sorted(DOCS.rglob("*.md")):
        match = FRONT_MATTER.match(page.read_text(encoding="utf-8"))
        assert match, page.relative_to(REPO)
        head = match[1]
        for key in FRONT_MATTER_KEYS:
            if not re.search(rf"^{key}:", head, re.MULTILINE):
                missing.append(f"{page.relative_to(REPO)}: {key}")
    assert missing == []
