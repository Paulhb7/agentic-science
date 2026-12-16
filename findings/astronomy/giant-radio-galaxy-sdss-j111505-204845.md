---
id: giant-radio-galaxy-sdss-j111505-204845
title: "Candidate 1.3 Mpc giant radio galaxy hosted by SDSS J111505.90+204845.1 at z = 0.663"
summary: "LOFAR images connect two radio lobes to a compact core on a galaxy with a BOSS redshift of 0.663, for a projected size of 1.30–1.38 Mpc, above the 0.7 Mpc giant threshold. The parts were catalogued separately before; no giant radio galaxy catalog lists the whole source."
claim: "The LoTSS-DR3 lobes 102″ NE and 46″ SW of SDSS J111505.90+204845.1 (BOSS z = 0.6633) form one radio source with its FIRST/VLASS core, of projected size 1.30–1.38 Mpc (Planck18); high-resolution or polarisation imaging showing no unrelated source in the NE lobe would firm up the giant classification."
domain: astronomy
status: candidate
discovered_at: 2026-11-07
autonomy: human-agent
autonomy_note: "AI agents graded LoTSS fields with a rubric fixed before testing; Paul Barbaste measured this candidate and inspected its spectrum."
authors:
  - name: Paul Barbaste
    github: Paulhb7
    url: https://paulbarbaste.com
agents:
  - name: Holo 4 agents
    model: Holo 4
    provider: H Company
    role: "graded LoTSS radio fields with a rubric frozen before the held-out test (the Skydex entry says 'AI agents'; the dataset card names Holo 4 for first-pass inspection)"
  - name: Claude Code
    model: Claude Opus 5.5
    provider: Anthropic
    role: "coordinator; co-author of the public Skydex record (commit trailer)"
methods:
  - name: Holo 4 vision agents
    role: "first-pass grading of LoTSS fields with a frozen rubric"
    reference: https://hcompany.ai/holo4
    developed_by: [H Company]
    year: 2026
    maturity: published-untested
  - name: Connected-component size measurement on sigma-clipped radio maps
    role: "3, 4 and 5 sigma components containing the core; maximum convex-hull separation"
    maturity: established
  - name: Planck 2018 cosmological parameters
    role: "angular-to-physical size at the BOSS redshift (astropy Planck18)"
    reference: 10.1051/0004-6361/201833910
    developed_by: [Planck Collaboration]
    year: 2020
    maturity: established
  - name: Astropy
    role: "cosmology and FITS handling"
    reference: 10.3847/1538-4357/ac7c74
    developed_by: [The Astropy Collaboration]
    year: 2022
    implementation: https://www.astropy.org
    maturity: established
  - name: Claude Code (Claude Opus 5.5)
    role: "coordinator; co-author of the public record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: LOFAR Two-metre Sky Survey DR3 (144 MHz, 6 and 20 arcsec maps)
    url: https://lofar-surveys.org/
    license: "public survey data; acknowledgement required"
  - name: VLA FIRST, VLASS Single Epoch 2.2 and 3.2, NVSS
    url: https://public.nrao.edu/
    license: "public NRAO survey data; acknowledgement required"
  - name: SDSS DR17 BOSS spectrum 6429-56274-0286
    url: https://www.sdss4.org/dr17/
    license: "public SDSS data; acknowledgement required"
  - name: Legacy Surveys DR9 image cutout
    url: https://www.legacysurvey.org/
    license: "public survey data; acknowledgement required"
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, config giant_radio_galaxy"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "All inputs are public. The size is measured on native LoTSS-DR3 6 arcsec FITS with a local 3-sigma-clipped background (2.7–7 arcmin annulus), as the 8-connected component containing the core thresholded at 3, 4 and 5 sigma, taking the maximum convex-hull separation and astropy Planck18 at the BOSS redshift. Analysis scripts are not attached to the original entry; an independent re-measurement with code is in the Skydex follow-up linked under prior art."
  environment: "astropy (Planck18 cosmology)"
