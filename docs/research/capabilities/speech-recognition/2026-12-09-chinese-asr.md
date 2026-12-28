---
subject: local-models:research:speech-recognition:2026-12-09-chinese-asr
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-recognition.md
---

# Chinese speech recognition with Qwen3-ASR (2026-12-09)

This page records the 2026-12-09 measurements of Qwen3-ASR on noisy synthesized audio, on real Chinese speech from FLEURS and AISHELL, and on real speech under four kinds of noise at four SNRs. It is translated from section 6 ("Audio and embedding measurements") of the 2026-12-09 measurement record, the subsections "ASR on noisy recordings", "Recognition of real Chinese speech (FLEURS and AISHELL, 1308 segments)" and "Chinese recognition under real noise (100 FLEURS sentences × four noises × four SNRs)"; the Chinese original is in git history at `docs/records/2026-12-09-测量记录.md`. The 5 synthesized sentences and their clean 2.63% come from the [TTS round trip](../speech-synthesis/2026-12-09-tts-round-trip.md), and the two long recordings of real speech from the [forced alignment](../speech-alignment/2026-12-09-forced-alignment.md) page.

**Re-measured on 2026-12-17** (note added on 12-17). After the script fixes in `repair-sidecar-and-scripts` the measurements were run again on the same fixtures, and this page now carries the 2026-12-17 numbers; where a number changed, the 2026-12-09 value is quoted beside it. Three fixes move them: `asr_zh.py` had skipped the first line of the FLEURS test TSV, which is a sentence and not a header (944 sentences became 945, 1308 segments became 1309); `asr_noise.py` now scales each street and babble component to the same RMS before summing them; and `asr_zh_numbers.py` no longer turns a malformed numeral run into a number. The 2026-12-09 results stay in `build/evidence/asr-zh/results/asr_zh-150441.out` and `asr_noise-183621.out`; the re-run wrote `asr_zh-20261217-160445.out` and `asr_noise-20261217-161803.out`.

## ASR on noisy recordings

The 5 synthesized sentences were mixed with white noise at target signal-to-noise ratios (generate the noise first, measure its RMS, then scale it to 20/10/5 dB; the measured deviation was within 0.1 dB).

| Condition   | Character error rate | Note                                                                   |
| ----------- | -------------------- | ---------------------------------------------------------------------- |
| Clean       | 2.63%                | only the IP68 writing-style difference                                 |
| About 20 dB | 2.63%                | same as clean                                                          |
| About 10 dB | 2.63%                | same as clean                                                          |
| About 5 dB  | 4.39%                | one more error, "公司名称" → "真实名称" ("company name" → "real name") |

Down to 10 dB there is almost no loss; from 5 dB, substitution errors start to appear. This table covers only 5 synthesized sentences with white noise; the results for human recordings with street noise and background voices are in the section "Chinese recognition under real noise" below.

It was also measured once on human recordings: the same two corpora that were joined into long recordings (Chinese 346.1 seconds, English 304.7 seconds), with the recognized text compared against the corpus text by character edit distance, gave a character error rate of 0.46% for Chinese and 1.64% for English. This is lower than the 2.63% on synthesized audio, because the text is longer and the statistics steadier, and both sets are quiet read recordings with no noise. What it proves is that this pair of models is just as usable on human voices. Beyond white noise, the measurements with real street recordings and background voices are in the section "Chinese recognition under real noise" below.

## Recognition of real Chinese speech (FLEURS and AISHELL, 1309 segments)

All the Chinese numbers above come from 5 sentences synthesized on this machine. This section switches to human recordings: 945 sentences from the FLEURS Chinese test set (read by many speakers, 662 male, 283 female) plus 364 segments from the single AISHELL-1 speaker S0002, 12 821 seconds in all. The 0.6B is the copy filmkit actually uses; the 1.7B is the mlx-community bf16 (revision `e1f6c26`, 4 076 186 653 bytes, sha256 matching the official one). Each segment was recognized separately and scored by character edit distance; the reference text had punctuation removed, and case and full-width/half-width characters were normalized.

