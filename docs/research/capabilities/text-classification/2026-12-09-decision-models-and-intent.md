---
subject: local-models:research:text-classification:2026-12-09-decision-models-and-intent
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-classification.md
---

# System One decision models, intent routing and urgency (2026-12-09)

This page records the survey of System One decision models (the Jev type) and the Chinese intent and urgency tests run on this host on 2026-12-09: the 60-question Chinese test, urgency as a three-way choice, and intent routing with Qwen4-35B-A3B. It is translated from section 5 of the 2026-12-09 measurement record, without that section's Qwen4 and long-context measurements, which are on [their own page](../text-generation/2026-12-09-qwen4-measurements.md); the Chinese original is in git history at `docs/records/2026-12-09-测量记录.md`. The rest of the record is in the [local model survey](../../workstation/2026-12-09-local-model-survey.md) and its index.

## System One decision models (Jev type)

Models of this kind generate nothing. Given a state and a set of typed questions, they return structured judgements: Choice (one item from a closed set, with a probability distribution), Score (a value on a given scale), Noul (the probability that a proposition is true). They suit routing, tool selection, threshold decisions and whether to trigger an action. The division of labour with generative models: the decision model decides "which one", the large model decides "what to write".

| Model      | Organization       | Structure                                                 | License                    | Usable on this host                                   | Key figures                                                                                           |
| ---------- | ------------------ | --------------------------------------------------------- | -------------------------- | ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| Jev 1.13   | TypeSafe AI        | Closed, hosted only                                       | Proprietary                | Cannot run locally                                    | 70–500 ms; input USD 0.042 per million tokens; jabr 0.966                                             |
| Laya       | Convai Innovations | 421M ModernBERT-large + decision head                     | Apache-2.0                 | `laya-apple` 1.7.0 installed, MLX/Apple Neural Engine | Measured on this host: 2 questions in 134 ms; three questions in 66 ms on an M3 Pro CPU               |
| Von        | wfzyx              | 395M ModernBERT                                           | Apache-2.0                 | CPU/MPS, `pip install von-sdk`                        | JevBench 27.5 vs Jev 63.3; the repository is archived, and the author points to LiquidAI/d1-omni-600M |
| Kev        | Jared Palmer       | Qwen3.5/3.8 + rank-16 LoRA (0.8/4/9B)                     | Apache-2.0                 | MLX, 47 ms                                            | Held-out set 0.822 vs Jev 0.857                                                                       |
| Nimble     | Bespoke Labs       | Qwen3.5-9B + LoRA, MLX ParallelScorer                     | Not stated in the write-up | MLX                                                   | Own set 90.12% (292/324)                                                                              |
| SemIf      | TheoLeeCJ          | Frozen Qwen3.5-4B, reads the logits directly, no training | Not stated                 | llama.cpp / MLX                                       | Modal agreement with Jev's published results 0.845                                                    |
| Rizzo Flow | Rizzo AI Academy   | Spark-X2.5-4B + LoRA                                      | Base model Apache-2.0      | llama.cpp, four commands                              | About 50 ms per short decision                                                                        |

Conclusion for this host: Laya is the first choice. The CLI is installed, the weights are Apache-2.0, and it has a Jev-compatible `serve` interface that can replace the existing Jev client. Chinese intent routing worked in a test (`"我的订单三天没发货"` ("my order hasn't shipped in three days") → 查询物流 (check shipping) 0.685, asks for an answer today 0.306). For the fastest MLX option use Kev; for a pure CPU endpoint use Von, though it is no longer maintained.

Note: each project compares itself with Jev on its own test set; the only fairly independent comparison is the 49-item jabr suite. Before going live, run a shadow comparison on real traffic.

The command run and its result:

```sh
laya-apple predict laya-typed-decisions --context "用户说：我的订单三天没发货，麻烦查一下物流。" \
  --questions '{"route":{"type":"choice","instructions":"用户这句话属于哪一类意图？","criteria":["查询物流","申请退款","投诉","闲聊"]},"urgent":{"type":"noul","instructions":"用户是否要求今天内答复？"}}' \
  --device gpu
```

