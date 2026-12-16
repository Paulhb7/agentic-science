---
id: spherex-cold-brown-dwarf-candidates
title: "Twelve cold T-type brown dwarf candidates from methane absorption in stacked SPHEREx photometry"
summary: "Stacking hundreds of SPHEREx exposures along CatWISE proper motions reveals a methane dip in 12 faint moving sources, fitted as T7–T8 brown dwarfs. Released publicly on 2026-11-14; another team independently listed all 12 on 2026-11-27."
claim: "Twelve CatWISE2020 high-proper-motion sources show methane absorption, F(3.15–3.50 µm)/F(3.83–4.20 µm) < 0.3 at S/N ≥ 5, in stacked SPHEREx DR1/QR3 photometry, consistent with T7–T8 brown dwarfs; near-infrared spectra showing T-dwarf methane and water bands would confirm each one."
domain: astronomy
status: candidate
discovered_at: 2026-11-14
autonomy: human
autonomy_note: "The search is Paul Barbaste's Blinking Sky tool (NASA Space Apps 2026); the only documented agent role is co-writing the public record."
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
  - name: Blinking Sky forced photometry and proper-motion stacking
    role: "SPHEREx level-2 photometry at proper-motion-propagated positions, stacked into bands"
    reference: https://github.com/Paulhb7/blinking-sky
    developed_by: [Paul Barbaste]
    year: 2026
    implementation: https://github.com/Paulhb7/blinking-sky
    maturity: published-untested
  - name: SPHEREx Photometry and Image Fitting Framework (SPIFF) spectrophotometry library
    role: "brown dwarf templates used to fit spectral types"
    reference: 10.5281/zenodo.19051216
    developed_by: [Jonathan Gagné, Jacqueline K. Faherty, Azul Ruiz Diaz, Louis-Philippe Coulombe, et al.]
    year: 2026
    maturity: published-untested
  - name: Claude Code (Claude Opus 5.5)
    role: "co-author of the public record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: NASA SPHEREx DR1 and QR3 level-2 images (NASA/IPAC IRSA)
    url: https://irsa.ipac.caltech.edu/Missions/spherex.html
    license: "NASA public data; credit NASA/JPL-Caltech/SPHEREx and NASA/IPAC IRSA"
  - name: CatWISE2020 positions and proper motions
    url: https://irsa.ipac.caltech.edu/
    license: "NASA public data; acknowledgement required"
  - name: Gagné et al. 2026 SPHEREx brown dwarf templates
    url: https://doi.org/10.5281/zenodo.19051216
  - name: Legacy Surveys DR10 cutouts
    url: https://www.legacysurvey.org/
    license: "public survey data; acknowledgement required"
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, config spherex_cold_dwarfs"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "The browser tool that reads SPHEREx level-2 images by byte range from the public IRSA bucket, does forced photometry at proper-motion-propagated positions and stacks them into bands is open source (github.com/Paulhb7/blinking-sky, commit d29b258 holds the 2026-11-14 data file). Per-candidate positions, motions, methane index, fitted type and validation counts are in the Hugging Face config spherex_cold_dwarfs and in the Skydex entry."
  environment: "browser (Blinking Sky, NASA Space Apps Challenge 2026); live demo at blinking-sky.vercel.app"
prior_art:
  checked_at: 2026-11-14
  searched:
    - "SIMBAD"
    - "published brown dwarf lists and typings: Kirkpatrick et al. 2024, Meisner et al. 2020, Karpov et al. 2025, Brooks et al. 2024, Schneider et al. 2026, Griffith et al. 2012, Carnero Rosell et al. 2019, Burgasser et al. 2025"
    - "full-text literature search was not possible on that date"
  related:
    - title: "Cepeda-Arroita & Rebolo, New cold brown dwarfs with SPHEREx (arXiv:2611.37777, 2026-11-27): lists all 12 as new T7–T9 dwarfs, independently and 13 days later"
      url: https://arxiv.org/abs/2611.37777
      relation: same
    - title: "Honaker et al., New Backyard Worlds: Planet 9 discoveries (arXiv:2612.08216, 2026-12-04): Magellan/FIRE spectrum of CWISE J121122.23-160045.9, type T8 ± 1"
      url: https://arxiv.org/abs/2612.08216
      relation: same
    - title: "Novelty audit (Tim Lantin, Skydex follow-up, 2026-12-10)"
      url: https://github.com/macrogrants/skydex/blob/main/findings/followups/spherex-cold-dwarf-candidates/novelty-audit.md
      relation: related
external_ids:
  skydex: spherex-cold-dwarf-candidates
  hf: datasets/PaulB7/astronomy-candidates
  github: Paulhb7/blinking-sky
tags: [brown-dwarfs, t-dwarfs, spherex, catwise, methane, space-apps]
images:
  - path: images/cwise-j235953-legacy.webp
    caption: "CWISE J235953.52-280957.6, fitted T7 with a firm methane dip. Legacy Surveys DR10 colour, 67 arcsec, north up, east left."
    credit: "Legacy Surveys DR10"
astronomy:
  ra_deg: 359.97301
  dec_deg: -28.166817
  epoch: "2025.9 (CatWISE2020 position propagated with its proper motion)"
  object_type: brown-dwarf
  catalogs: [CatWISE2020, SPHEREx DR1, SPHEREx QR3]
---

## What was found

Cold brown dwarfs are bright around 4 µm and almost vanish in the methane band near 3.3 µm. SPHEREx observes the whole sky in many narrow bands, but each exposure is shallow. By measuring CatWISE2020 moving sources in every SPHEREx level-2 exposure at the position predicted from their proper motion (267 to 459 exposures each) and stacking the results, 12 sources show a clear methane dip. Template fits give T7 for ten and T8 for two (±1 subtype). Eight dips are rated firm and four likely. They have W2 = 15.0 to 15.8 and proper motions of 0.24 to 0.40 arcsec per year.

Coordinates above are those of the first candidate; the twelve are listed in the dataset.

## How the work was done

The search was built as Blinking Sky, Paul Barbaste's NASA Space Apps Challenge 2026 project (Global Nominee), a browser tool that streams SPHEREx images from the public archive. The public Skydex record was co-written with Claude Code. No other agent role is documented in the sources.

## Evidence

- Same pipeline on known objects: 19 of 21 confirmed T/Y dwarfs brighter than W2 = 15.25 show the dip; no dip in 65 field stars, 75 fixed red sources or 116 empty positions.
- Three spectroscopically typed dwarfs in the same run were recovered blind with T5–T7 fits.
- Three false dips (a protostar with ice absorption, a dense core, a diffraction spike) were caught and rejected.

## Caveats

- Types come from low-resolution photometry, not spectra. The method is reliable to about W2 = 15.2; several candidates are fainter than that.
- The "likely" dip level was defined after seeing the data.
- Priority: the list was first made public on 2026-11-14 (Blinking Sky repository). Cepeda-Arroita & Rebolo independently reported all 12 as new T dwarfs on 2026-11-27, and one (CWISE J121122.23-160045.9) now has a T8 spectrum from Honaker et al. The original check was correct on its date; these objects should be credited jointly with that later work.

## Status and reports

Candidates; not reported to a journal.

## Links

- Skydex entry: https://skydex.org/spherex-cold-dwarf-candidates
- Code: https://github.com/Paulhb7/blinking-sky
- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (config `spherex_cold_dwarfs`)
