---
id: fashi-zoa-465-galaxy-candidates
title: "465 candidate galaxies behind the northern Milky Way matched to FAST hydrogen sources"
summary: "Holo 4 agents inspected images of 12,284 FAST hydrogen sources hidden behind the Milky Way. After known objects were removed, 465 show a galaxy that no catalog listed. Candidates only: a spectrum is needed to tie each galaxy to its hydrogen."
claim: "For 465 FASHI DR2 H I sources at low Galactic latitude, Pan-STARRS1 and unWISE images show a candidate galaxy counterpart with no catalog entry or publication found in the sources checked on 2026-11-08/09; an optical redshift or H I interferometry matching each FASHI velocity would confirm the association."
domain: astronomy
status: candidate
discovered_at: 2026-11-09
autonomy: human-agent
autonomy_note: "Paul Barbaste designed the method by hand on one field (Hermes); Holo 4 agents graded all 12,284 fields; he ran the catalog verification and set the final status of every object."
authors:
  - name: Paul Barbaste
    github: Paulhb7
    url: https://paulbarbaste.com
agents:
  - name: Holo 4 agents
    model: Holo 4
    provider: H Company
    role: "first-pass image grading: three independent looks per field at Pan-STARRS1 gri and unWISE cutouts, then multi-band re-grading of the survivors"
    cost_usd: 215
    compute: "about $1.75 per 100 fields for the three looks at 12,284 fields (H Company blog, 2026-11-25)"
  - name: Claude Code
    model: Claude Opus 5.5
    provider: Anthropic
    role: "coordinator; co-author of the public Skydex record (commit trailer)"
methods:
  - name: Visual counterpart search for H I sources in optical and infrared cutouts
    role: "selection rules, three-look vote and verification records"
    reference: 10.5281/zenodo.24031885
    developed_by: [Paul Barbaste]
    year: 2026
    maturity: published-untested
  - name: Holo 4 vision agents
    role: "three independent looks per field and multi-band re-grading of survivors"
    reference: https://hcompany.ai/holo4
    developed_by: [H Company]
    year: 2026
    maturity: published-untested
  - name: Claude Code (Claude Opus 5.5)
    role: "coordinator; co-author of the public record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: FAST All Sky H I survey, FASHI DR2 (Zhang et al. 2026; H I positions, velocities, line widths)
    url: https://arxiv.org/abs/2606.31539
    license: "FASHI team data; values used unchanged and credited"
  - name: Pan-STARRS1 DR2 images (STScI / MAST)
    url: https://outerspace.stsci.edu/display/PANSTARRS
    license: "public archive data; acknowledgement required"
  - name: unWISE coadds (via the Legacy Survey cutout service)
    url: https://www.legacysurvey.org/viewer
    license: "public archive data; acknowledgement required"
  - name: UKIDSS Galactic Plane Survey DR11
    url: http://wsa.roe.ac.uk/
    license: "public archive data; acknowledgement required"
  - name: Candidate catalog, verification records, frozen test sets and scripts (Zenodo, version 2)
    url: https://doi.org/10.5281/zenodo.24031885
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, config galaxies_zoa_465"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "The full 12,284-field catalog, one verification record per candidate, the frozen dev/blind/held-out test sets, selection rules and scripts are on Zenodo (doi:10.5281/zenodo.24031885). The 465 PASS rows and all 6,910 proposed counterparts are in the Hugging Face config galaxies_zoa_465."
  environment: "public archives only (FASHI DR2, Pan-STARRS1, unWISE, UKIDSS GPS, VizieR/NED/SIMBAD/HyperLEDA)"
prior_art:
  checked_at: 2026-11-09
  searched:
    - "120 VizieR tables, with a known-object control position in every batched query"
    - "NED, SIMBAD (CfA mirror), HyperLEDA"
    - "SDSS DR17 and DESI DR1 redshifts, WISE-PS1-STRM"
    - "Gaia DR3 galaxy candidates; NVSS and LoTSS-DR3 radio; Sharpless, LBN and LDN nebulae"
    - "independent second check with its own queries and a literature search"
  related:
    - title: "Independent audit (Tim Lantin, Skydex follow-up, 2026-12-10): catalogues not queried by the original check; 3 of the 465 have a prior identification"
      url: https://github.com/macrogrants/skydex/blob/main/findings/followups/fashi-zoa-465-galaxies/unqueried-catalogue-crossmatch.md
      relation: related
    - title: "Nearby FASHI galaxies matched to optical images (arXiv:2604.09082); lists J060959.71-053313.5, one of the 465, as a Local Volume dwarf candidate"
      url: https://arxiv.org/abs/2604.09082
      relation: same
    - title: "Search for starless H I sources in FAST data (arXiv:2604.14699); marks sources near the Galactic plane as uncertain"
      url: https://arxiv.org/abs/2604.14699
      relation: related