route=查询物流 0.6847, urgent=0.3058, latency_ms 133.9, input_tokens 151, output_tokens 0.

### The 60-question Chinese test (own question set)

Question set: 40 customer-service intents (8 classes, 5 each) + 20 urgency judgements (10 true, 10 false). I wrote the labels myself. Each question is worth 2.5 points, so a single error moves the score by 2.5 percentage points.

| Configuration                              | Intent, 40 questions | Urgency, 20 questions | p50 latency | Confidence when right | Confidence when wrong |
| ------------------------------------------ | -------------------- | --------------------- | ----------- | --------------------- | --------------------- |
| typed-decisions, labels only as options    | 60.0% (24/40)        | 75.0% (15/20)         | 33 / 23 ms  | 0.50                  | 0.28                  |
| typed-decisions, options with descriptions | 62.5% (25/40)        | 70.0% (14/20)         | 122 / 84 ms | 0.30                  | 0.17                  |
| multilingual, labels only                  | 77.5% (31/40)        | 70.0% (14/20)         | 17 / 16 ms  | 0.88                  | 0.60                  |
| multilingual, options with descriptions    | 85.0% (34/40)        | 55.0% (11/20)         | 56 / 41 ms  | 0.82 (intent)         | 0.54 (intent)         |

Key points:

- The best for Chinese intent routing is **multilingual + options with descriptions**: 85%, 6 of 40 wrong, p50 56 ms; the English-only typed-decisions reaches only 60–62.5%.
- Neither path works for urgency: 55–75%, and with multilingual plus descriptions the confidence on wrong answers was as high as 0.93, indistinguishable from that on right ones (0.94), so **confidence cannot be used to set a threshold gate**.
- Errors cluster in near-synonymous classes: chit-chat judged as product enquiry, account problems judged as refunds; the class the original calls 改写类 (rewrite) and product enquiry are confused with each other.
- 60 samples only support a qualitative conclusion: "usable for first-pass screening, with human spot checks"; they cannot replace calibration on real traffic.

### Urgency as a three-way choice (30 questions, 10 per class)

Labels: 今天或立即 (today or immediately) / 本周内 (within this week) / 不着急 (not urgent).

| Model                | Overall accuracy | Today or immediately | Within this week | Not urgent | p50    |
| -------------------- | ---------------- | -------------------- | ---------------- | ---------- | ------ |
| Laya multilingual    | 46.7% (14/30)    | 3/10                 | 1/10             | 10/10      | 18 ms  |
| Laya typed-decisions | 50.0% (15/30)    | 9/10                 | 6/10             | 0/10       | 30 ms  |
| Qwen4-35B-A3B        | 96.7% (29/30)    | 10/10                | 9/10             | 10/10      | 0.23 s |

Each of the two Laya checkpoints collapses into one bias: the multilingual one answers "not urgent" almost every time (7 wrong in "today", 9 wrong in "this week"), and the English one never answers "not urgent" (all 10 were judged "today" or "this week"). This is not a threshold problem: the model has not learned temporal urgency in Chinese. Qwen4 got only one of the same questions wrong (`"尽快，明天之前也行"` ("as soon as possible, before tomorrow is fine too") was judged "today"; the question itself is ambiguous).

### Intent routing with Qwen4 compared (same 40 questions, same descriptive options)

| Model                            | Accuracy     | p50    | p95    | Resident memory |
| -------------------------------- | ------------ | ------ | ------ | --------------- |
| Qwen4-35B-A3B                    | 100% (40/40) | 0.24 s | 0.31 s | 20.3 GiB        |
| Laya multilingual + descriptions | 85% (34/40)  | 56 ms  | 104 ms | about 0.7 GB    |

Revised conclusion: Qwen4 is clearly more accurate on both kinds of judgement (intent 100% against 85%, urgency 96.7% against 46.7%), at the cost of 0.24 seconds per call against tens of milliseconds, and 20 GiB resident against 0.7 GB. Laya is still worth keeping in only two cases: when each call must take under 50 milliseconds, or as a light fallback while the large model is not loaded. The 100% on 40 self-written questions cannot be extrapolated; it will drop on real support tickets.
