---
id: hermes-edge-on-galaxy-behind-star
title: "Hermes: candidate edge-on spiral galaxy behind a foreground star at FASHI J050141.87+500741.8"
summary: "An edge-on spiral about 1.5 arcmin long, seen through the Milky Way and half hidden by a 12.6 mag star, at a FAST hydrogen source with no catalogued galaxy. An unclassified 2017 transient lies on its disk. Found by eye; it seeded the agent galaxy search."
claim: "An edge-on spiral galaxy about 1.5′ long lies 23″ from the FASHI DR2 H I source J050141.87+500741.8 (cz 5,924 km/s), behind the G = 12.6 star Gaia DR3 256579422121181312, with no galaxy-type catalog entry found on 2026-11-04/05; an optical redshift near 5,900 km/s would confirm that it is the H I source."
domain: astronomy
status: candidate
discovered_at: 2026-10-27
autonomy: human
autonomy_note: "Paul Barbaste found the galaxy by eye while inspecting a FASHI source; Claude Code helped write the public record."
authors:
  - name: Paul Barbaste
    github: Paulhb7
    url: https://paulbarbaste.com
agents:
  - name: Claude Code
    model: Claude Opus 5.5
    provider: Anthropic
    role: "coordinator; co-author of the public Skydex record (commit trailer). The detection itself was made by eye."
methods:
  - name: Scaled control-star subtraction
    role: "shows that the disk survives removal of the foreground star"
    implementation: https://doi.org/10.5281/zenodo.24031982
    maturity: established
  - name: Claude Code (Claude Opus 5.5)
    role: "co-author of the public record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: FASHI DR2 (Zhang et al. 2026), H I source J050141.87+500741.8
    url: https://arxiv.org/abs/2606.31539
    license: "FASHI team data; values used unchanged and credited"
  - name: Pan-STARRS1 DR2, DSS2, 2MASS, UKIDSS GPS, WISE/unWISE, GALEX images
    url: https://doi.org/10.5281/zenodo.24031982
    license: "public archive data; each survey's acknowledgement applies"
  - name: NVSS (1.4 GHz) and LoTSS-DR3 (144 MHz) radio data
    url: https://doi.org/10.5281/zenodo.24031982
    license: "public archive data; acknowledgement required"
  - name: Gaia DR3 (foreground star) and Gaia Science Alerts (Gaia17bwp)
    url: https://gea.esac.esa.int/archive/
    license: CC-BY-SA-3.0-IGO
  - name: "Zenodo deposit: FITS cutouts of the field and a control star, raw catalog and transient query answers, scripts"
    url: https://doi.org/10.5281/zenodo.24031982
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, config hermes"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "The Zenodo deposit (doi:10.5281/zenodo.24031982) holds the cutouts of the field and of a matched control star, every raw catalog and transient query answer, and the query and figure scripts. The Skydex entry attaches a short script that recomputes the derived numbers (physical size, star distance, transient absolute magnitude, radio spectral index, star-formation rate)."
  command: "python3 c05_numbers.py  # from the Skydex entry's code folder"
prior_art:
  checked_at: 2026-11-07
  searched:
    - "NED cones of 2, 3 and 5 arcmin"
    - "SIMBAD (CfA mirror)"
    - "HyperLEDA cones and a ±30 arcmin SQL box"
    - "VizieR per table with a control cone for every empty answer (2026-11-05), and all-catalogue cones at CDS (2026-10-26/27)"
    - "Gaia DR3, Transient Name Server, NASA ADS full text"
  related:
    - title: "AT 2017fuj / Gaia17bwp: Gaia Alerts transient reported as apparently hostless, never classified"
      url: https://www.wis-tns.org/object/2017fuj
      relation: related
    - title: "Nearby FASHI galaxies matched to optical images (arXiv:2604.09082), within about 50 million light-years; Hermes is about five times farther"
      url: https://arxiv.org/abs/2604.09082
      relation: related
external_ids:
  doi: 10.5281/zenodo.24031982
  skydex: hermes-fashi-j050141
  hf: datasets/PaulB7/astronomy-candidates
tags: [galaxies, zone-of-avoidance, hi-21cm, fashi, edge-on-spiral, transient-host, at-2017fuj]
images:
  - path: images/hermes-four-wavelengths.webp
    caption: "The same 2.4 arcmin patch in ultraviolet (GALEX: only the foreground star), visible (Pan-STARRS1), near-infrared (UKIDSS GPS) and 144 MHz radio (LoTSS-DR3). The disk appears behind the star in the last three."
    credit: "GALEX (NASA), Pan-STARRS1 (STScI / MAST), UKIDSS GPS (UKIRT / WFCAM), LOFAR LoTSS-DR3; composition H Company"
astronomy:
  ra_deg: 75.434003
  dec_deg: 50.129957
  object_type: galaxy
  catalogs: [FASHI DR2, Gaia DR3, TNS]
---

## What was found

While inspecting a FASHI hydrogen source that had no galaxy attached, Paul Barbaste noticed that one star in a crowded Milky Way field sat on a thin, faint streak. The streak is a candidate spiral galaxy seen edge-on, about 1.5 arcmin long and oriented north-south, partly behind a G = 12.6 star of our own Galaxy about 360 pc away. It lies 22.8 arcsec from the FASHI DR2 centroid (cz = 5,923.8 km/s, W50 = 382 km/s). It was nicknamed Hermes.

This entry is included because it is the hand-made template that the 465-galaxy agent search then scaled (see `fashi-zoa-465-galaxy-candidates`). The detection was not made by an agent.

## Evidence

- The disk is visible in Pan-STARRS1 g, i, z and y, in the DSS2 photographic plates (no diffraction spikes), 2MASS Ks, UKIDSS GPS K and unWISE W1. It is absent in GALEX ultraviolet, as expected behind dust (E(B-V) about 0.6 to 0.7).
- Two control stars of similar brightness and colour show no comparable structure, and the disk survives subtraction of a scaled control star.
- The H I line width suits a large edge-on spiral. The only other galaxy with a redshift within 5 arcmin is at z = 0.067, too far to be the source.
- Radio: an NVSS source (4.0 mJy) and an extended LoTSS-DR3 source (14.3 mJy) lie within 7 arcsec of the centre.
- The transient AT 2017fuj (Gaia17bwp), reported in 2017 as apparently hostless and never classified, lies on the disk 13 arcsec north of the centre. If Hermes is its host, its peak absolute magnitude would be about -18.9, in the range of a type Ia supernova.

## Caveats

- There is no optical spectrum yet; only the position and the H I line width tie the galaxy to the hydrogen.
- An all-catalogue VizieR search could not be redone after 2026-10-27, so tables published since then are unchecked.
- A Galactic nova cannot be excluded for AT 2017fuj with three Gaia epochs.

## Status and reports

Candidate. Data public on Zenodo; a short research note was submitted and is pending.

## Links

- Skydex entry: https://skydex.org/hermes-fashi-j050141
- Zenodo: https://doi.org/10.5281/zenodo.24031982
- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (config `hermes`)
- Write-up: https://hcompany.ai/blog/a-thousand-pairs-of-eyes
