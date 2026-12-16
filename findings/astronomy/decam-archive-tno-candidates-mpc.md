---
id: decam-archive-tno-candidates-mpc
title: "Fourteen trans-Neptunian object candidates linked in archival DECam data and sent to the MPC, one on a ~310 au orbit"
summary: "Multi-night links in public DECam detections from 2013–2022 give 14 trans-Neptunian object candidates with orbit fits, including PBFP08 on an elongated orbit with a ≈ 310 au. All were sent to the Minor Planet Center in November 2026 and await its review."
claim: "Fourteen sets of archival DECam detections (2013–2022, 6 to 18 nights each) each fit one barycentric orbit beyond Neptune, among them PBFP08 with a ≈ 310 au, e ≈ 0.88, q ≈ 36.7 au, and none matched a known object or MPC tracklet on 2026-12-09; recovery near the predicted 2026–2027 positions would confirm the orbits."
domain: astronomy
status: candidate
discovered_at: 2026-11-16
autonomy: human-agent
autonomy_note: "AI agents ran the archive search and linking for two batches; Paul Barbaste reviewed every link, the image checks and the MPC submissions. PBT08 came from an earlier search credited to him without agents."
authors:
  - name: Paul Barbaste
    github: Paulhb7
    url: https://paulbarbaste.com
agents:
  - name: AI search and linking agents
    model: "not named in the public record"
    role: "ran the archive searches and orbit linking for the 11 objects of 2026-11-15 and the 2 of 2026-11-17 (Skydex: 'search and linking run with AI agents')"
  - name: Claude Code
    model: Claude Opus 5.5
    provider: Anthropic
    role: "coordinator; co-author of the public Skydex records (commit trailers)"
methods:
  - name: Anchored precovery
    role: "short anchor tracks tested against every other archive season on a grid of possible orbits (independent implementation)"
    developed_by: [Wolk, DePue, Farritor]
    year: 2026
    maturity: published-untested
  - name: Barycentric two-body orbit fit with light-time correction
    role: "orbit fits of the linked detections"
    maturity: established
  - name: Claude Code (Claude Opus 5.5)
    role: "coordinator; co-author of the public records"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: NOIRLab Source Catalog DR2 (DECam single-exposure detections, Gaia DR2 frame)
    url: https://datalab.noirlab.edu/nscdr2/
    license: "public archive data; acknowledgement required"
  - name: NOIRLab Astro Data Archive, DECam InstCal images (image checks and 2021–2022 positions of PBT08)
    url: https://astroarchive.noirlab.edu/
    license: "public archive data; acknowledgement required"
  - name: MPC Isolated Tracklet File and JPL Small-Body Database (identity checks)
    url: https://minorplanetcenter.net/
    license: "public"
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, configs tno_decam_mpc and tno_decam_mpc_astrometry"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "The exact ADES files submitted to the MPC and the fitted orbits (barycentric two-body elements, rms, H_V, submission IDs) are attached to the three Skydex entries; all 195 submitted positions and the 14 orbits are in the Hugging Face configs tno_decam_mpc_astrometry and tno_decam_mpc. Refitting those positions reproduces the orbits."
  environment: "barycentric ecliptic J2000 two-body fit with light time, mu = GM_sun x 1.0013414"
prior_art:
  checked_at: 2026-12-09
  searched:
    - "JPL list of 9,622 TNOs and Centaurs (2026-12-09), forward and reverse position tests"
    - "MPC Isolated Tracklet File of 2026-12-09, all stations, along each orbit (20 arcsec)"
    - "JPL Small-Body Identification at each predicted 2026-12-09 position"
    - "IMCCE SkyBoT; MPC WAMO submission status"
    - "arXiv:2611.14330 table of distant objects"
    - "not run: MPChecker"
  related:
    - title: "Table of distant outer Solar System objects in archival data (arXiv:2611.14330); two other links from the same search duplicated objects in it and were excluded"
      url: https://arxiv.org/abs/2611.14330
      relation: related
external_ids:
  skydex: decam-archive-tnos-mpc-2026-11-15
  hf: datasets/PaulB7/astronomy-candidates
tags: [tno, trans-neptunian, kuiper-belt, decam, precovery, mpc, solar-system]
images:
  - path: images/pbfp08-decam-2015-04-19.webp
    caption: "PBFP08 in a DECam VR exposure of 2015-04-19 (40 s, S/N 26.7). 21 arcsec stamp in the CCD frame, centred on the predicted position, not rotated to north."
    credit: "DECam / NOIRLab Astro Data Archive; stamp H Company"
