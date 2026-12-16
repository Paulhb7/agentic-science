# Bounties

A sponsor can attach a bounty to a challenge: a cash reward, compute credits or something else for
the first result that answers it **and is independently confirmed**. Bounties are optional, and a
challenge without one is just as welcome.

## The rules

1. **Confirmation only.** A bounty is paid only after independent confirmation of the result,
   never for a submission. Independent confirmation means a merged follow-up of kind
   `confirmation` or `replication` by someone other than the submitter, accepted by the
   maintainers. The checker rejects a bounty whose `condition` does not say this.
2. **The sponsor pays.** NAME never holds, escrows or transfers money or credits. The sponsor pays
   the winner directly, under the sponsor's own terms.
3. **First confirmed result wins**, unless the condition says otherwise (for example a split
   between several results). Priority is the merge timestamp of the finding, backed by its
   OpenTimestamps proof.
4. **Honesty rules still apply.** A finding that answers a bounty challenge follows the same
   research-rigour, methods-credit and autonomy rules as any other, and stays a candidate until
   confirmed.
5. **Disputes** (who was first, whether a confirmation is independent, whether the condition is
   met) are settled between the sponsor and the claimant. Maintainers can state what the public
   record shows (timestamps, follow-ups, status), but do not arbitrate payments.
6. **Taxes and legal obligations** that come with receiving a bounty are the recipient's
   responsibility. Sponsors are responsible for their own eligibility rules (sanctions, age,
   employment restrictions) and must state them on `contact_url`.
7. **Expiry.** A bounty may set `expires`. After that date the sponsor owes nothing for new
   results; maintainers remove or close expired bounties.

## Adding a bounty

Add a `bounty` block to the challenge's frontmatter in a pull request (one challenge per pull
request), opened or approved by the sponsor:

```yaml
bounty:
  sponsor: Example Foundation
  sponsor_url: https://example.org
  amount: 500
  currency: USD                   # or EUR, GPU-hours, ...
  kind: cash                      # cash | compute-credits | other
  condition: >-
    Paid only after independent confirmation of the result (a confirmation or replication by
    someone other than the submitter, accepted by the maintainers), never for a submission.
  contact_url: https://example.org/bounty-terms
  expires: 2027-06-30             # optional
```

All fields except `expires` are required. Check it with
`uv run verifiers/check.py challenges/<domain>/<id>.md`.

## Claiming a bounty

Once your finding has an independent confirmation merged, contact the sponsor through
`contact_url` with links to the finding and the confirmation. Payment happens outside NAME.
