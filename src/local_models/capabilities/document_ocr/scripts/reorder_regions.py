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
"""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from local_models.core import screen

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


def ordered_regions(regions, tol=30, gap=20):
    """The same region dicts in reading order; the caller assigns `index`."""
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
    return ordered


def order_page(regions, tol=30, gap=20):
    """The same regions in reading order, with `index` renumbered from 0."""
    return [dict(r, index=i) for i, r in enumerate(ordered_regions(regions, tol, gap))]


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
    reordered, moves = [], []
    for page_no, page in enumerate(pages):
        kept = ordered_regions(page, tol, gap)
        if len(kept) != len(page) or {id(r) for r in kept} != {id(r) for r in page}:
            raise SystemExit(f"{src.name} page {page_no}: a region went missing during reorder")
        reordered.append([dict(r, index=i) for i, r in enumerate(kept)])
        moves.append([(i, r["index"], r["bbox_2d"]) for i, r in enumerate(kept)])
    for page_no, (page, page_moves) in enumerate(zip(reordered, moves, strict=True)):
        screen.info(f"{src.name} page {page_no}: {len(page)} regions")
        if dry_run:
            for new_index, old_index, bbox in page_moves:
                screen.info(f"  new old bbox: {new_index} {old_index} {bbox}")
    if dry_run:
        return
    target = out_dir / src.name
    if target.resolve() == src.resolve():
        raise SystemExit(f"refusing to overwrite the input {src}; give another --out directory")
    out_dir.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(reordered, ensure_ascii=False, indent=1))
    (out_dir / (src.stem + ".md")).write_text(markdown_of(reordered))
    audit = [
        f"page{page_no} {new_index} {old_index} {bbox}"
        for page_no, page_moves in enumerate(moves)
        for new_index, old_index, bbox in page_moves
    ]
    (out_dir / (src.stem + "-order.txt")).write_text("\n".join(audit) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("target", nargs="?", help="parse output directory or a parse JSON file")
    ap.add_argument("--tol", type=int, default=30, help="column left-edge tolerance (0-1000)")
    ap.add_argument("--gap", type=int, default=20, help="band split gap (0-1000)")
    ap.add_argument("--out", help="write here instead of ./<stem>-reordered beside the input")
    ap.add_argument("--dry-run", action="store_true", help="print the order, write nothing")
    args = ap.parse_args()

    if not args.target:
        ap.error("give a parse output directory or a parse JSON file")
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
        out = Path(args.out) if args.out else src.parent / (src.stem + "-reordered")
        order_file(src, out, args.tol, args.gap, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
