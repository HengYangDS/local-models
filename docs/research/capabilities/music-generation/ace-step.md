---
subject: local-models:research:music-generation:ace-step
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/music-generation.md
---

# Music generation: ACE-Step 1.5 (2026-12-09)

This page holds the music-generation measurements of the 2026-12-09 measurement record. It is translated from section 7 of that record, the ACE-Step 1.5 subsection. The Chinese original is in git history at docs/records/2026-12-09-测量记录.md.

**Re-scored on 2026-12-17** (note added on 12-17): the saved transcripts were scored again with the corrected rules of `music_eval.py`, without generating any audio. Three rules changed: a run of digits counts one unit per digit instead of one unit for the whole run; on a mixed lyric the Han characters of the reference are converted to pinyin as the transcript is (before, the reference kept the characters while the transcript was pinyin); and the filler pattern for "whoa" no longer matches the ordinary word "who". The new scores are `rated-212401-recheck.json` (`score-212401-recheck.json` holds the same transcripts under the name the re-score used); the earlier scores stay in `rated-212401.json`. The median is unchanged in both languages, the largest per-song change is 0.7 points (example_17, 8.8% to 9.5%), and the worst songs and control are as the table now shows. The control values printed earlier (115.6% and 109.1%) were the mean of the per-song percentages after rounding each to one decimal; the mean of the unrounded values was 115.5% and 109.0%.

ACE-Step 1.5's turbo composition model plus the 1.7B planning model, official weights ACE-Music/Ace-Step1.5 (revision `19671f4`, 9.4 GB, MIT), code pinned to commit `ca1e85f` of 2026-08-29. On the Mac the planning model, the composition model (DiT) and the VAE all run on MLX. The test items are taken directly from the 200 examples shipped in the official repository: the first 10 in Chinese and the first 10 in English, with style description, lyrics, BPM, key and duration exactly as the authors wrote them; seed 42, 8 diffusion steps.

| Metric                                                 | 10 Chinese songs    | 10 English songs    |
| ------------------------------------------------------ | ------------------- | ------------------- |
| Total audio length                                     | 1,940 s             | 2,042 s             |
| Total generation time                                  | 287.3 s             | 279.4 s             |
| Real-time factor                                       | 0.148               | 0.137               |
| Time per song                                          | 23.4–35.4 s         | 20.6–32.8 s         |
| Actual duration against requested                      | all 10 match        | all 10 match        |
| Lyric error rate, median / mean / worst                | 6.1% / 9.5% / 30.5% | 4.3% / 4.9% / 10.5% |
| Control: same transcript against another song's lyrics | 115.4%              | 109.5%              |

Loading takes 21.8 s. Of the generation time the planning model takes 58%, diffusion 15% and VAE decoding 22%. Memory: the MLX peak per song is 16.8–19.0 GB, the PyTorch MPS driver allocation peak 25.7 GB, the process resident peak 14.8 GB (whether the three overlap was not measured separately).

How the lyric error rate is measured: Qwen3-ASR-1.7B, measured earlier (see [Chinese ASR](../speech-recognition/chinese-asr.md)), transcribes the whole song, and the transcript is compared with the lyrics the song was asked to sing; Chinese is counted by character and English by word, filler words such as "oh", "woah" and "yeah" are removed on both sides, and lyrics written in pinyin are compared by syllable. This number is "sung wrong" and "heard wrong" added together and cannot be separated, so it is an upper bound on lyric accuracy. The control column compares the same transcript with another song's lyrics; all are above 100%, which shows that the low lyric error rate really comes from singing the lyrics and not from a scoring rule that is too loose.

- **All 10 English songs sang the lyrics**; the worst one is at 10.5%.
- **The two worst Chinese songs went wrong mainly in section structure**: example_12 sang the chorus once too often (3 times in the lyrics, sung 4 times, plus a few near-homophones), and example_21 left out the whole second verse of 8 lines and one line of a verse. The other 8 songs are between 1.7% and 14.2%, and the differences are mostly homophones or near-homophones (「再次新」 heard as 「在此行」, zàicì xīn as zàicǐ xíng); whether they come from the singing or from the recognition cannot be separated.
- **The scoring rule was changed once after the results were seen.** The first version counted by letter and did not remove filler words, giving a Chinese mean of 24.2% and English 5.5%: example_04's lyrics are written in pinyin (ACE-Step's phonetic format), and the model sang the right Chinese characters but was scored at 99% by letter comparison; example_25 has a dozen or so lines of "Woah-oh-oh" and scored 50% by letter. Under the changed rule the two songs are at 1.9% and 1.7%. Both versions of the results are kept (`music/out/score-212401.json` and `rated-212401.json`).

**One default setting has to change on this host.** ACE-Step picks the VAE decoding window by total memory; on a 128 GB machine it picks the largest, 2048 frames (about 82 seconds of audio), in float32. The first run generated only one 160-second song, yet the MLX peak reached 34.4 GB and the host's swap in use rose from 4,448 MiB (4.3 GiB) to 36,312 MiB (35.5 GiB); what was pushed out was mainly the memory of two virtual machines (read afterwards by sorting on compressed memory: Parallels 22 GB, Apple Virtualization 20 GB). After switching to the official environment variable `ACESTEP_MLX_VAE_CHUNK=512`, the peak fell to 17–19 GB, and swap did not rise again over all 20 songs. The same song took 55.9 s in that run and 23.4 s in the normal batch; in both runs the planning model generated 801 tokens, but its decoding speed was 26.5 against 61.4 token/s. I judge that paging was the main cause of the slowdown, but how much came from the window size and how much from paging was not measured separately.

**The same seed does not reproduce the same song.** example_01 was generated three times with the same parameters and seed 42 (once with the 2048 window, twice with the 512 window); the waveform correlation coefficient between any two of the three is only 0.11–0.13, and between the two 512-window runs it is 0.126, so the decoding window is not the cause. The planning model generated 801 tokens all three times; whether the difference lies in its sampling or in the diffusion's initial noise was not found out. To reproduce a song, save the generated audio or the intermediate audio codes; recording the seed alone is not enough. The third run took 33.1 s (the same song took 23.4 s in the batch) and the planning model decoded at 42.5 token/s, so the time per song varies by this much under the same settings too.

Not tested: listening quality (arrangement, mix, naturalness of the voice) has no objective metric, and only singing the lyrics and speed were measured; instrumental-only music, the 10 other languages such as Japanese and Korean, the XL 4B version and the 4B planning model were not tested; in the lyric error rate, singing and hearing were not separated.
