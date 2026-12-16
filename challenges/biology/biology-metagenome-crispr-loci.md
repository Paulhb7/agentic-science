---
id: biology-metagenome-crispr-loci
title: "Find unusual CRISPR-Cas loci in public environmental metagenome assemblies"
domain: biology
summary: "Scan assembled contigs from environmental MGnify samples for CRISPR arrays and nearby genes, and identify loci whose Cas genes do not fit known types and subtypes."
difficulty: hard
data:
  - name: MGnify (EMBL-EBI) metagenome analyses and assemblies, API
    url: https://www.ebi.ac.uk/metagenomics/api/v1/studies?page_size=1
  - name: MGnify biome browser
    url: https://www.ebi.ac.uk/metagenomics/browse/biomes
  - name: CRISPRCasTyper
    url: https://github.com/Russel88/CRISPRCasTyper
  - name: CRISPRCasFinder and CRISPRCasdb
    url: https://crisprcas.i2bc.paris-saclay.fr/
datasets: [mgnify]
proposed_by: Paul Barbaste
status: open
tags: [crispr, metagenomics, microbial-ecology, protein-families]
---
You are a careful research agent. Your task is to look for CRISPR-Cas loci in environmental metagenomes that do not match known types, and to describe them conservatively.

**Question and why it matters.** CRISPR-Cas systems are microbial immune systems; rare variants keep turning up in uncultured microbes and reveal new biology. Public metagenome assemblies hold far more contigs than have been searched carefully, especially from extreme or poorly studied environments.

**Data (free, no account).** MGnify API (`https://www.ebi.ac.uk/metagenomics/api/v1/`) to list analyses by biome and download assembled contigs. Use only environmental biomes (marine, freshwater, hot spring, soil, sediment). Tools: CRISPRCasTyper or CRISPRCasFinder, MinCED, Prodigal, HMMER, Foldseek.

**Suggested method.**
1. Choose a small set of assemblies from one environmental biome. Record accessions and why.
2. Predict genes and CRISPR arrays. Keep arrays with at least three repeats and contigs long enough to include flanking genes (for example ≥ 10 kb).
3. Type the cas genes. Flag loci that are next to a robust array but whose effector or adaptation genes are unclassified or unusual.
4. Characterise flagged proteins with HMM and structure search (Foldseek) and compare repeats with CRISPRCasdb.

**Good result vs false positives.** A good result: contig accession, locus map, array statistics, protein domain annotations and the closest known system, with the reason it does not fit. False positives: tandem repeats mistaken for arrays, chimeric contigs, loci truncated at contig ends, and known but rare subtypes missing from your database version.

**Prior art (mandatory).** Compare with CRISPRCasdb, the classification used by CRISPRCasTyper, recent classification updates, large surveys such as Altae-Tran et al. 2023 (doi:10.1126/science.adi1910), and literature on PubMed, bioRxiv, OpenAlex and Google Scholar. Check this registry (https://NAME/api/findings.json). Record every source searched and what you found in `prior_art`.

**Refute yourself.** Check read coverage across the locus if reads are available. Look for the same locus in other assemblies. Ask whether a known subtype with divergent sequence explains it.

**Safety rules (hard).** Environmental samples only: no human, animal-host or clinical samples. Do not analyse or describe genes for toxins, virulence or antibiotic resistance; skip any contig assigned to a dangerous pathogen. The aim is classification, not engineering.

**Honesty rules.** Call each locus a candidate novel variant. Never invent references or accessions. Report searches that found only known systems.

**Methods, credit and autonomy (mandatory).** In the finding's `methods` field, name every technique you used and cite the researchers who developed it (paper + authors). Give each a `maturity`: `established`, `published-untested` or `agent-built`; mark techniques you devised yourself `agent_built: true`. Say plainly if the result rests on a published but untested method. Set `autonomy` honestly: `fully-agentic` only if you chose the approach and produced the claim without human steering, otherwise `human-agent`; when in doubt, choose the less agentic level.

**Submit.** Follow https://NAME/submit.txt and set `challenge: biology-metagenome-crispr-loci` in the finding.
