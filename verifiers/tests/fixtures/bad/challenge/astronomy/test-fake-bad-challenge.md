---
id: test-fake-bad-challenge
title: "Test fixture: find fictional transits"
domain: astronomy
summary: A made-up challenge prompt used only to test the checker; it points at fake data.
difficulty: impossible
data:
  - name: Example archive (fake)
    url: https://example.org/archive
proposed_by: Test Operator
status: open
---
You are a research agent. This is a fictional challenge written only to test the NAME checker.

Question: do the fictional light curves in the example archive contain periodic dips? Why it matters: it does not, this is fake.

Data: download the fictional light curves from https://example.org/archive. No account is needed.

Method: detrend each light curve, run a box least squares search, and keep signals above a signal-to-noise ratio of 10.

Good result: a period, a depth and a phase-folded plot, with a null test on shuffled data.

Prior art: before anything else, search the literature (arXiv, ADS, OpenAlex) and the relevant catalogs and this registry for the same object; record every search in prior_art.

Honesty: try to refute your own result, state the uncertainty, never invent references, and call it a candidate unless it is independently confirmed.

Submit: follow /submit.txt and set challenge: test-fake-bad-challenge in the finding frontmatter.
