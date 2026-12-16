"""Generate a small image set with mflux, one model load, and record timings.

Run through the host ticket: image generation keeps the GPU busy.
"""

import argparse
import json
import os
import resource
import time

PROMPTS = [
    {
        "id": "zh-hutong",
        "seed": 42,
        "prompt": "清晨的北京胡同，青砖灰瓦，一个骑自行车的老人经过，晨光斜照，胶片质感",
    },
    {
        "id": "en-sign",
        "seed": 42,
        "prompt": (
            "A white ceramic mug on a wooden cafe table, the word MORNING printed on the mug "
            "in black serif letters, soft window light, shallow depth of field"
        ),
    },
    {
        "id": "zh-poster",
        "seed": 42,
        "prompt": (
            "一张简洁的竖版海报，米白底色，正中间写着三个汉字「早上好」，下方一行小字，极简排版"
        ),
    },
]


def peak_gb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["klein", "zimage"], required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--steps", type=int, required=True)
    ap.add_argument("--size", type=int, default=1024)
    args = ap.parse_args()

    print(
        json.dumps(
            {
                "event": "start",
                "kind": args.kind,
                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
        ),
        flush=True,
    )
    t0 = time.time()
    if args.kind == "klein":
        from mflux.models.flux2.variants import Flux2Klein as Model
    else:
        from mflux.models.z_image.variants import ZImage as Model
    model = Model(model_path=args.model)
    print(
        json.dumps(
            {
                "event": "loaded",
                "kind": args.kind,
                "seconds": round(time.time() - t0, 2),
                "peak_rss_gb": peak_gb(),
            }
        ),
        flush=True,
    )

    for item in PROMPTS:
        started = time.time()
        image = model.generate_image(
            seed=item["seed"],
            prompt=item["prompt"],
            num_inference_steps=args.steps,
            width=args.size,
            height=args.size,
            guidance=1.0 if args.kind == "klein" else None,
        )
        elapsed = round(time.time() - started, 2)
        path = os.path.join(args.outdir, f"{args.kind}-{item['id']}.png")
        image.save(path=path)
        print(
            json.dumps(
                {
                    "event": "generated",
                    "id": item["id"],
                    "seconds": elapsed,
                    "path": path,
                    "peak_rss_gb": peak_gb(),
                }
            ),
            flush=True,
        )

    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
