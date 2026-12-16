---
id: roman-day1-1083-tno-candidates-mpc
title: "Seven faint slow-moving outer Solar System candidates in Roman Day-1 data (Program 1083), sent to the MPC"
summary: "Two independent searches of NASA's first public Roman images, a 13.8 h ecliptic stare, found seven faint objects moving like distant Solar System bodies, absent from known-object lists and from a public release of the same data. All were sent to the MPC on 2026-12-10."
claim: "Seven moving point sources (AB about 24.5–27) in Roman WFI Program 1083 pass 1 (2026-09-30/10-01) move at 0.8–1.0″/h like outer Solar System bodies and match no known or published object; preliminary short-arc ranging favours TNO distances for six, while PBR166 (1.8 h arc) may be a TNO or a ~8 au Centaur. A second epoch would give orbits."
domain: astronomy
status: candidate
discovered_at: 2026-12-10
autonomy: human-agent
autonomy_note: "The record says AI agents found the objects with two searches; Paul Barbaste checked the pixels and prepared the MPC submissions."
authors:
  - name: Paul Barbaste
    github: Paulhb7
    url: https://paulbarbaste.com
agents:
  - name: AI search agents
    model: "not named in the public record"
    role: "tracklet linking and shift-and-stack searches of the public Roman data (record: 'found with AI agents')"
  - name: Claude Code
    model: Claude Opus 5.5
    provider: Anthropic
    role: "coordinator; co-author of the public submission records (commit trailers)"
