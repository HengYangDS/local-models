---
subject: local-models:research:text-generation:nemotron-long-context-five-needles
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-generation.md
---

# Nemotron long context: five single needles found, ten needles stopped on pressure (2027-01-02)

The date and the times in this section are local time (UTC+8). The
[2026-12-26 run](nemotron-reasoning-and-long-context.md) found only `edge-00` and was stopped
on memory pressure during `edge-10`. On 2027-01-02, after a machine reboot at 09:09
(`kern.boottime`), available memory stood at about 92,000 MiB (`vm_stat`, read by hand at
09:20); the four Hindsight launchd services were unloaded at 09:19 and restored at 09:43
(launchctl, by hand). Neither reading is kept in a file under `build/`. Seven waiters started
between 2026-12-30 and 2027-01-01 (`build/runtime/work/nemotron-wait2/waiter*.log`, ignored by
Git); the samples they logged show available memory between 50,798 and 77,140 MiB, and none
logged the 89,000 MiB threshold they waited for.

## The ticket

`local-models eval text-generation llama-long-context nemotron-3.5-super-vl-120b-a12b-q4-0`
ran alone in host ticket 29078: queued 09:20:26 (pre-ticket readings: swap used 0.0 MB, pressure
level 1, load 5.16), admitted 09:20:27, released 09:42:48 exit 0. The report is
`build/evidence/text-generation/llama-longctx-nemotron-3.5-super-vl-120b-a12b-q4-0-20270102-012027.json`;
the ticket log is `build/evidence/text-generation/llama-longctx-nemotron-20270102.ticket.log`.

The package is the same as on 2026-12-26 (`nemotron-3.5-super-vl-120b-a12b-q4-0`, revision
`03fd362d…`, Q4_0 67.1 GiB with a 1.6 GiB BF16 mmproj) on `llama-server` 1.2.0 (build 13368,
commit 7b923e60a). Context 131,072, window 163,840, 1.022 characters per token. The server
loaded in 29.2 s; peak resident memory over the run was 70.4 GiB (75,542,806,528 bytes) and
swap peak 0.0 MiB. The watchdog stopped the server for memory pressure (`kill_reason`
`pressure`) while `multi-10` was served.

## Results

| Case       | Needle position | Prompt tokens | Wall    | Prefill     | Generated           | Resident | Answer       | Hit |
| ---------- | --------------- | ------------- | ------- | ----------- | ------------------- | -------- | ------------ | --- |
| `edge-00`  | 0 %             | 131,132       | 269.0 s | 488.6 tok/s | 9 tok at 16.0 tok/s | 70.4 GiB | `ZQ-EDGE-00` | yes |
| `edge-10`  | 10 %            | 131,132       | 260.4 s | 504.8 tok/s | 9 tok at 21.1 tok/s | 70.3 GiB | `ZQ-EDGE-10` | yes |
| `edge-50`  | 50 %            | 131,132       | 258.4 s | 508.6 tok/s | 9 tok at 21.1 tok/s | 69.5 GiB | `ZQ-EDGE-50` | yes |
| `edge-90`  | 90 %            | 131,132       | 255.8 s | 513.9 tok/s | 9 tok at 20.8 tok/s | 69.6 GiB | `ZQ-EDGE-90` | yes |
| `edge-99`  | 99 %            | 131,133       | 245.3 s | 535.7 tok/s | 9 tok at 21.0 tok/s | 69.5 GiB | `ZQ-EDGE-99` | yes |
| `multi-10` | ten needles     | —             | —       | —           | —                   | —        | HTTP 503     | —   |

The five single-needle cases generated 9 tokens each and stopped normally. The run log
records `multi-10: ERROR HTTP Error 503: Service Unavailable` at 01:42:46 UTC; the server log
shows its task 380 had prefilled 12,293 tokens (9 %) when the watchdog cancelled it (`stop:
cancel task, id_task = 380`) and the server cleaned up before exit. The report records no
timing for `multi-10`.

## Unproved

- The ten-needle prompt (`multi-10`) was not measured: the server was stopped on memory
  pressure while it was served.
- Times, resident memory and prefill rates are one observation from this ticket; the page
  compares nothing across tickets, including the 2026-12-26 run.
- One ticket per case set: the run says what happened here and no more.
