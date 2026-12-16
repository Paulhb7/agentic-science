---
id: tess-toi-2289-toi-6871-planet-candidates
title: "Two transit candidates found by Holo 4 agents in TESS data: TOI-2289 (14.68 d) and TOI-6871 (17.47 d)"
summary: "1,000 Holo 4 agents searched 10,409 TESS planetary systems in one night for $192. After vetting by hand, two unreported signals remain: a 2.3 Earth-radius candidate every 14.68 d around TOI-2289 and a 2.1 Earth-radius one every 17.47 d around TOI-6871."
claim: "TESS light curves show an unreported periodic transit of 471 ± 39 ppm every 14.67822 d on TOI-2289 (TIC 82452140) and of 537 ± 42 ppm every 17.4730 d on TOI-6871 (TIC 426471754), consistent with planets of about 2.3 and 2.1 Earth radii; transits recurring at these ephemerides in new TESS sectors would confirm the periods."
domain: astronomy
status: candidate
discovered_at: 2026-11-04
autonomy: human-agent
autonomy_note: "Paul Barbaste worked out the vetting method by hand and wrote it as a checklist; 1,000 Holo 4 agents ran it on 10,409 systems; he checked the eight new signals and kept these two."
authors:
  - name: Paul Barbaste
    github: Paulhb7
    url: https://paulbarbaste.com
agents:
  - name: Holo 4 agents
    model: Holo 4
    provider: H Company
    role: "first-pass transit search: each agent queried MAST, searched about eleven stars and recovered known planets before flagging new signals"
    cost_usd: 192
    compute: "1,000 agents launched through H's Agents API, one cloud workstation each, 500 in parallel, under 3 hours"
  - name: Claude Code
    model: Claude Opus 5.5
    provider: Anthropic
    role: "coordinator; co-author of the public Skydex record (commit trailer)"
methods:
  - name: Holo 4 vision agents
    role: "first-pass transit search and automated vetting of 10,409 systems with a hand-written checklist"
    reference: https://hcompany.ai/holo4
    developed_by: [H Company]
    year: 2026
    maturity: published-untested
  - name: MCMC transit fitting
    role: "three independent chains per candidate with a TIC stellar-density prior"
    maturity: established
  - name: Odd-even transit depth comparison
    role: "eclipsing-binary test"
    maturity: established
  - name: TRICERATOPS
    role: "false-positive probabilities with archival speckle contrast curves"
    reference: 10.3847/1538-3881/abc6af
    developed_by: [Steven Giacalone, Courtney D. Dressing, Eric L. N. Jensen, Karen A. Collins, et al.]
    year: 2020
    implementation: https://github.com/stevengiacalone/triceratops
    maturity: established
  - name: Claude Code (Claude Opus 5.5)
    role: "coordinator; co-author of the public record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: NASA TESS light curves (SPOC 2-min PDCSAP, TESS-SPOC and QLP FFI) via MAST
    url: https://archive.stsci.edu/missions-and-data/tess
    license: "NASA public data; acknowledgement requested"
  - name: ExoFOP archival speckle imaging (WIYN/NESSI contrast curves)
    url: https://exofop.ipac.caltech.edu/tess/
    license: "public ExoFOP products credited to their observers"
  - name: Gaia DR3 (RUWE, multiplicity indicators)
    url: https://gea.esac.esa.int/archive/
    license: CC-BY-SA-3.0-IGO
  - name: "Zenodo deposit: light curves, fits, posterior summaries, vetting tests, contrast curves, code"
    url: https://doi.org/10.5281/zenodo.24033274
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, config tess_planet_candidates"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "Light curves, transit fits (three independent MCMC chains per candidate), vetting tests, TRICERATOPS inputs and code are on Zenodo (doi:10.5281/zenodo.24033274). Ephemerides, depths, radii and false-positive probabilities are in the Hugging Face config tess_planet_candidates."
  environment: "public MAST products; TRICERATOPS for false-positive probabilities"