methods:
  - name: Tracklet linking of per-exposure catalogues
    role: "linking 17.6 million detections, with time-shuffled null runs"
    maturity: established
  - name: Synthetic tracking (shift-and-stack)
    role: "image search along TNO-like velocities, with an inverted-velocity null grid and injected sources"
    reference: 10.1088/0004-637X/782/1/1
    developed_by: [Michael Shao, Bijan Nemati, Chengxing Zhai, Slava G. Turyshev, et al.]
    year: 2014
    maturity: established
  - name: Short-arc parallax ranging
    role: "preliminary Centaur versus TNO distance test from Roman's own motion"
    maturity: established
  - name: Claude Code (Claude Opus 5.5)
    role: "coordinator; co-author of the public record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: "Nancy Grace Roman Space Telescope public Day-1 data, Program 1083 pass 1: L2 images and per-exposure L4 catalogues (STScI, s3://stpubdata/roman/public/)"
    url: https://registry.opendata.aws/
    license: "NASA public data (MAST / AWS Open Data)"
  - name: Gaia DR3 (astrometric re-registration of each detector and exposure)
    url: https://gea.esac.esa.int/archive/
    license: CC-BY-SA-3.0-IGO
  - name: JPL Horizons (Roman position, target -211) and Small-Body Identification
    url: https://ssd.jpl.nasa.gov/
    license: "public"
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, configs tno_roman_mpc and tno_roman_mpc_astrometry"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "All 144 submitted positions (ADES, with Roman's geocentric position for each) and the per-object rates, magnitudes and preliminary two-branch distance ranging are in the Hugging Face configs tno_roman_mpc_astrometry and tno_roman_mpc. The search inputs are the public Program 1083 pass 1 images and catalogues (120 exposures x 18 detectors, 2026-09-30 16:20 to 2026-10-01 06:06 UTC, filters F146, F106, F158)."
prior_art:
  checked_at: 2026-12-10
  searched:
    - "JPL Small-Body Identification around the field, with the slow objects recomputed as seen from Roman (JPL Horizons)"
    - "MPC Isolated Tracklet File of 2026-12-10"
    - "public release of the same data: rpinho1/roman-1083-ecl-moving-objects (176 objects)"
    - "Skydex entries on Roman programmes 1083 and 1020"
  related:
    - title: "rpinho1/roman-1083-ecl-moving-objects: independent public release of 176 moving objects in the same stare, including 30 TNO candidates; none of these seven is among them"
      url: https://huggingface.co/datasets/rpinho1/roman-1083-ecl-moving-objects
      relation: related
    - title: "Skydex: 133 faint asteroid candidates in the same Roman ecliptic stare (faster movers)"
      url: https://skydex.org/roman-ecliptic-stare-asteroids
      relation: related
    - title: "2020 KO54, a lost TNO: PBR166 lies near its line of variation, but the identification is not unique"
      url: https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=2020%20KO54
      relation: related
external_ids:
  hf: datasets/PaulB7/astronomy-candidates
tags: [tno, centaur, roman, solar-system, mpc, shift-and-stack, moving-objects]
images:
  - path: images/pbr166-comoving-stack.webp
    caption: "PBR166: median of 24 Roman WFI F146 exposures shifted along its motion (S/N 148). 4.5 arcsec, detector frame, not rotated to north."
    credit: "NASA Roman Space Telescope public Day-1 data; stack H Company"
astronomy:
  ra_deg: 303.41366988
  dec_deg: -19.9764428
  epoch: "2026-09-30T16:28:06Z (first PBR166 position, as seen from Roman at L2)"
  object_type: trans-neptunian-object
  catalogs: [Roman Day-1 Program 1083]
---

## What was found

In the first public data of the Nancy Grace Roman Space Telescope, a 13.8-hour stare at the ecliptic (Program 1083, pass 1), seven faint point sources drift at 0.8 to 1.0 arcsec per hour, in the same direction as the known and published distant objects in this field, far from the main-belt asteroids (7 to 30 arcsec per hour here).

| trkSub | Positions sent | Arc (h) | AB mag | Preliminary distance (au), allowed range |
|---|---|---|---|---|
| PBR166 | 12 | 1.8 | 24.6 | undetermined (Centaur ~8 or TNO ~43) |
| PBR281 | 27 | 12.3 | 26.4 | 30–94 |
| PBR352 | 26 | 9.5 | 26.1 | 26–96 |
| PBR500 | 37 | 13.0 | 26.3 | 38–82 |
| PBR603 | 13 | 13.3 | 26.6 | 28–94 |
| PBR327 | 13 | 13.3 | 26.7 | 28–96 |
| PBR312 | 16 | 13.3 | 26.9 | 32–74 |

## How the agents were used

The record states the objects were found with AI agents. Two independent searches ran on the same data. Tracklet linking of the per-exposure catalogues (17.6 million detections) gave 161 real tracks against 0 to 1 in time-shuffled null runs, and recovered 99 of the 128 uncatalogued objects of the public release blind. A shift-and-stack search of the images along TNO-like velocities, with an inverted-velocity null grid and 450 injected sources, recovered 25 of the 30 published TNO candidates. Paul Barbaste checked the pixels and prepared the MPC submissions.

## Evidence

- PBR166 is a point source in all 24 F146 exposures (stack S/N 148). PBR281, PBR352 and PBR500 are detected by both methods (shift-and-stack S/N 22 to 28). The three fainter objects (PBR603, PBR327, PBR312) are each found by both methods and detected in all three filters and in both halves of the night.
- Astrometry is re-registered to Gaia DR3 per detector and exposure (median rms about 8 mas); linear-motion residuals are 0.002 to 0.023 arcsec.
- No known object with a well-determined orbit lies within 107 arcsec, no MPC isolated tracklet is nearby, and none is in the public release of 176 objects.

## Caveats

- At this solar elongation (about 115 degrees) a Centaur at about 8 au and a TNO at 35–45 au can show the same sky rate. Roman's own motion over the night gives a small parallax; a preliminary fit rejects the 8 au branch for six objects (delta chi-square 61 to 329). This ranging is preliminary. PBR166's arc is too short to decide.
- One night of data: no orbits, no sizes. PBR166 might be the lost TNO 2020 KO54; the MPC will decide.
- The MPC has no band code for Roman filters; magnitudes are given in the ADES remarks.

## Status and reports

Submitted to the Minor Planet Center on 2026-12-10, station 289 (Roman), in two batches (08:53 and 09:22 UTC). A Skydex entry is under review and not yet published; the public record for now is the dataset below.

## Links

- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (configs `tno_roman_mpc`, `tno_roman_mpc_astrometry`)
