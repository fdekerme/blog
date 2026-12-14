---
title: Code sharing should be mandatory for publishing
date: 2026-10-11
---

Interesting [editorial in the Green Journal](https://doi.org/10.1016/j.radonc.2026.111755) about source code availability in radiation oncology research.

Among the leading barriers to resource sharing, the paper cites "the effort required to clean up and document code before release”. I think it is a poor reason not to share code. If you're not confident enough in your program to share it, why should I trust the results in your paper? This question is more insidious now that writing code is almost free and automated with AI tools. LLMs can generate clean-looking (but incorrect!) code that is tempting to blindly trust.

Moreover, the fact that (patient) data are not (easily) shareable should not be an obstacle. Techniques inspired by zero-knowledge proofs of computation could be used to verify that a given output (data, figures…) was genuinely produced by a specific version of the code, while the data itself stays completely hidden. This doesn't guarantee the code is correct, but it closes the door on undisclosed changes between what was run and what was published, which is a meaningful step for trust and reproducibility.

Furthermore, the traditional research paper model is increasingly being questioned (e.g. the recent [Paper2Agent Nature paper](https://doi.org/10.1038/s41586-026-11044-y), which reimagines research papers as interactive and reliable AI agents). Shipping code alongside the paper fits into that same broader shift toward more executable and queryable science.

It is the role of the editors to provide a sandbox/virtual machine for the reviewer with ready-to-run code (like a Docker image or a Binder link). I really think that the printed publication model, with static articles, is outdated. For the reader, you could imagine having interactive figures, which would be a big step toward "executable papers".