| Model          | Character error rate | FLEURS (945 sentences) | AISHELL (364 segments) | Real-time factor                 | Peak memory |
| -------------- | -------------------- | ---------------------- | ---------------------- | -------------------------------- | ----------- |
| Qwen3-ASR-0.6B | 6.82% → 5.87%        | 7.51% → 6.44%          | 1.90% → 1.88%          | 0.022 (about 45 times real time) | 2.8 GB      |
| Qwen3-ASR-1.7B | 6.37% → 5.45%        | 7.10% → 6.06%          | 1.12% → 1.11%          | 0.034 (about 29 times real time) | 5.52 GB     |

Each cell holds two numbers: the first is the raw character error rate, the second the rate after normalizing numbers. Chinese numerals in both the reference and the recognized text were folded into Arabic digits (「一百五十」 and 「150」, 「二零一一」 and 「2011」 count as the same), recomputed only on the saved results, without recognizing again. The scripts are `asr_zh.py` and `asr_zh_numbers.py` (now under `src/local_models/capabilities/speech_recognition/scripts/`), and the results are in `asr-zh/results/asr_zh-20261217-160445.out` (2026-12-09: `asr_zh-150441.out`). Against the 2026-12-09 table, the added sentence raises the raw rate from 6.78% to 6.82% (0.6B) and 6.33% to 6.37% (1.7B), and the stricter number parser moves the folded rate from 5.84% to 5.87% and 5.41% to 5.45%.

Six conclusions:

