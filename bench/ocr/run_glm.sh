#!/bin/sh
# Run the GLM-OCR pipeline on one page (or a directory of pages) against a local mlx-vlm server.
#
# The server is pinned to one sequence by default: continuous batching changes GLM-OCR's output on
# the same page, so every reading is taken with --max-num-seqs 1. The knobs the earlier runs
# varied are the layout threshold (0.25 vs the 0.3 default), the worker count (1 vs 4), and the
# page config that keeps headers, footers and page numbers (keep-margins.yaml).
#
# Surveyed 2026-12-14 (tool-survey "GLM-OCR 本地服务批处理运行器"): no installed skill, library
# entry or CLI drives this two-process local pipeline; this script wires the two CLIs that uv
# installed (mlx_vlm.server and glmocr parse).
#
# Usage: run_glm.sh <page-or-dir> <out-dir> [--config FILE] [--threshold X] [--workers N]
#                   [--port N] [--seqs N] [--tag NAME]
#   --tag names the server and parse logs under the work directory; default is the output
#   directory's basename.
set -u
if [ $# -lt 2 ]; then
  sed -n '2,14p' "$0" >&2
  exit 2
fi

PAGE=$1; OUT=$2; shift 2
CONFIG=""
THRESHOLD=0.3
WORKERS=4
PORT=8982
SEQS=1
TAG=$(basename "$OUT")

while [ $# -gt 0 ]; do
  case $1 in
    --config) CONFIG=$2; shift 2 ;;
    --threshold) THRESHOLD=$2; shift 2 ;;
    --workers) WORKERS=$2; shift 2 ;;
    --port) PORT=$2; shift 2 ;;
    --seqs) SEQS=$2; shift 2 ;;
    --tag) TAG=$2; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

MLX="$HOME/Library/Application Support/uv/tools/mlx-vlm/bin/python"
GLM="$HOME/Library/Application Support/uv/tools/glmocr/bin/glmocr"
W="$(cd "$(dirname "$0")/../.." && pwd)/build/runtime/work/glmocr"
mkdir -p "$W" "$OUT"
SNAP=$(/bin/ls -d "$HOME"/.cache/huggingface/hub/models--zai-org--GLM-OCR/snapshots/* | head -1)

"$MLX" -m mlx_vlm.server --model "$SNAP" --port "$PORT" --max-num-seqs "$SEQS" \
  > "$W/server-$TAG.log" 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT

i=0
while [ "$i" -lt 180 ]; do
  if curl -sf "http://127.0.0.1:$PORT/v1/models" >/dev/null 2>&1; then break; fi
  i=$((i+1)); sleep 1
done
if ! curl -sf "http://127.0.0.1:$PORT/v1/models" >/dev/null 2>&1; then
  echo "server did not become ready in ${i}s"; tail -20 "$W/server-$TAG.log"; exit 3
fi
echo "server ready after ${i}s"

set -- --mode selfhosted --layout-device cpu --no-layout-vis -o "$OUT" \
  --set pipeline.ocr_api.api_url "http://127.0.0.1:$PORT/v1/chat/completions" \
  --set pipeline.ocr_api.model "$SNAP" \
  --set pipeline.layout.model_dir PaddlePaddle/PP-DocLayoutV3_safetensors \
  --set pipeline.layout.threshold "$THRESHOLD" \
  --set pipeline.max_workers "$WORKERS"
if [ -n "$CONFIG" ]; then
  "$GLM" parse "$PAGE" --config "$CONFIG" "$@" > "$W/parse-$TAG.log" 2>&1
else
  "$GLM" parse "$PAGE" "$@" > "$W/parse-$TAG.log" 2>&1
fi
STATUS=$?
echo "parse status=$STATUS, log=$W/parse-$TAG.log, output=$OUT"
exit $STATUS
