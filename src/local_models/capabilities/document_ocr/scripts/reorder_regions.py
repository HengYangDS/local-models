"""Put glmocr parse output into reading order: bands, then columns, then y.

The layout detector predicts its own reading order (`order_seq`), and the SDK sorts regions by
it; two adjacent blocks in one column can come out reversed. Measured on 2026-12-13, page 9:
the two blocks' order votes differed by 2 out of ~300, and both directional logits were
saturated, so the pair itself carried no signal. The SDK has no switch for a geometric order
(`layout_postprocess_utils.py` sorts by the model's `order` only; three downstream sorts use
`index`).

This module re-derives the order from geometry. Horizontal gaps split a page into bands;
inside a band, columns are clustered by left edge; a column whose whole x interval lies inside
another's is folded into it (arbitrary overlap cannot be used: on page 3 the top band's columns
overlap and would merge into one). Markdown is rebuilt the way glmocr builds it - region
contents joined by blank lines, image regions as `![](image_path)` - which reproduced the
page-3 and page-9 Markdown byte for byte before any reorder.

Surveyed 2026-12-13: tool-survey "reading-order post-processing for glmocr parse output" found
no installed skill or CLI for reading-order reordering.

Usage:
  reorder_regions.py <parse output dir | parse json> [--tol 30] [--gap 20] [--out DIR] [--dry-run]
  reorder_regions.py --selftest
"""

import argparse
import json
import sys
from pathlib import Path

IMAGE_PREFIX = "![Image 0-"


def band_index(y1, cuts):
    return sum(1 for cut in cuts if y1 >= cut)


def band_cuts(regions, gap):
    """y values at horizontal gaps at least `gap` wide that no region covers."""
    ivs = sorted((r["bbox_2d"][1], r["bbox_2d"][3]) for r in regions)
    cuts, cur_end = [], ivs[0][1]
    for y1, y2 in ivs[1:]:
        if y1 - cur_end >= gap:
            cuts.append(y1)
        cur_end = max(cur_end, y2)
    return cuts


def column_starts(x1s, tol):
    starts = []
    for x in sorted(x1s):
        if not starts or x - starts[-1] > tol:
            starts.append(x)
    return starts


def column_of(x1, starts):
    low, high = 0, len(starts)
    while low < high:
        mid = (low + high) // 2
        if starts[mid] <= x1:
            low = mid + 1
        else:
            high = mid
    return low - 1


def span(group):
    return min(r["bbox_2d"][0] for r in group), max(r["bbox_2d"][2] for r in group)


def merge_contained(groups):
    """Fold a group into another whose x interval contains it, unless the reverse also holds."""
    result = [list(g) for g in groups]
    merged = True
    while merged:
        merged = False
        for i in range(len(result)):
            for j in range(len(result)):
                if i == j:
                    continue
                gi, gj = span(result[i]), span(result[j])
                if gj[0] <= gi[0] and gi[1] <= gj[1] and not (gi[0] <= gj[0] and gj[1] <= gi[1]):
                    result[i].extend(result[j])
                    del result[j]
                    merged = True
                    break
            if merged:
                break
    return result


def columns_of(band, tol):
    starts = column_starts([r["bbox_2d"][0] for r in band], tol)
    groups = []
    for k in range(len(starts)):
        group = [r for r in band if column_of(r["bbox_2d"][0], starts) == k]
        if group:
            groups.append(group)
    groups = merge_contained(groups)
    groups.sort(key=lambda g: span(g)[0])
    return groups


def order_page(regions, tol=30, gap=20):
    """The same regions in reading order, with `index` renumbered from 0."""
    if not regions:
        return []
    cuts = band_cuts(regions, gap)
    ordered = []
    for band_no in range(len(cuts) + 1):
        band = [r for r in regions if band_index(r["bbox_2d"][1], cuts) == band_no]
        if not band:
            continue
        for group in columns_of(band, tol):
            ordered.extend(sorted(group, key=lambda r: (r["bbox_2d"][1], r["bbox_2d"][0])))
    return [dict(r, index=i) for i, r in enumerate(ordered)]


def markdown_of(pages):
    blocks, images = [], 0
    for page in pages:
        for region in page:
            if region["label"] == "image":
                blocks.append(f"{IMAGE_PREFIX}{images}]({region.get('image_path', '')})")
                images += 1
            elif region.get("content"):
                blocks.append(region["content"])
    return "\n\n".join(blocks)