prior_art:
  checked_at: 2026-11-10
  searched:
    - "giant radio galaxy catalogues: Mostert 2024, Dabhade 2020, Oei 2023, Lao 2026 (nearest entry 40 arcmin)"
    - "DRAGNhunter 2023 (J/ApJS/267/37)"
    - "NED and SIMBAD cones of 3 arcmin"
    - "LoTSS-DR2 value-added catalogue (field outside the footprint)"
    - "web search on the host designation; ADS full text not done"
  related:
    - title: "van Velzen, Falcke & Körding 2015: the compact 46 arcsec pair [VFK2015] J168.77161+20.80751, without host or redshift"
      url: https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/MNRAS/446/2985
      relation: related
    - title: "LoTSS-DR3 giant radio galaxy list (Manik et al., arXiv:2611.13185): nearest row 28 arcmin away"
      url: https://arxiv.org/abs/2611.13185
      relation: related
    - title: "Independent catalogue and NE-lobe check (Tim Lantin, Skydex follow-up, 2026-12-10): no match in 25 lists; NE-lobe origin still open"
      url: https://github.com/macrogrants/skydex/blob/main/findings/followups/sdss-j111505-204845-grg/catalogue-and-ne-peak-check.md
      relation: related
external_ids:
  skydex: sdss-j111505-204845-grg
  hf: datasets/PaulB7/astronomy-candidates
tags: [radio-galaxy, giant-radio-galaxy, lofar, lotss, agn, vision-agents]
images:
  - path: images/lotss-legacy-overlay.webp
    caption: "Left: LoTSS-DR3 144 MHz at 6 arcsec. Right: Legacy Surveys DR9 with LoTSS contours. 5 x 5 arcmin; red cross marks the BOSS host at z = 0.663."
    credit: "LOFAR LoTSS-DR3, Legacy Surveys DR9; composition H Company"
astronomy:
  ra_deg: 168.77462075
  dec_deg: 20.81253642
  object_type: agn
  catalogs: [SDSS DR17, LoTSS-DR3, FIRST, VLASS, NVSS]
---

## What was found

A radio source about 3 arcmin across in LoTSS-DR3 whose two lobes line up on opposite sides (179.9 degree opening angle) of a compact radio core sitting on the galaxy SDSS J111505.90+204845.1. Its BOSS spectrum gives z = 0.66332, so the source spans 1.30 to 1.38 Mpc in projection (3 to 5 sigma contours), well above the usual 0.7 Mpc definition of a giant radio galaxy. Pieces of the emission were already catalogued (7C 1112+2104, two NVSS sources, and a compact pair in van Velzen et al. 2015), but not as one source with a host and a redshift. This is a new identification, not a new radio detection.

## How the agents were used

LoTSS fields were graded by AI agents with a rubric fixed before testing. On a held-out set the rubric recovered 22 of 25 known giant radio galaxies (88%) and flagged 2 of 15 blank fields, none at the top grade. Paul Barbaste measured this candidate and inspected its spectrum.

## Evidence

- Host: Ca II H and K, the 4000 Å break and the G band are visible at the pipeline redshift (zWarning 0). The FIRST core component lies 0.15 arcsec from the host.
- The core is recovered in two VLASS epochs (2021 and 2024, 6.4 and 7.5 sigma).
- Core and both lobes form one connected region from 3 sigma to about 8.5 sigma at 6 arcsec resolution, and the connection survives a one-beam morphological opening; it does not depend on the smoothed 20 arcsec map.
- NVSS detects both lobe regions independently (9 and 30 sigma).

## Caveats

- The giant classification depends on both lobes belonging to this host. Two faint SDSS galaxies without spectra lie 2.5 and 5.3 arcsec from the NE lobe peak; no core is seen at them, but a blend is not excluded.
- Sizes are pixel-centre spans, not beam-deconvolved. No spectral index or chance-alignment probability was derived.
- An ADS full-text search was not run.

## Status and reports

Candidate; not yet reported elsewhere.

## Links

- Skydex entry: https://skydex.org/sdss-j111505-204845-grg
- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (config `giant_radio_galaxy`)