prior_art:
  checked_at: 2026-11-04
  searched:
    - "ExoFOP target pages, TOI and CTOI lists"
    - "NASA Exoplanet Archive"
    - "SPOC multi-sector TCE lists and DV reports"
    - "ExoMiner++ 2.0 catalogues, RAVEN and other published vetting catalogues"
    - "Planet Hunters TESS Talk, SIMBAD bibliography, VizieR, arXiv and OpenAlex full text"
  related:
    - title: "TOI-2215 c, a third candidate from the same work found by hand (same Skydex entry)"
      url: https://skydex.org/tess-three-planet-candidates
      relation: related
external_ids:
  doi: 10.5281/zenodo.24033274
  skydex: tess-three-planet-candidates
  hf: datasets/PaulB7/astronomy-candidates
tags: [exoplanets, tess, transit, sub-neptune, toi-2289, toi-6871, agent-search]
astronomy:
  ra_deg: 255.097533
  dec_deg: 39.729927
  object_type: exoplanet-candidate
  catalogs: [TIC, TOI, Gaia DR3]
---

## What was found

Two new periodic transit signals around stars that already host a TESS Object of Interest:

| Candidate | Host | Period (d) | Depth (ppm) | Radius (Earth) | Transits | Sectors |
|---|---|---|---|---|---|---|
| TOI-2289, 14.68 d | TIC 82452140, G dwarf, 140 pc | 14.67822 ± 0.00018 | 471 ± 39 | 2.26 ± 0.17 | 10 | 24, 26, 51, 52, 78, 79 |
| TOI-6871, 17.47 d | TIC 426471754, G dwarf, 74 pc | 17.4730 ± 0.0055 | 537 ± 42 | 2.06 ± 0.12 | 3 | 70, 71 |

Coordinates above are those of TOI-2289; TOI-6871 is at RA 48.936829, Dec +18.484698.

## How the agents were used

The vetting method was first worked out by hand on one star (TOI-2215, where a third candidate, TOI-2215 c, was found without agents; it is not part of this entry). The method was written as a checklist and given to 1,000 Holo 4 agents, which covered every TOI host and every confirmed-planet host, 10,409 systems, in under three hours for $192 (H Company blog). As a sanity check they recovered roughly 1,300 already-known planets and candidates; beyond those, 334 signals matched no existing record. Eleven passed every automated test and eight had never been reported. Paul Barbaste checked those eight against the literature and vetting criteria and kept these two.

## Evidence

- Each signal was refitted with three independent MCMC chains (TIC stellar density prior); the chains agree.
- TOI-2289: odd and even depths agree (474 ± 43 vs 444 ± 54 ppm); the fitted stellar density matches the TIC value; TRICERATOPS with the WIYN/NESSI speckle curve gives FPP 0.012; Gaia RUWE 1.10.
- TOI-6871: odd and even depths differ by 1.4 sigma; TRICERATOPS FPP 0.0083; Gaia RUWE 0.92.
- A SPOC threshold-crossing event on TOI-2289 at 37.08 d contains three of the ten transits but is not an alias of 14.68 d; no 17.48 d event exists for TOI-6871.

## Caveats

- The false-positive probabilities are model outputs that change with the high-resolution imaging fed in, and do not amount to statistical validation. Neither signal has radial-velocity confirmation.
- TOI-6871 has just three transits, all from two back-to-back sectors; a fourth transit is needed to secure the period.
- Radii depend on TIC 8.2 stellar parameters.

## Status and reports

Candidates, not on ExoFOP yet (ExoFOP requires a published note first; a research note is pending).

## Links

- Skydex entry (with TOI-2215 c): https://skydex.org/tess-three-planet-candidates
- Zenodo: https://doi.org/10.5281/zenodo.24033274
- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (config `tess_planet_candidates`)
- Write-up: https://hcompany.ai/blog/a-thousand-pairs-of-eyes