astronomy:
  ra_deg: 188.8277153
  dec_deg: -7.1441376
  epoch: "MJD 56397.994022 (first PBFP08 position)"
  object_type: trans-neptunian-object
  catalogs: [NOIRLab Source Catalog DR2]
---

## What was found

Fourteen faint moving objects recovered in public archival images from the Dark Energy Camera (DECam, MPC code W84), each linked over several nights and years and fitted with an orbit beyond Neptune. Three batches, each with its own date:

| Batch | Objects | Identified | Sent to the MPC | Skydex |
|---|---|---|---|---|
| Parallax search for distant TNOs | PBT08 | 2026-10-31 | 2026-11-07 | pbt08-tno-candidate |
| Anchored precovery | PBFP08, PBFE49, PBFE61, PBFE14, PBFE26, PBFE27, PBFE33, PBFE34, PBFE43, PBFE46, PBFP15 | 2026-11-13 | 2026-11-15 | decam-archive-tnos-mpc-2026-11-15 |
| High-ecliptic-latitude search | PBQ3P08, PBQ3P13 | 2026-11-16 | 2026-11-17 | decam-nsc-highlat-tnos-mpc-2026-11-17 |

`discovered_at` is the latest of these dates, so it never overstates priority for any object; each batch keeps its own date in this table. The highlight, PBFP08, was identified on 2026-11-13.

Selected orbits (barycentric, formal errors only):

| Object | Nights / oppositions | rms (arcsec) | a (au) | e | i (deg) | q (au) | H_V |
|---|---|---|---|---|---|---|---|
| PBFP08 | 18 / 2013–2019 | 0.103 | 309.9 | 0.881 | 20.1 | 36.7 | 6.8 |
| PBFE34 | 8 / 2013–2018 | 0.143 | 151.0 | 0.789 | 13.0 | 31.9 | 8.1 |
| PBFE49 | 8 / 2014–2018 | 0.076 | 50.9 | 0.242 | 7.7 | 38.6 | 6.0 |
| PBT08 | 11 / 4 oppositions 2017–2022 | 0.10 | 46.6 | 0.227 | 34.1 | 36.0 | 5.7 |
| PBQ3P13 | 6 / 2016–2018 | n/a | 42.8 | 0.102 | 37.0 | 38.5 | 6.5 |

The other nine are listed with their elements in the dataset. None is a dwarf-planet candidate by size (H_V 5.7 to 8.1, roughly 65 to 490 km for albedos 0.25 to 0.04).

## How the agents were used

For the eleven-object and two-object batches, the archive search and linking were run with AI agents, according to the Skydex records. The anchored-precovery batch is an independent implementation of the technique announced on 2026-11-11 by Wolk, DePue and Farritor: 49,466 short anchor tracks were tested against every other archive season with a grid of possible orbits, then full orbits were fitted. PBT08 came out of an earlier parallax-based search; its public record credits Paul Barbaste without naming agents. Paul Barbaste reviewed every link, the image checks and the submissions.

## Evidence

- Before keeping any unknown object, the linking recovered 184 objects from the JPL Small-Body Database and 40 other designated objects.
- For every object, DECam frames were inspected where the orbit says it should be, also on nights left out of the fit. PBFP08 is a point source in all 45 exposures measured (2013–2018).
- PBT08: an independent linking pipeline run blind on its 2017 arc found the same orbit, and fitting without one season at a time predicts the omitted season to within 0.12–0.41 arcsec rms.
- No identity match on 2026-12-09: the nearest catalogued TNO or Centaur to any predicted position is 486 arcsec away, no catalogued orbit comes within 120 arcsec in the reverse test, and no isolated MPC tracklet lies within 20 arcsec of any orbit.

## Caveats

- The MPC asks for SARC review of archival W84 astrometry; all fourteen submissions are held for that review, with no designation or identification yet.
- On 2026-12-09 the MPC flagged all positions of PBFP08, PBFE49, PBFE34 and PBFP15 (and one of PBFE46) as near-duplicates of observations it already holds, without saying which. Whether someone else reported these detections first is open.
- MPChecker was not run. Some arcs are short (PBQ3P13: 7 positions on 6 nights).

## Status and reports

Submitted to the Minor Planet Center on 2026-11-07 (PBT08), 2026-11-15 (eleven objects) and 2026-11-17 (two objects); pending SARC review.

## Links

- Skydex: https://skydex.org/decam-archive-tnos-mpc-2026-11-15, https://skydex.org/decam-nsc-highlat-tnos-mpc-2026-11-17, https://skydex.org/pbt08-tno-candidate
- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (configs `tno_decam_mpc`, `tno_decam_mpc_astrometry`)
