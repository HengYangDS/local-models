"""The reading-order script: bands, columns, y, idempotence, Markdown and its printed audit."""

import json

import pytest

from local_models.capabilities.document_ocr.scripts import reorder_regions


def logged(capsys):
    """The stderr log records as text lines: the screen carries logs now, stdout stays empty."""
    out, err = capsys.readouterr()
    assert out == ""
    return "\n".join(json.loads(line).get("message", "") for line in err.splitlines())


def box(x1, y1, x2, y2, label="text", content="x", index=0):
    return {"index": index, "label": label, "bbox_2d": [x1, y1, x2, y2], "content": content}


def test_an_inverted_pair_in_the_right_column_is_put_back_top_to_bottom():
    page = [
        box(40, 100, 500, 140),
        box(40, 200, 500, 240),
        box(560, 300, 960, 340),
        box(560, 200, 960, 240),
    ]
    got = [r["bbox_2d"] for r in reorder_regions.order_page(page)]
    assert got == [
        [40, 100, 500, 140],
        [40, 200, 500, 240],
        [560, 200, 960, 240],
        [560, 300, 960, 340],
    ]


def test_bands_come_before_columns():
    page = [box(40, 100, 500, 140), box(400, 150, 900, 200), box(40, 700, 500, 740)]
    got = [r["bbox_2d"] for r in reorder_regions.order_page(page)]
    assert got == [[40, 100, 500, 140], [400, 150, 900, 200], [40, 700, 500, 740]]


def test_a_contained_column_is_folded_into_the_one_that_holds_it():
    page = [
        box(411, 448, 835, 469),
        box(419, 498, 498, 546),
        box(552, 499, 642, 546),
        box(412, 574, 673, 615),
    ]
    got = [r["bbox_2d"] for r in reorder_regions.order_page(page)]
    assert got == [
        [411, 448, 835, 469],
        [419, 498, 498, 546],
        [552, 499, 642, 546],
        [412, 574, 673, 615],
    ]


def test_ordering_twice_changes_nothing():
    page = [box(40, 300, 500, 340), box(40, 100, 500, 140), box(560, 200, 960, 240)]
    once = reorder_regions.order_page(page)
    twice = reorder_regions.order_page(once)
    assert [r["bbox_2d"] for r in once] == [r["bbox_2d"] for r in twice]
    assert [r["index"] for r in twice] == list(range(len(twice)))


def test_markdown_joins_contents_and_keeps_image_paths():
    pages = [
        [
            box(40, 100, 500, 140, content="甲"),
            box(40, 200, 500, 240, label="image", content=None) | {"image_path": "imgs/a.jpg"},
            box(40, 300, 500, 340, content="乙"),
        ]
    ]
    assert reorder_regions.markdown_of(pages) == "甲\n\n![Image 0-0](imgs/a.jpg)\n\n乙"


def parse_file(tmp_path):
    src = tmp_path / "page.json"
    pages = [[box(40, 300, 500, 340, index=1), box(40, 100, 500, 140, index=0)]]
    src.write_text(json.dumps(pages), encoding="utf-8")
    return src


def test_dry_run_prints_the_new_order_pairing_each_region_with_its_own_old_index(tmp_path, capsys):
    src = tmp_path / "page.json"
    pages = [[box(40, 300, 500, 340, index=0), box(40, 100, 500, 140, index=1)]]
    src.write_text(json.dumps(pages), encoding="utf-8")
    out = tmp_path / "out"
    reorder_regions.order_file(src, out, 30, 20, dry_run=True)
    assert logged(capsys).splitlines() == [
        "page.json page 0: 2 regions",
        "  new old bbox: 0 1 [40, 100, 500, 140]",
        "  new old bbox: 1 0 [40, 300, 500, 340]",
    ]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["page.json"]


def test_a_real_run_writes_the_files_without_listing_every_region(tmp_path, capsys):
    out = tmp_path / "out"
    reorder_regions.order_file(parse_file(tmp_path), out, 30, 20, dry_run=False)
    assert logged(capsys) == "page.json page 0: 2 regions"
    assert sorted(p.name for p in out.iterdir()) == ["page-order.txt", "page.json", "page.md"]
    assert "page0 0 0 [40, 100, 500, 140]" in (out / "page-order.txt").read_text()
    assert "page0 1 1 [40, 300, 500, 340]" in (out / "page-order.txt").read_text()


def test_a_lost_region_on_any_page_stops_before_writing(tmp_path, capsys, monkeypatch):
    src = tmp_path / "pages.json"
    pages = [[box(40, 100, 500, 140)], [box(40, 100, 500, 140), box(40, 200, 500, 240)]]
    src.write_text(json.dumps(pages), encoding="utf-8")
    real = reorder_regions.ordered_regions
    monkeypatch.setattr(
        reorder_regions,
        "ordered_regions",
        lambda regions, tol=30, gap=20: (
            real(regions, tol, gap)[:-1] if len(regions) == 2 else real(regions, tol, gap)
        ),
    )
    out = tmp_path / "out"
    with pytest.raises(SystemExit, match="page 1: a region went missing"):
        reorder_regions.order_file(src, out, 30, 20, dry_run=False)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["pages.json"]


def test_a_real_run_refuses_to_overwrite_its_input(tmp_path):
    src = parse_file(tmp_path)
    before = src.read_text()
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        reorder_regions.order_file(src, tmp_path, 30, 20, dry_run=False)
    assert src.read_text() == before


def test_main_writes_beside_the_input_in_a_reordered_directory(tmp_path, capsys):
    src = parse_file(tmp_path)
    capsys.readouterr()
    monkeypatch_argv = reorder_regions.sys.argv
    try:
        reorder_regions.sys.argv = ["reorder_regions.py", str(src)]
        reorder_regions.main()
    finally:
        reorder_regions.sys.argv = monkeypatch_argv
    assert (tmp_path / "page-reordered" / "page.json").is_file()
    assert (tmp_path / "page-reordered" / "page.md").is_file()


def test_main_needs_a_target_and_has_no_selftest(monkeypatch):
    monkeypatch.setattr(reorder_regions.sys, "argv", ["reorder_regions.py"])
    with pytest.raises(SystemExit, match="2"):
        reorder_regions.main()
    monkeypatch.setattr(reorder_regions.sys, "argv", ["reorder_regions.py", "--selftest"])
    with pytest.raises(SystemExit, match="2"):
        reorder_regions.main()
