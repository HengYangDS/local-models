---
subject: local-models:reference:consumers
role: reference
state: canonical
relations:
  derives_from: ../../catalog/consumers.toml
---

# Consumers: what the projects on this host need

Who uses a local model on this host, and who may. A consumer that runs a model today is declared
in [catalog/consumers.toml](../../catalog/consumers.toml): the capabilities it uses, the file and
key of each pin, the settings it sends to a shared runtime and the files of this repository it
starts. `local-models doctor` checks those declarations against the host. The canonical
repositories on this host that carry an `.ethos/` directory and run no model yet come next,
with the capabilities they would use; their `-candidate-dev` worktrees are not listed. Those
that should not be connected to a model come last. Each capability's model and measured numbers
are in [capabilities/README.md](capabilities/README.md) and its page; this page names capability
keys, not models. A first version was written on 2026-12-10 and is in git history.

## Running a model today

| Consumer        | Capabilities it uses                                         |
| --------------- | ------------------------------------------------------------ |
| filmkit         | `speech-recognition`, `speech-alignment`, `speech-synthesis` |
| hindsight       | `text-generation`, `text-embedding`, `reranking`             |
| opencode        | `text-generation`                                            |
| rethinking-work | `text-generation`, `speech-synthesis`, `image-generation`    |
| semble          | `code-retrieval`                                             |

hindsight, opencode and semble are not repositories on this host; filmkit and rethinking-work
are repositories on this host. When a consumer starts or stops running a model,
`catalog/consumers.toml` changes first and this table follows it.

## May need a model, none yet

| Repository                      | What it does                                              | Capabilities it would use                                                                                                                                                                                                                                                      |
| ------------------------------- | --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| architecture-publisher          | Draws a repository's architecture as plates and web pages | `text-generation` on the author side, reading the repository and writing `model.json`; `visual-understanding` on the review side, looking at the plates for layout defects                                                                                                     |
| ddwg-film                       | Explainer film of seven documents                         | `speech-recognition`, `speech-alignment`, `speech-synthesis`, as filmkit. The film is designed without music, and its visuals are drawn by code; adding music or motion would use `music-generation` or `video-generation`, which the catalog chooses and no consumer uses yet |
| `ethos-film`                    | ETHOS introduction film                                   | The same three speech capabilities as filmkit                                                                                                                                                                                                                                  |
| data-department-work-guidelines | A document set, symmetric in Chinese and English          | `text-generation` (the catalog omits `translation`: the general model translates the whole set in context); `speech-synthesis` for a read-aloud edition                                                                                                                        |
| a financial-data repository     | Builds and caches financial data                          | `text-generation` to turn announcements and reports into structured fields; `text-embedding` to find datasets by description                                                                                                                                                   |
| a web-ingestion benchmark       | Controlled web ingestion and evidence capture             | `text-classification` to tell page types apart, and optionally `text-generation` to check the quality of extracted main text                                                                                                                                                   |

None of these six is declared in the catalog. The financial-data repository and the web-ingestion
benchmark have no real samples yet; the other four have not been connected to a model.

## No model needed

| Repository                  | What it does                                    | Why                                                                                                                                  |
| --------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| ETHOS                       | Evidence and governance engine                  | Its verdicts must be recomputable; a generative model would trade auditable results for results that cannot be recomputed            |
| di-effect                   | DI container and data-platform suite            | Its type system and results must be recomputable, for the same reason                                                                |
| aigw-cli                    | Client control plane for providers and models   | It is the authority for the model list, not a consumer of models; a model inside a channel blurs who is speaking                     |
| openai-responses-proxy      | Compatibility proxy                             | A channel, not a consumer; conformance replays may use a capability as an offline target, and would be declared in the catalog first |
| openai-responses-proxy-rust | The same proxy rewritten in Rust                | The same reason as the proxy                                                                                                         |
| architecture-publications   | The models and finished output of several works | A container for works; the works borrow architecture-publisher's side instead                                                        |
| a recruitment repository    | Recruitment methodology and job packages        | It holds documents and rules; nothing in it calls a model                                                                            |
| symphron                    | Keeps a person's instructions across agents     | It ran `instruction-extraction` here until 2026-12-19; a fixed rule and an agent's command replaced it, without a model              |
| local-models                | This repository                                 | It declares and checks the models; it runs none for a consumer                                                                       |
| toolchain-management        | This host's user-level software, declared once  | It compares a declaration with what is installed; nothing in it calls a model                                                        |

## Extended view

**1. Capabilities are shared, not bought per project.** Each capability's chosen model or models
are declared once in the catalog, and the declared consumers show the sharing: `text-generation`
serves hindsight, opencode and rethinking-work; `speech-synthesis` serves filmkit and
rethinking-work. Giving each project its own model would leave as many sets of weights,
dependencies and licences on the same machine.

**2. Not every project should be connected to a model, and this belongs in the design.** A
generative model in a deterministic engine turns recomputable verdicts into results that cannot be
recomputed; in a channel it blurs who is speaking.

**3. Where a model enters a build chain, pin it.** filmkit takes its speech models as pinned
supplies, and its build is fully offline after `supply`. A project whose output depends on a model
(architecture-publisher's plates, the guidelines' translation, the financial-data repository's extraction) should take it as
a supply step with a pinned version, not a call at run time; otherwise the same source run twice
gives different results. A pin fixes which model runs, not whether its output is right: where a
model produces times or coordinates, the limits and measurements on its capability page apply, and
the build needs a check of the result itself.

**4. Connect the places that decide something first.** architecture-publisher's author side is
the open one: the model is written as `model.json` today, and the catalog's model for
`text-generation` has been measured on long context
([its page](capabilities/text-generation.md)).

**5. Listening is a capability of its own, not mixed with transcription.** Only `audio-understanding`
covers environmental sounds and emotion; transcription belongs to `speech-recognition`. No project
needs it yet: the films check their narration through transcription, not by listening for
environmental sounds. Its emotion answers are not labels — in English they follow the order of
the options ([audio-understanding](capabilities/audio-understanding.md)) — so connect it only
when a project needs a sound or an emotion judged, not to make the set complete.

**6. Do not confuse capabilities with models.** Music, a title sequence or animation for the films is
a capability gap, not something a change of model solves: the catalog chooses models for
`music-generation` and `video-generation`, and no project is declared to use them. Decide whether a
film wants them first, then connect them as a consumer.

## Unproved

- The financial-data repository's announcement extraction and the web-ingestion benchmark's page
  classification have no real samples; their accuracy is unknown.
- Each capability page lists what remains unproved for that capability;
  [capabilities/README.md](capabilities/README.md) links them all.
