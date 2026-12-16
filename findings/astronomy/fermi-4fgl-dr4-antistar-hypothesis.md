---
id: fermi-4fgl-dr4-antistar-hypothesis
title: "Hypothesis-level: 15 Fermi-LAT 4FGL-DR4 sources not excluded as antistar candidates, most likely ordinary sources"
summary: "Hypothesis-level, low confidence. Rerunning a published antistar selection on the latest Fermi-LAT catalog gives 38 sources, and 15 survive catalog-level tests. None is identified as an antistar; most are probably pulsars, blazars or diffuse gas emission."
claim: "Hypothesis-level only: 15 unassociated 4FGL-DR4 sources pass the Dupourqué, Tibaldo & von Ballmoos (2021) antistar selection and no catalog-level test excludes them, yet none meets all pre-set criteria in dedicated 18-year fits; a pulsation, flare or firm counterpart for a source would exclude the antistar reading for it."
domain: astronomy
status: candidate
discovered_at: 2026-10-20
autonomy: human
autonomy_note: "No agent role in the analysis is documented; the public record was co-written with Claude Code. Classified human by the rule: when in doubt, the less agentic level."
authors:
  - name: Paul Barbaste
    github: Paulhb7
    url: https://paulbarbaste.com
agents:
  - name: Claude Code
    model: Claude Opus 5.5
    provider: Anthropic
    role: "coordinator; co-author of the public Skydex record (commit trailer)"
methods:
  - name: Antistar candidate selection in the Fermi-LAT source catalog
    role: "cuts applied unchanged to 4FGL-DR4; checked by reproducing the 14 DR2 candidates"
    reference: 10.1103/PhysRevD.103.083016
    developed_by: [Simon Dupourqué, Luigi Tibaldo, Peter von Ballmoos]
    year: 2021
    maturity: published-untested
  - name: Maximum-likelihood analysis of gamma-ray data
    role: "dedicated 18-year fits with two interstellar emission models"
    reference: 10.1086/177068
    developed_by: [J. R. Mattox, D. L. Bertsch, J. Chiang, B. L. Dingus, et al.]
    year: 1996
    implementation: https://fermi.gsfc.nasa.gov/ssc/data/analysis/software/
    maturity: established
  - name: Claude Code (Claude Opus 5.5)
    role: "co-author of the public record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: Fermi-LAT source catalogs 4FGL DR1–DR4 and FL16Y, LAT photon and spacecraft files (Fermi Science Support Center)
    url: https://fermi.gsfc.nasa.gov/ssc/data/access/lat/
    license: "NASA public data"
  - name: Antistar selection and sensitivity map of Dupourqué, Tibaldo & von Ballmoos 2021 (CDS J/other/PhRvD/103.H3016)
    url: https://doi.org/10.1103/PhysRevD.103.083016
  - name: Counterpart catalogs (ATNF pulsars, NVSS, SUMSS, RACS, TGSS, eRASS1, 2RXS, 2SXPS, 4XMM, WISE blazar lists, ZTF, Gaia DR3)
    url: https://vizier.cds.unistra.fr/
    license: "public catalogs; each source's terms apply"
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, config antistars_hypothesis_level"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "The 38 selected DR4 sources with position, significance, flux, TS above 1 GeV, spectral fits, variability, verdict and reasons are in the Hugging Face config antistars_hypothesis_level and attached (CC BY 4.0) to the Skydex entry, together with a summary of the dedicated 18-year likelihood fits. Applying the published cuts to 4FGL-DR2 (gll_psc_v27) returns exactly the 14 candidates of the 2021 paper, which checks the selection code."
  environment: "public Fermi-LAT catalogs and data; Fermi likelihood analysis with two interstellar emission models"
prior_art:
  checked_at: 2026-10-23
  searched:
    - "prior-art check for a DR3/DR4 update of the 2021 antistar search (2026-10-20): none found"
    - "ATNF pulsar catalog 2.9.0 and the public LAT pulsar list inside each 95% ellipse"
    - "radio, X-ray, WISE blazar, optical variable and nearby Gaia star catalogs inside each ellipse"
    - "literature and radio pulsar-search target lists for the 8 sources detected after DR4"
  related:
    - title: "Dupourqué, Tibaldo & von Ballmoos 2021 (PRD 103, 083016): antistar constraints from the Fermi-LAT source catalog; the selection applied here"
      url: https://doi.org/10.1103/PhysRevD.103.083016
      relation: extends
external_ids:
  skydex: fermi-4fgl-dr4-antistar-candidates
  hf: datasets/PaulB7/astronomy-candidates
tags: [hypothesis-level, antimatter, antistars, gamma-rays, fermi-lat, 4fgl, unassociated-sources]
astronomy:
  object_type: other
  catalogs: [4FGL-DR4, FL16Y]
---

## Read this first

This is a **hypothesis-level** entry, weaker than an ordinary candidate. "Not excluded" only means that no catalog-level test rules out the antistar hypothesis, and that bar is low, since ordinary faint, soft-spectrum blazars clear it too. Refitted on 18 years of data, not one of the 15 satisfies every criterion chosen beforehand. The most likely explanation for most of them is an unidentified pulsar or blazar, or structure in the Galactic diffuse emission. Confidence in the antistar reading is low.

## What was done

A star made of antimatter accreting ordinary interstellar gas would emit gamma rays from proton-antiproton annihilation, peaking below 1 GeV. Dupourqué, Tibaldo and von Ballmoos (2021) selected point-like, unassociated Fermi-LAT sources with little emission above 1 GeV and found 14 candidates in 4FGL-DR2. The same cuts applied to the newer 4FGL-DR4 catalog give 38 sources: 15 compatible, 19 weakened and 4 excluded after counterpart searches and spectral fits.

Lead source: 4FGL J1758.0-0725. The 15: J1758.0-0725, J1913.4-2652, J0540.9+5046, J0903.9-2735, J0845.9+6822, J1318.8+2534, J0937.6-3358, J2312.4+8253, J1710.8+1135, J1853.4-1605, J2014.5-1841, J1751.1+0109, J0532.6+3358, J0708.8-3121, J1554.4-2759 (all 4FGL).

## Evidence and tests

- Out-of-sample: in LAT data taken after the DR4 period (2022-08-02 to 2026-10-20), with criteria set beforehand, 8 of the 15 are detected again; about 9 would be expected if all were real steady sources.
- Dedicated 18-year likelihood fits of 12 of the 15 with two interstellar emission models: no source meets all pre-set criteria. The closest, J1710.8+1135, sits on a 4-degree excess whose spectrum looks like gas emission; once modelled, the point source falls below the detection threshold.
- No pulsar and no firm counterpart was found in any error ellipse; nearby Gaia stars occur at the chance rate.

## Agent involvement

The public record was co-written with Claude Code (commit trailer); no other agent role is documented.

## Status and reports

Hypothesis-level candidate list; a research note is drafted, not submitted. The Fermi-LAT collaboration's own study of soft unassociated Galactic sources (Acero et al. 2026) finds a diffuse origin plausible.

## Links

- Skydex entry: https://skydex.org/fermi-4fgl-dr4-antistar-candidates
- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (config `antistars_hypothesis_level`)
