"""The docs tree is the declared role layout.

`docs/README.md` names the role homes: decisions, governance, guides, reference and research.
DR-0005 keeps work records out of the tracked tree, so a page outside those homes fails here.
"""

import re

from local_models.core.paths import REPO

DOCS = REPO / "docs"
ROLE_HOMES = {"README.md", "decisions", "governance", "guides", "reference", "research"}
FRONT_MATTER_KEYS = ("subject", "role", "state")


def test_docs_top_level_is_the_role_homes():
    assert {path.name for path in DOCS.iterdir()} == ROLE_HOMES


def test_every_docs_page_declares_subject_role_and_state():
    missing = []
    for page in sorted(DOCS.rglob("*.md")):
        text = page.read_text(encoding="utf-8")
        assert text.startswith("---\n"), page.relative_to(REPO)
        head = text.split("\n---\n", 1)[0]
        for key in FRONT_MATTER_KEYS:
            if not re.search(rf"^{key}:", head, re.MULTILINE):
                missing.append(f"{page.relative_to(REPO)}: {key}")
    assert missing == []
