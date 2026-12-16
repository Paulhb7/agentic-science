---
id: hestia-ir-excess-k-dwarfs
title: "Project Hestia: two K dwarfs with warm infrared excess left by a Dyson-sphere screen, natural dust favoured"
summary: "Three screens for Dyson-sphere-like signatures in Gaia, WISE, SPHEREx and ZTF data leave two K dwarfs with an unexplained warm infrared excess. Both look like natural dust, not technology. One of them, Hestia-2, was reported a week earlier by another author."
claim: "Two K dwarfs, Gaia DR3 3185534744745265536 (Hestia-1, a K7 dipper with L_IR/L★ about 0.05) and Gaia DR3 5628404318169472 (Hestia-2, a ~940 K excess in SPHEREx), keep a mid-infrared excess on the star after deblending, radio and neighbour vetoes; sub-arcsecond mid-infrared imaging and optical spectra would test the favoured natural-dust explanation."
domain: astronomy
status: candidate
discovered_at: 2026-12-10
autonomy: human-agent
autonomy_note: "The record says automated agents ran the three screens and vetoes; it does not show them producing the claim alone, so the less agentic level is used. Claude Code co-wrote the record."
authors:
  - name: Paul Barbaste
    github: Paulhb7
    url: https://paulbarbaste.com
agents:
  - name: Automated screening agents
    model: "not named in the public record"
    role: "ran the three screens and their vetoes (record: 'measured with automated agents')"
  - name: Claude Code
    model: Claude Opus 5.5
    provider: Anthropic
    role: "coordinator; co-author of the submitted record (commit trailer)"
methods:
  - name: SED infrared-excess screen in the style of Project Hephaistos
    role: "screen D1 (still running its vetoes when the record was written)"
    reference: 10.1093/mnras/stae1186
    developed_by: [Matías Suazo, Erik Zackrisson, Priyatam K. Mahto, Fabian Lundell, et al.]
    year: 2024
    maturity: published-untested
  - name: The Tractor
    role: "Legacy Surveys deblending of W1-W4 photometry (veto)"
    reference: https://ui.adsabs.harvard.edu/abs/2016ascl.soft04008L/abstract
    developed_by: [Dustin Lang, David W. Hogg, David Mykytyn]
    year: 2016
    implementation: https://github.com/dstndstn/tractor
    maturity: established
  - name: SPHEREx forced photometry
    role: "0.75-5 micron spectra at the stars' positions (screen D3)"
    maturity: established
  - name: Claude Code (Claude Opus 5.5)
    role: "co-author of the submitted record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: Gaia DR3 and DR4 (astrometry, photometry, epoch photometry)
    url: https://gea.esac.esa.int/archive/
    license: CC-BY-SA-3.0-IGO
  - name: 2MASS and AllWISE (NASA/IPAC IRSA)
    url: https://irsa.ipac.caltech.edu/
    license: "NASA public data; acknowledgement required"
  - name: Legacy Surveys DR10 Tractor catalogues and cutouts
    url: https://www.legacysurvey.org/
    license: "public survey data; acknowledgement required"
  - name: NASA SPHEREx DR1 and QR3 level-2 images (forced photometry)
    url: https://irsa.ipac.caltech.edu/Missions/spherex.html
    license: "NASA public data; credit NASA/JPL-Caltech/SPHEREx and NASA/IPAC IRSA"
  - name: ZTF light curves (IRSA)
    url: https://irsa.ipac.caltech.edu/Missions/ztf.html
    license: "public data; acknowledgement required"
  - name: NVSS, FIRST and RACS radio catalogues (radio veto)
    url: https://heasarc.gsfc.nasa.gov/
    license: "public"
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, config hestia_ir_excess"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "Only public archives are used. The submitted Skydex record (pending review) attaches the Hestia-1 ZTF light curve, the Hestia-2 SPHEREx flux ratio to a colour-matched photosphere and an offline script that recomputes the quoted dip depths and excess levels; the two stars and their properties are in the Hugging Face config hestia_ir_excess."
prior_art:
  checked_at: 2026-12-10
  searched:
    - "SIMBAD (CfA mirror) within 30 arcsec"
    - "OpenAlex and Zenodo full-text search on Gaia, 2MASS, AllWISE and Tycho identifiers"
    - "Skydex findings and follow-ups"
    - "AAVSO VSX; Gaia DR3 variability classification"
    - "not done: VizieR all-catalogue cone and NED (services unavailable)"
  related:
    - title: "Bulutoglulari 2026, ULKER22 Technical Note #1: Hestia-2 already reported as a variable extreme-dust K5 dwarf (NEOWISE dust at 857 K)"
      url: https://doi.org/10.5281/zenodo.24761297
      relation: same
    - title: "Skydex: refutation of Project Hephaistos candidate F and screen of 212 habitable-zone hosts (deblending veto used here)"
      url: https://skydex.org/hz-hosts-300k-hephaistos-f
      relation: related