- **The errors are almost all in numbers and English, not in hearing the speech itself.** The 1018 sentences whose reference has neither digits nor Latin letters hold 67% of the characters, with raw character error rates of 2.08% (0.6B) and 1.70% (1.7B), 2.06% / 1.67% after folding; the 195 sentences with numbers hold 21% of the characters, raw 14.4% / 13.9%, normalized 10.1% / 9.7%; the 96 sentences with English hold 12% of the characters, 20.0% / 19.4%, and normalization does not move them (20.0% / 19.3%). Typical cases are 「150 米」 recognized as 「一百五十米」, 「403 路」 as 「四零三路」 and 「M16 步枪」 as 「M十六步枪」: the content is right, the writing differs. To make subtitles with this pipeline, either add a layer that transcribes numbers or count the sentences with numbers separately; otherwise four fifths of the error rate is of this kind (numbers 45% of the errors for 0.6B and 46% for 1.7B, English 35% and 36%).
- **AISHELL's 1.9% against FLEURS's 7.5% is a difference of register, not a change of model.** AISHELL is short news-broadcast sentences, 13.7 characters on average; FLEURS is long Wikipedia sentences, 37.7 characters on average, with many personal names, place names and English glosses in parentheses. The same AISHELL set split into four parts of 91 segments gives 0.78%, 2.24%, 0.78% and 3.82% for 0.6B in order; the rise in the later parts comes from proper-name errors (「关咏荷」 → 「关永和」, 「崔女士」 → 「催你」), not from longer sentences.
- **The earlier 0.46% was not wrong; its sample was just the narrowest.** It measured one 346-second recording joined from the first 60 AISHELL segments. The same 60 segments measured sentence by sentence this time give 0.58% (0.6B) and 0.23% (1.7B), the same order of magnitude; widening to all 364 segments raises it to 1.90%, and only FLEURS's long sentences reach 7.51%. When reporting a character error rate, saying which corpus matters more than the number itself.
- **1.7B is not much better than 0.6B, and takes much more.** Normalized, 5.45% against 5.87%, a difference of 0.42 percentage points; on pure-Chinese sentences 1.70% against 2.08%, with the largest gap on long sentences of 40 characters or more (2.19% against 2.55%). The cost is a peak memory of 5.52 GB against 2.8 GB and a speed of 29 times against 45 times real time. For offline subtitles (filmkit's use) 1.7B is worth it; for transcribing while recording, use 0.6B. Section 2 of the report had already picked 1.7B from public data; these local numbers support that choice, but the advantage is smaller than the public numbers make it look.
- **Automatic language detection and specifying Chinese are almost the same.** On the same 100 segments, 0.6B gives 7.02% against 7.02% and 1.7B 6.28% against 6.25%, with 100/100 and 99/100 identical character for character. A caller need not add a layer of logic to "specify Chinese".
- **No truncation and no empty results.** Both models produced text for all 1309 segments; the 86 segments (0.6B) and 92 segments (1.7B) whose output is clearly shorter than the reference all, without exception, have numbers or English in the reference sentence: the English glosses in parentheses cannot be read out and the numbers were written as Chinese characters, rather than the second half of the sentence being dropped. Recomputed with the English glosses in parentheses removed from the reference, 0.6B drops from 6.82% to 6.01% and 1.7B from 6.37% to 5.51%. The same rule gives 6.02% and 5.52% on the 2026-12-09 rows; the 5.55% printed then could not be reproduced from the saved results.

Public sources give Qwen3-ASR-1.7B a FLEURS-zh character error rate of 4.9; this host measured 6.06% after normalization. Where the gap comes from was not investigated (it may be the decoding settings, or a different way of normalizing numbers); it is only recorded here as it is.

**Unproved**: both corpora are read speech in a quiet setting, with no noise, accents, dialects or telephone audio; the conclusions cover only these two recording conditions and are not the same thing as the white-noise rows above.

## Chinese recognition under real noise (100 FLEURS sentences × four noises × four SNRs)

The section above changed the corpus, but the noise was still only white noise, and measured on only 5 synthesized sentences. In real recordings, what makes speech hard to hear is the street, the wind and other people talking. This section fixes the speech (the first 100 human recordings of the FLEURS Chinese test set, 11.0 seconds on average) and the reference text, and changes only what is laid underneath:

**Re-measured on 2026-12-17.** The table below is the 2026-12-17 re-run (`asr_noise-20261217-161803.out`; the 2026-12-09 table is in `asr_noise-183621.out`). Two things differ from the earlier run: the FLEURS header fix moves the 100 clips by one (they are now the first 100 sentences of the sorted list, where the old script skipped the first), so the clean baseline moved from 6.79% / 5.96% to 7.02% / 6.20%; and the street and babble beds are now built from components scaled to the same RMS before summing, where each component previously contributed in proportion to its own loudness. The 2026-12-09 cells were: 0.6B white 8.0/8.8/10.4/14.8, street 7.2/7.1/8.9/10.6, babble 9.6/42.4/40.0/125.3, crowd 7.5/7.7/8.7/12.6; 1.7B white 7.7/8.0/9.1/12.7, street 7.4/7.5/8.6/11.1, babble 7.7/8.5/14.2/136.6, crowd 7.0/7.8/8.5/11.1.

- **White noise**: a control aligned with the earlier table.
- **Street recordings**: field recordings of 12 classes from ESC-50 (footsteps, car horn, rain, wind, dog, siren, door knock, laughter, clapping, thunder, helicopter, clock), with three classes chosen at random for each sentence, each from a random start and end point, each scaled to the same RMS, and laid on top of each other, so no two "street" tracks are the same audio.
- **Synthetic babble**: one stretch of speech from each of the four CASIA speakers, looped to fill the length, each scaled to the same RMS and added at equal levels. These four speakers are not the speaker being recognized. It stays in the table as a counter-example.
- **Real crowd**: PCAFETER from DEMAND, a 5-minute live recording made in a university canteen, taken by time window so that each sentence falls at a different offset. This is a live scene of real people talking at once, not something stitched together from short clips.

Each SNR was scaled by RMS. The achieved value was measured on the two float32 parts that were written: it equals the target at the recorded 0.1 dB in all 1600 mixed cells, and the loudest of the 1,700 files peaks at 0.84 of full scale, so nothing clips. The four SNRs of one sentence share the same noise track and change only the scaling, so the SNR is the only variable between cells.

| Model | Condition                       | 20 dB | 10 dB | 5 dB  | 0 dB       |
| ----- | ------------------------------- | ----- | ----- | ----- | ---------- |
| 0.6B  | Clean 7.02% (no-noise baseline) | —     | —     | —     | —          |
|       | White noise                     | 8.3%  | 8.8%  | 10.0% | 15.4%      |
|       | Street recordings               | 7.4%  | 7.6%  | 8.4%  | 12.8%      |
|       | Synthetic babble                | 8.1%  | 13.1% | 37.9% | **133.3%** |
|       | Real crowd                      | 7.9%  | 8.1%  | 9.4%  | 13.1%      |
| 1.7B  | Clean 6.20% (no-noise baseline) | —     | —     | —     | —          |
|       | White noise                     | 8.5%  | 8.3%  | 9.1%  | 12.4%      |
|       | Street recordings               | 7.5%  | 7.4%  | 8.3%  | 11.3%      |
|       | Synthetic babble                | 7.9%  | 8.4%  | 13.3% | **116.2%** |
|       | Real crowd                      | 8.2%  | 8.3%  | 8.9%  | 12.2%      |

After normalizing numbers, everything drops by about 1 to 2 percentage points (clean 5.83% / 5.49%, real crowd at 0 dB 11.29% / 10.34%, white noise at 0 dB 13.54% / 10.46%); the shape is unchanged.

Five conclusions:

- **With a real crowd recording, the conclusion turns around: people talking in the background hurt hardly more than white noise.** At 0 dB the real crowd gives 13.1% (0.6B) and 12.2% (1.7B), a little lower than white noise at the same 0 dB (15.4% / 12.4%); at 5 dB only 9.4% and 8.9%, close to the street recordings (8.4% and 8.3%). What the previous section reported, that "background voices degrade sharply from 5 dB" and reach 125–137% at 0 dB, is **an artefact of synthetic babble and does not represent a real scene**.
- **Why synthetic babble is so harmful can be pointed out.** Those four CASIA tracks are close-miked, high-level, emotional readings that stay clear word by word even when stacked; on top of that, each is only 1.6 seconds long and looped, so the same sentence recurs again and again in the background. The model therefore transcribed the background too: at 0 dB its output was 1.67 times the length of the reference for both models, insertions came to 74 (0.6B) and 76 (1.7B) per hundred characters, and 28 and 16 sentences contained whole repeated passages. Under the real crowd recording these three figures are all **0.95 times, 1 per hundred characters and 0 sentences with repetition**, the same as with white noise and the street recordings: the model did not write the background into the text.
- **The synthetic babble numbers are not stable either.** In the 2026-12-09 run, at 10 dB one run gave 14.9% and another draw of CASIA clips gave 42.4% with the same model and the same 100 sentences; in the 2026-12-17 run with equal-level clips 0.6B gave 13.1% at 10 dB but 37.9% at 5 dB, while 1.7B gave 8.4% and 13.3%. A disagreement of this size shows that what those cells measure is mainly "which clips happened to be drawn", not "human voices masking speech".
- **The harm from the street and the crowd falls on a few sentences.** Pairing sentence by sentence at 0 dB, 0.6B under the real crowd has 50/100 sentences worse and 47 at the same character distance (43 of them without a single character changed); the street has 42/100, and 1.7B has 45/100 under the crowd and 41/100 under the street. Synthetic babble has 98/100 (0.6B) and 90/100 (1.7B), nearly a total wipe-out. So proofreading subtitles under real noise means checking those few dozen sentences, not listening to everything again.
- **The ranking of the two models barely changes under noise.** Clean, 6.20% against 7.02%; real crowd at 0 dB, 12.2% against 13.1%; white noise at 0 dB, 12.4% against 15.4%. 1.7B is better in 19 of the 20 noise cells and the clean row, by 0.2 to 3.0 percentage points where it is better; the one exception is the street at 20 dB (7.5% against 7.4%), a difference of 0.08 points. There is no level at which 0.6B breaks down. The gap under synthetic babble at 5 dB (13.3% against 37.9%) should not be used for choosing a model either.

RTF 0.020 (0.6B) and 0.031 (1.7B), over 1700 mixed files totalling 18 782.3 seconds of audio. Peak memory 5.8 GB (the two models loaded one after the other in the same process).

The mixed files are kept in `asr-zh/noise/mixes/`, so any cell can be listened to directly or rerun on its own; the original canteen recording is in `asr-zh/noise/demand/`. Scripts: `asr_noise.py`, analysis `asr_noise_analysis.py` (both now under `src/local_models/capabilities/speech_recognition/scripts/`). The re-run also saved one JSONL row per clip beside the result, `asr_noise-20261217-161803-0.6b.rows.jsonl` and `-1.7b.rows.jsonl`.

**Unproved**: the corpus is read Wikipedia sentences, not conversation, telephone or meeting recordings; the noise was matched by RMS, with no simulation of room reverberation or microphone frequency response. That people really are talking in the canteen recording rests on DEMAND's description of that environment and on its energy fluctuation, with 28% of the frames in its 5 minutes above −45 dB; I have not listened to these files myself, and could not separate "voice" from "non-voice" with an objective measure (rain gave a similar reading in the same modulation-spectrum test, so that test does not count). This 5-minute recording was reused about 3.8 times across the 100 sentences, with no repeats within a sentence and partial overlap between sentences.
