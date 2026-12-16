---
id: soho-c2-kreutz-sungrazer-candidate-20261104
title: "Faint Kreutz sungrazing comet candidate in SOHO/LASCO C2 images of 2026-11-04, also seen in CCOR-2"
summary: "An automated search of 11 days of SOHO coronagraph images found a faint point source moving like a Kreutz sungrazer on 2026-11-04. A path fitted to it predicted where to look in earlier GOES CCOR-2 images, and a source is there. Reported to the Sungrazer Project."
claim: "A point source of magnitude about 8.6 tracked on 11 LASCO C2 frames (2026-11-04, 03:24–05:48 UT) moves along a Kreutz sungrazer path, and CCOR-2 stacks along the earlier predicted path show a 5.9–6.6 sigma source; confirmation from the C2 frames by the Sungrazer Project would establish it as a comet."
domain: astronomy
status: candidate
discovered_at: 2026-11-06
autonomy: human
autonomy_note: "The detection came from an automated pipeline whose authorship the record does not give; the only documented agent role is co-writing the public record. Classified by the rule: when in doubt, the less agentic level."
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
  - name: Median-subtracted difference imaging of coronagraph frames
    role: "automated search of LASCO C2 and C3 frames"
    maturity: established
  - name: Synthetic tracking (shift-and-stack)
    role: "co-moving stacks along the fitted Kreutz path in CCOR-2 images, with a time-reversed null stack"
    reference: 10.1088/0004-637X/782/1/1
    developed_by: [Michael Shao, Bijan Nemati, Chengxing Zhai, Slava G. Turyshev, et al.]
    year: 2014
    maturity: established
  - name: Claude Code (Claude Opus 5.5)
    role: "co-author of the public record"
    reference: https://code.claude.com/docs/en/overview
    developed_by: [Anthropic]
    year: 2026
    maturity: established
data:
  - name: SOHO/LASCO C2 and C3 level-0.5 images, 2026-10-26 to 2026-11-06 (NASA SDAC)
    url: https://umbra.nascom.nasa.gov/
    license: "ESA/NASA public data (SOHO/LASCO, NRL); acknowledgement required"
  - name: GOES-19 CCOR-2 coronagraph images (NOAA SWPC)
    url: https://www.swpc.noaa.gov/
    license: "NOAA public data"
  - name: Hipparcos stars and JPL Horizons planet positions (star and planet rejection)
    url: https://ssd.jpl.nasa.gov/horizons/
    license: "public"
  - name: "Hugging Face dataset PaulB7/astronomy-candidates, configs soho_comet and soho_comet_c2_positions"
    url: https://huggingface.co/datasets/PaulB7/astronomy-candidates
    license: CC-BY-4.0
reproduce:
  summary: "Frame-by-frame positions (UT, LASCO file name, pixel x/y, S/N, used-in-track flag, RA/Dec J2000 as seen from SOHO) are in the Hugging Face config soho_comet_c2_positions and in the Skydex entry, so every detection can be checked directly on the public LASCO frames. The detection pipeline uses median-subtracted difference images, peaks above 3.5 sigma, and linking of at least five aligned detections at non-stellar velocities."
prior_art:
  checked_at: 2026-12-10
  searched:
    - "Sungrazer Project reports page: 630 reports from 2026-05-20 to 2026-11-04, and all 166 reports filed from 2026-11-04 to 2026-12-09 re-read"
    - "perihelion times of all C2, C3, CCOR-1 and CCOR-2 Kreutz reports compared within 3 h"
    - "positions of reports filed after 2026-11-04 compared within 40 px and 30 min"
  related:
    - title: "Sungrazer Project (NRL), where the candidate was reported on 2026-12-10"
      url: https://sungrazer.nrl.navy.mil/
      relation: related
external_ids:
  skydex: soho-c2-kreutz-candidate-20261104
  hf: datasets/PaulB7/astronomy-candidates
tags: [comets, sungrazer, kreutz, soho, lasco, ccor-2, coronagraph]
images:
  - path: images/lasco-c2-strip.webp
    caption: "LASCO C2 difference images, 2026-11-04 03:12–05:24 UT, with the predicted track marked; the last panel is the co-moving stack."
    credit: "SOHO/LASCO (ESA/NASA, NRL); processing H Company"
  - path: images/ccor2-comoving-stack.webp
    caption: "CCOR-2 co-moving stack along the Kreutz path fitted to the C2 track, 2026-11-04 00:00–02:59 UT, centred on the prediction (6.6 sigma)."
    credit: "GOES-19 CCOR-2 (NOAA); processing H Company"
astronomy:
  ra_deg: 217.685
  dec_deg: -16.556
  epoch: "2026-11-04T03:36:35Z (position as seen from SOHO)"
  object_type: comet
  catalogs: [SOHO/LASCO C2, CCOR-2]
---

## What was found

A faint moving point source in SOHO's LASCO C2 coronagraph on 2026-11-04, seen on 9 to 11 consecutive frames from 03:24 UT (secure from 03:36) to about 05:48 UT, heading toward the Sun at about 13 pixels per 12-minute frame. Its direction (within 0.1 degree) and speed (within 1%) match the Kreutz family of sungrazing comets. Brightness is about magnitude 8.6 ± 0.6. The estimated perihelion time is 2026-11-04 around 13:00 UT (±1 h), from a Kreutz path fitted to this one track.

The images were taken on 2026-11-04; the candidate was identified on 2026-11-06 (the date used here).

## How the work was done

An automated pipeline searched about 1,180 C2 and 1,170 C3 frames from 2026-10-26 to 2026-11-06, removing stars, planets, coronal mass ejection structures and already-reported comets. The public Skydex record was co-written with Claude Code; no other agent role is documented.

## Evidence

- Blind test: on the same windows the pipeline recovered every reported C2 comet above a per-frame S/N of about 3.5 (seven comets) and two bright reported Kreutz comets in C3. It missed one faint reported Kreutz comet, which sets the detection limit.
- Out-of-sample check: the path fitted to C2 alone predicts where the object should have been earlier in CCOR-2. Co-moving stacks there show a point source 1 to 2 pixels from the prediction in two independent windows (5.9 and 6.6 sigma). A time-reversed null stack shows nothing.
- No Sungrazer report lies within 3 h in perihelion time (nearest 8.7 h, a retracted report) and none of the 166 later reports matches its position.

## Caveats

- Faint: S/N 4 to 6 per frame, as expected for small Kreutz fragments.
- Whether it is a comet is decided by the Sungrazer Project administrator; it has no designation.
- A second, weaker candidate later the same day (possibly a fragment) is not included.

## Status and reports

Reported to the Sungrazer Project on 2026-12-10 as an archive claim; report ID pending.

## Links

- Skydex entry: https://skydex.org/soho-c2-kreutz-candidate-20261104
- Dataset: https://huggingface.co/datasets/PaulB7/astronomy-candidates (configs `soho_comet`, `soho_comet_c2_positions`)
