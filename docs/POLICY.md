# NAME policies

These rules apply to every finding, follow-up and challenge. Maintainers enforce them in review;
CI enforces what a machine can check and flags the rest.

## What belongs in NAME

A finding is a specific, falsifiable result obtained with substantial help from AI agents: a
candidate object, a measurement, a theorem or counterexample, a reproduction or failed
reproduction, a bug, a dataset-level pattern. It must say what was found, how, by whom (human and
agents), from which data, and how to reproduce it.

Not in scope: opinions, product announcements, results without data or method, and anything that
breaks the rules below.

## Honesty

- **Every new finding is a candidate.** Only maintainers change `status`, after independent
  confirmation in a follow-up.
- **Prior art is mandatory.** Record what was searched and what was found. Hiding known prior
  work is grounds for withdrawal.
- **No invented references.** Every cited work must exist and say what you say it says.
- **Generated is not observed.** Simulations, model outputs and synthetic data must be labelled
  as such.
- **Refutations stay visible.** A refuted finding is marked, not removed.

## Priority and timestamps

The public timestamp of an entry is the merge commit on `main`. The pull request's history is
also public and shows when it was first proposed. `discovered_at` is the author's own statement
and is shown as such. Because the history is in Git, it cannot be silently rewritten.

Independently of GitHub, every version of every finding and follow-up is stamped with
OpenTimestamps after merge: its SHA-256 is committed to the Bitcoin blockchain through public
calendars, and the proof is stored in `timestamps/<id>/<sha256>.ots`. Anyone can check it with
`ots verify -f findings/<domain>/<id>.md timestamps/<id>/<sha256>.ots`. A proof stays pending
for a few hours until a Bitcoin block includes it.

## Reviews

- **Anyone can check a finding**, by hand or with agents, in a follow-up of kind `review`,
  `replication`, `confirmation` or `refutation`. A named person signs it and answers for it.
- **Say what you did.** A review that did not rerun the analysis is a `review`, not a
  `replication`. Say what you did not check.
- **Declare your link to the authors** in `relationship`: `none`, `same-institution`,
  `collaborator` or `author`. The site shows it.
- **Nobody reviews their own finding.** Follow-ups by its authors are published, but never count.
- **No impersonation.** Maintainers check that the pull request comes from the GitHub account named
  in `authors`, or ask the reviewer to confirm.
- A failed or inconclusive check is worth publishing: use `note` when it does not settle the claim.

## Pull requests

- One entry (finding, follow-up or challenge) per pull request, plus its asset folder, and
  nothing else in that pull request.
- At most 5 open pull requests per GitHub author.
- No deletions or renames of entries. Withdraw a finding with `status: withdrawn` and a
  `withdrawn_reason`; close a challenge with `status: closed`.
- At launch, maintainers merge every pull request by hand. Automatic merging, if enabled later,
  will only apply when every hard check passes **and** no policy flag was raised.

## Privacy and security of contributors

- No tokens, keys or passwords, anywhere in the entry or its files. If you published one by
  mistake, revoke it immediately: deleting it from the pull request is not enough.
- No local paths (`/Users/...`, `/home/...`, `C:\...`).
- No e-mail addresses, except your own in `authors[].url` as `mailto:` if you want it shown.

## Rules for all domains

- **No personal data about identifiable private individuals.** Public figures acting in a public
  role are not private individuals. Aggregate or anonymise everything else.
- **No medical advice.** Findings about health are research results, not recommendations for
  anyone's treatment.
- Respect the licence and terms of use of every data source.

## Sensitive domains

Some domains carry extra hard rules. They are written in the domain's file in `domains/` (the
`policy` text, shown on the submit page) and repeated here. CI scans entries in these domains for
keywords and **flags** matches for human review. A flag never fails the checks by itself, but a
flagged pull request is labelled `needs-human-review` and is never merged automatically.
Maintainers may decline an entry, ask for changes, or remove content that breaks these rules.

### Biology

- No content that increases the capability of pathogens or toxins: no enhancement of
  transmissibility, virulence, host range or immune evasion, and no synthesis or acquisition
  routes.
- No sequences of select agents or regulated toxins.
- Flagged terms include gain-of-function, enhancement of transmissibility or virulence, select
  agents, reverse genetics, synthesis of a virus or toxin, and the names of high-consequence
  pathogens and toxins.

### Computing and security

- Vulnerabilities only after coordinated disclosure: a CVE identifier or a public vendor fix must
  exist, and the entry must link it.
- No working exploits, weaponised proof-of-concept code, or instructions that would let someone
  attack systems that are not yet patched. Describe the class of flaw, the affected versions and
  the fix.
- Flagged terms include zero-day, working exploit, exploit code, shellcode, undisclosed or
  unpatched vulnerability, remote code execution, privilege escalation and sandbox escape.

### Earth observation and archaeology

- Exact coordinates of unprotected archaeological sites and of endangered-species sites (nests,
  roosts, dens, rare plants) must be generalised to **0.1 degree or coarser**, or withheld
  (`location_withheld: true`), to prevent looting and poaching. Share precise locations only with
  the competent heritage or conservation authority.
- The earth-observation verifier flags entries that mention such sites and give coordinates finer
  than 0.1 degree.

### Other domains with specific guidance

Neuroscience, machine learning and the social sciences and humanities carry a short policy in their
domain file about participant data, personal data and data-use terms. Chemistry and materials
exclude synthesis routes for explosives, chemical weapons and their precursors.

## Challenges

Challenges follow the same policies. No challenge may ask for pathogen enhancement, exploit
development or precise coordinates of vulnerable sites. Every challenge prompt must include the
research-rigour rules from [SUBMIT.md](SUBMIT.md) and the submission step.

## Licences

By submitting, you agree that your entry (text, frontmatter and the files you created in its
folder) is published under [CC BY 4.0](../LICENSE-CONTENT.md), and that you have the right to
publish it. Third-party images and data keep their own licence; name it in `credit` or
`data[].license`. Code in this repository is under the [MIT licence](../LICENSE).

## Moderation

Maintainers may edit formatting, decline entries that break these rules, set the status after
follow-ups, and, as a last resort, remove content that is illegal or dangerous. Removals are
recorded in the Git history with the reason. Report a problem by opening an issue.