external_ids:
  hf: datasets/PaulB7/astronomy-candidates
tags: [technosignatures, dyson-sphere, infrared-excess, debris-disk, dipper, spherex, k-dwarfs]
images:
  - path: images/hestia-figure.webp
    caption: "Left: ZTF g and r light curve of Hestia-1 with irregular dips up to about 1 mag. Right: SPHEREx spectrum of Hestia-2 divided by a colour-matched photosphere, rising smoothly from about 2 µm. Both panels are measured data."
    credit: "ZTF (IRSA), NASA SPHEREx (IRSA); figure H Company"
astronomy:
  ra_deg: 68.153667
  dec_deg: -9.568772
  epoch: "J2016.0 (Gaia DR3)"
  object_type: star
  catalogs: [Gaia DR3, AllWISE, SPHEREx DR1, ZTF]
---

## What was found

A search for stars that could hide waste heat from large artificial structures (Dyson-sphere-like signatures) ran three independent screens on nearby Gaia stars:

- D2, grey dimming plus infrared excess: of 54,421 stars closer than 500 pc whose Gaia DR4 light curves contain dips, one survives all cuts, Hestia-1.
- D3, featureless SPHEREx excess: 471 stars within 250 pc with a WISE excess, each with a 0.75–5 µm SPHEREx spectrum from forced photometry, compared with 112 control stars; one smooth excess without a catalog explanation, Hestia-2.
- D1, an SED excess screen in the style of Project Hephaistos, was still running its vetoes when the record was written.

Hestia-1 (Gaia DR3 3185534744745265536, K7 dwarf, 151 pc) has a W3 excess on the star itself (Tractor S/N 82), irregular dips of up to about 1 mag in ZTF between 2018 and 2025, and extinction local to the star. Hestia-2 (Gaia DR3 5628404318169472, K5 dwarf, 232 pc) shows a smooth excess rising from about 2 µm to 3.7 times the photosphere at 5 µm, best fitted by dust near 940 K.

Coordinates above are those of Hestia-1; Hestia-2 is at RA 43.548273, Dec +5.882712.

## How the agents were used

The record states that the screens were measured with automated agents; the specific agents are not named. The submitted record was co-written with Claude Code.

## Evidence

- Vetoes for both: Legacy Surveys Tractor deblending of W1–W4, Gaia neighbours within 15–20 arcsec, galaxies within 12 arcsec, NVSS/FIRST radio, and image inspection.
- Controls: the D1 vetoes reject all seven Project Hephaistos candidates; D3 recovers the 3–5 µm excess of known disk stars (TW Hya, V4046 Sgr, BD+20 307, HD 23514); D2 flags known dipper young stars (AA Tau, RY Lup, RW Aur), which the young-star veto then removes.

## Caveats

- The two stars are oddities that a technosignature screen failed to explain away, not evidence for technology. Dust is the preferred reading for both: Dyson-sphere searches look for waste heat near 300 K, well below the ~940 K seen here, and both stars vary and have the colours expected of dust.
- Hestia-1: likely a dusty dipper or an extreme debris disk. Hestia-2: likely hot dust from recent collisions around an old star (fast, thick-disk-like motion); a background AGN within 1 arcsec is not excluded.
- Hestia-2 was first reported by Bulutoglulari on 2026-12-02; the new contribution here is its SPHEREx spectrum. Hestia-1 had no prior report found.
- Boyajian's star is not recovered by D2, so shallow rare dips are missed. VizieR and NED were unavailable on the check date.

## Status and reports

Candidate anomalies. Submitted to Skydex for review (not yet published there); public record in the dataset below.

## Links

- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (config `hestia_ir_excess`)
