---
subject: docs:root
role: index
state: canonical
relations: {}
---

# Documentation

This repository answers one question for this host: **which local model does each job, how good
is the evidence, and who runs it.** The declared facts (capabilities, models, runtimes,
consumers, weight records) are in `catalog/`; these pages explain them and keep the record of how
they were reached. Documents are organised by their role, and below that by capability, scenario or workstation.

| Where                                                       | What it holds                                                                               | Read it when                                                         |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| [reference/capabilities/](reference/capabilities/README.md) | One page per capability: the model to use, the numbers behind it, how to run it, the limits | You choose a model or need to know whether a capability holds up     |
| [reference/consumers.md](reference/consumers.md)            | The projects on this host and what each needs from a local model                            | A project wants a model, or a need looks like a capability gap       |
| [guides/](guides/README.md)                                 | Running on this host and keeping the weights verified                                       | Before the first run, or on another machine                          |
| [governance/](governance/README.md)                         | What a number must rest on, and how a candidate survey is made                              | Before you measure, report or survey                                 |
| [decisions/](decisions/README.md)                           | Decisions about the repository itself                                                       | You want to know why it is laid out this way                         |
| [research/](research/README.md)                             | Current candidates and scenario surveys, dated measurements, and daily retrospectives       | You need candidates, how a number was obtained, or what qualified it |
| [plans/](plans/README.md)                                   | Dated plans                                                                                 | You pick up the OCR pipeline or the overall roadmap                  |

Current state lives in one place: the catalog and the reference pages. Candidate pages and
scenario surveys under `research/` are current and updated in place; dated measurement records
and retrospectives keep their date and are not updated afterwards.
