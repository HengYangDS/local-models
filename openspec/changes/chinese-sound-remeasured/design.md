## Context

The evaluation has two parts. One asks a question in Chinese about 320 recorded clips. The other
synthesizes three Chinese sentences, mixes them with recorded backgrounds and asks what else can be
heard.

## Goals / Non-Goals

**Goals:** say what holds on 0.6.13, and say plainly where the two runs cannot be compared.

**Non-Goals:** finding out whether the release changes the second part; the other evaluations that the
owner left out.

## Decisions

- **The two parts are reported apart.** The recorded clips are the same files, so their answers can be
  compared one by one. The mixes hold speech made anew in each run, so a difference in their score has
  more than one possible cause.

## Risks / Trade-offs

- The run overwrote the mixes of 2026-12-17. Only their hashes were kept, so the older score can no
  longer be checked against its audio.
