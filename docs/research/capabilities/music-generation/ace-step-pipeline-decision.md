---
subject: local-models:research:music-generation:ace-step-pipeline-decision
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/music-generation.md
---

# ACE-Step XL Turbo source identity and the MiniMax Music 3 alternative (2026-10-12)

This page records the source and pipeline decision for the music-generation role on
2026-10-12. No weights were downloaded, no waveform exists and no listening quality was
scored. The record was absorbed from the earlier local evaluation repository on 2026-12-17; its evidence is
under `build/evidence/local-ai-evals/`.

## ACE-Step XL Turbo

The selected primary was the original `ACE-Step/acestep-v15-xl-turbo` checkpoint, revision
`d4a0b288b83ebb7e25a8c0b32c573c22e134e8ee`, MIT. The official latest stable release `v0.1.8`
bound source commit `dce621408bee8c31b4fcf4811682eb9359e1bc94`, whose package version is
`1.5.0`. PyPI `ace-step` 0.1.0 is an older 2025 release, not that source identity, and
Homebrew had no matching formula or cask. The XL checkpoint index describes 19,949,242,904
tensor bytes. The official MPS initializer selects FP32, and the optional MLX acceleration
retains the PyTorch model. The exact revisions of the VAE, text encoder and main component
were not bound. Source bytes and a precision expansion do not establish whole-pipeline peak
memory, and the official initializer may download missing components or project packaged
model code into checkpoints.

That is a different checkpoint from the host's declared `ace-step-1-5`
(`ACE-Music/Ace-Step1.5`, revision `19671f406d603126926c1b7e2adc169acbcade22`), which was
downloaded and measured on 2026-12-09; the two are not the same weights.

## MiniMax Music 3 (considered, not installed)

`MiniMaxAI/MiniMax-Music3`, revision `fbdf52fbaaca799592917417eb05f1899f1255ec`, under a
community licence and acceptable-use policy rather than Apache or MIT. The existing
`mlx-audio` 0.5.8 music family contains a converter for it, but the generic direct loader does
not use the modular conversion hooks. Nine safetensors headers and length prefixes, 112,128
bytes in all, were fetched with HTTP 206 range requests; no tensor payload was requested. The
1,012 original tensor metadata entries projected symbolically to 982 native keys after 30
vocoder weight-normalization pairs. Mixed BF16 and F32 storage is about 26.55 GiB before
loader, conversion and working memory; no peak was measured. The card's 32 kHz CUDA rate and
the component and native 44.1 kHz rate were not reconciled without a reference waveform.

Evidence: `build/evidence/local-ai-evals/20261012T1406-ace-native-pipeline-decision/`.

## Limits

This page records identity and feasibility checks; the host's measured music pipeline is
described on the [reference page](../../../reference/capabilities/music-generation.md).