def order_file(src, out_dir, tol, gap, dry_run):
    pages = json.loads(src.read_text())
    ordered = [order_page(page, tol, gap) for page in pages]
    for page_no, (old, new) in enumerate(zip(pages, ordered, strict=False)):
        moved = [
            f"{n['index']} {o['index']} {n['bbox_2d']}" for n, o in zip(new, old, strict=False)
        ]
        print(f"{src.name} page {page_no}: {len(new)} regions")
        for line in moved:
            print("  new old bbox:", line)
        if len(pages) == 1 and len(old) != len(new):
            raise SystemExit("a region went missing during reorder")
    if dry_run:
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / src.name).write_text(json.dumps(ordered, ensure_ascii=False, indent=1))
    (out_dir / (src.stem + ".md")).write_text(markdown_of(ordered))
    audit = []
    for page_no, (old, new) in enumerate(zip(pages, ordered, strict=False)):
        for n, o in zip(new, old, strict=False):
            audit.append(f"page{page_no} {n['index']} {o['index']} {n['bbox_2d']}")
    (out_dir / (src.stem + "-order.txt")).write_text("\n".join(audit) + "\n")


def selftest():
    def box(x1, y1, x2, y2, label="text", content="x", index=0):
        return {
            "index": index,
            "label": label,
            "bbox_2d": [x1, y1, x2, y2],
            "content": content,
        }

    # 1. An inverted pair in the right column is put back top to bottom.
    page = [
        box(40, 100, 500, 140),
        box(40, 200, 500, 240),
        box(560, 300, 960, 340),
        box(560, 200, 960, 240),
    ]
    got = [r["bbox_2d"] for r in order_page(page)]
    assert got == [
        [40, 100, 500, 140],
        [40, 200, 500, 240],
        [560, 200, 960, 240],
        [560, 300, 960, 340],
    ], got

    # 2. Bands come before columns: a top-band box at x1=400 precedes a bottom-band box at x1=40.
    page = [box(40, 100, 500, 140), box(400, 150, 900, 200), box(40, 700, 500, 740)]
    got = [r["bbox_2d"] for r in order_page(page)]
    assert got == [[40, 100, 500, 140], [400, 150, 900, 200], [40, 700, 500, 740]], got

    # 3. A column whose interval is contained in another's is folded in and sorts by y.
    page = [
        box(411, 448, 835, 469),
        box(419, 498, 498, 546),
        box(552, 499, 642, 546),
        box(412, 574, 673, 615),
    ]
    got = [r["bbox_2d"] for r in order_page(page)]
    assert got == [
        [411, 448, 835, 469],
        [419, 498, 498, 546],
        [552, 499, 642, 546],
        [412, 574, 673, 615],
    ], got

    # 4. Idempotence: ordering an ordered page changes nothing.
    page = [box(40, 300, 500, 340), box(40, 100, 500, 140), box(560, 200, 960, 240)]
    once = order_page(page)
    twice = order_page(once)
    assert [r["bbox_2d"] for r in once] == [r["bbox_2d"] for r in twice]
    assert [r["index"] for r in twice] == list(range(len(twice)))

    # 5. Markdown: contents joined by blank lines, images keep their path.
    pages = [
        [
            box(40, 100, 500, 140, content="甲"),
            box(40, 200, 500, 240, label="image", content=None) | {"image_path": "imgs/a.jpg"},
            box(40, 300, 500, 340, content="乙"),
        ]
    ]
    assert markdown_of(pages) == "甲\n\n![Image 0-0](imgs/a.jpg)\n\n乙"
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("target", nargs="?", help="parse output directory or a parse JSON file")
    ap.add_argument("--tol", type=int, default=30, help="column left-edge tolerance (0-1000)")
    ap.add_argument("--gap", type=int, default=20, help="band split gap (0-1000)")
    ap.add_argument("--out", help="write here instead of beside the input")
    ap.add_argument("--dry-run", action="store_true", help="print the order, write nothing")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        selftest()
        return
    if not args.target:
        ap.error("give a parse output directory or a parse JSON file, or --selftest")
    target = Path(args.target)
    if target.is_dir():
        # glmocr nests one directory per input: <out>/<stem>/<stem>.json
        sources = sorted(
            p
            for p in target.rglob("*.json")
            if not p.stem.endswith("_model") and not p.stem.endswith("-reordered")
        )
    else:
        sources = [target]
    if not sources:
        raise SystemExit(f"no parse JSON under {target}")
    for src in sources:
        out = Path(args.out) if args.out else src.parent
        order_file(src, out, args.tol, args.gap, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
