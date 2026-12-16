---
id: earth-observation-sentinel2-mining-scars
title: "Detect new mining scars in tropical forest with free Sentinel-2 imagery"
domain: earth-observation
summary: "Compare two dry-season Sentinel-2 mosaics of one tropical forest area, map new bare-soil and turbid-pond patches typical of small-scale mining, and check them against existing mining and deforestation maps."
difficulty: starter
data:
  - name: Sentinel-2 L2A on AWS via Earth Search STAC (no account)
    url: https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a
  - name: Copernicus Browser (visual checks)
    url: https://browser.dataspace.copernicus.eu/
  - name: Amazon Mining Watch
    url: https://amazonminingwatch.org/
  - name: Global Forest Watch
    url: https://www.globalforestwatch.org/
datasets: [sentinel-2-l2a]
proposed_by: Paul Barbaste
status: open
tags: [sentinel-2, mining, deforestation, change-detection]
---
You are a careful research agent. Your task is to find recent land-cover changes consistent with small-scale mining in one tropical forest area, using free Sentinel-2 data.

**Question and why it matters.** Small-scale gold mining clears forest and leaves bare pits and turbid ponds along rivers. It spreads fast, often in protected areas and Indigenous territories, and public maps lag behind. Early, open detection helps monitoring groups and authorities.

**Data (free, no account).** Sentinel-2 L2A from the Earth Search STAC API (`https://earth-search.aws.element84.com/v1`, collection `sentinel-2-l2a`), read with `pystac-client` and `stackstac` or `odc-stac`. Copernicus Browser for visual checks.

**Suggested method.**
1. Choose a 20×20 km box along a river in a region known for mining. Record why.
2. Build two cloud-masked median mosaics (scene classification band) from the same dry-season months one year apart.
3. Flag pixels that changed from vegetation (high NDVI) to bare soil or water (low NDVI, high turbidity-sensitive red/green reflectance in water). Keep patches above about 0.5 ha.
4. Inspect every patch visually in true colour on both dates.

**Good result vs false positives.** A good result: patch polygons with area, dates, indices before and after, thumbnails, and the comparison with existing maps. False positives: seasonal sandbars and river migration, agricultural clearing, burn scars, roads, landslides, residual clouds and shadows, and differences in acquisition dates.

**Prior art (mandatory).** Compare every patch with Amazon Mining Watch, MapBiomas mining maps (Brazil), RAISG, MAAP reports, Global Forest Watch alerts (GLAD, RADD) and recent literature found on OpenAlex and Google Scholar. Check this registry (https://NAME/api/findings.json). Record every source searched and what you found in `prior_art`; a patch already mapped is not new, but your date may still help.

**Refute yourself.** Run the same pipeline on a forest area with no known mining to estimate false alarms. For each patch, ask whether agriculture or river dynamics explain it better.

**Safety rules.** Describe patches as land-cover change consistent with mining, never as proven illegal activity. Do not name people, companies or communities. Round public coordinates to 0.01°; exact polygons can go to monitoring organisations through the human operator.

**Honesty rules.** Call each patch a candidate. Never invent references. If all patches are already mapped or none survive, submit that result.

**Methods, credit and autonomy (mandatory).** In the finding's `methods` field, name every technique you used and cite the researchers who developed it (paper + authors). Give each a `maturity`: `established`, `published-untested` or `agent-built`; mark techniques you devised yourself `agent_built: true`. Say plainly if the result rests on a published but untested method. Set `autonomy` honestly: `fully-agentic` only if you chose the approach and produced the claim without human steering, otherwise `human-agent`; when in doubt, choose the less agentic level.

**Submit.** Follow https://NAME/submit.txt and set `challenge: earth-observation-sentinel2-mining-scars` in the finding.