external_ids:
  doi: 10.5281/zenodo.24031885
  skydex: fashi-zoa-465-galaxies
  hf: datasets/PaulB7/astronomy-candidates
tags: [galaxies, zone-of-avoidance, hi-21cm, fashi, pan-starrs, unwise, vision-agents, catalog]
images:
  - path: images/fashi-j044333-ps1.webp
    caption: "Top-ranked candidate, at FASHI J044333.53+435751.2 (about 260 million light-years if it is the H I source). Pan-STARRS1 gri, 90 arcsec, north up, east left."
    credit: "Pan-STARRS1 (STScI / MAST)"
astronomy:
  ra_deg: 70.90638
  dec_deg: 43.96206
  object_type: galaxy
  catalogs: [FASHI DR2, Pan-STARRS1 DR2, unWISE, UKIDSS GPS]
---

## What was found

Dust in the plane of the Milky Way hides the galaxies behind it, but 21 cm radio emission from cold hydrogen passes through. The FASHI DR2 survey of the FAST telescope lists 12,284 hydrogen sources at low Galactic latitude with no known galaxy inside its 2.9 arcmin beam. This finding is a list of 465 of those sources where an optical or infrared image shows a galaxy close to the hydrogen position and no catalog lists that galaxy.

The coordinates above are those of the top-ranked candidate; the full list is in the linked dataset.

## How the agents were used

The method was first carried out by hand on one field (see the Hermes finding). It was then handed to Holo 4 agents, which looked at Pan-STARRS1 and unWISE cutouts of every field with the source's velocity, line width and expected angular size. Every field received three independent looks; a galaxy was kept when at least two looks agreed within 30 arcsec. A second, independent classifier graded the same cutouts, and survivors were graded again on multi-band images (Pan-STARRS1 colour and deep stack, unWISE, UKIDSS GPS). The H Company blog gives about $215 for the three looks at all fields. Paul Barbaste ran the catalog verification and set the final status of every object.

## Evidence

- On fields the agents had never seen, the vote recovered 81% of known galaxies hidden among them and proposed a galaxy in 16% of blank fields (some of which are real background galaxies).
- Twenty known galaxies were slipped unmarked into the multi-band runs; both classifiers passed all of them.
- The pipeline found many already-catalogued galaxies blind: 2,245 removed in a first catalog pass, then 874 more found to be listed or known during object-level checks.
- Empty catalog answers were only counted as "no entry" when a control position in the same request came back with its known row.
- Result: 124 class A and 341 class B candidates, H I velocities cz 618 to 21,218 km/s.

## Caveats

- The images show a galaxy near each hydrogen position; they do not prove it emits that hydrogen. The working estimate is that two thirds to nine tenths are the true source, depending on class; this rate was not measured on the final list.
- Distances (cz / H0 with H0 = 70 km/s/Mpc) hold only if the association holds.
- An independent audit on 2026-12-10 found a prior identification for 3 of the 465 (one Local Volume dwarf candidate, one FASHI DR1 counterpart, one 2MASX entry without type) and survey-level galaxy flags for about 50 more. 462 had no galaxy-catalog entry in anything that answered.
- 284 further candidates stay at REVIEW and are not counted.

## Status and reports

Candidate. Catalog public on Zenodo; a short research note was submitted (pending) and a CDS submission is planned. No follow-up spectroscopy yet.

## Links

- Skydex entry: https://skydex.org/fashi-zoa-465-galaxies
- Zenodo: https://doi.org/10.5281/zenodo.24031885
- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (config `galaxies_zoa_465`)
- Write-up: https://hcompany.ai/blog/a-thousand-pairs-of-eyes
