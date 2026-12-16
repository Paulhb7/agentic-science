# Deployment

Everything that publishes is off by default and runs only from `main`. Pull requests never get
write access or secrets.

| workflow | trigger | what it does | switch |
|---|---|---|---|
| `validate.yml` + `pr-comment.yml` | pull request | checks entries and posts one summary comment | always on |
| `timestamps.yml` | push to `main`, daily, manual | stamps findings with OpenTimestamps and commits proofs to `timestamps/` | always on (only workflow with `contents: write`) |
| `site.yml` | push to `main`, after Timestamps, manual | builds `verification.json`, `timestamps.json` and the Astro site | deploy needs `PAGES_DEPLOY` |
| `hf-mirror.yml` | after a successful Site build of `main` | uploads the data exports to Hugging Face | needs `HF_MIRROR` |

## GitHub Pages

1. Settings > Pages > Source: GitHub Actions.
2. Settings > Secrets and variables > Actions > Variables: set `PAGES_DEPLOY` to `true`.

## Hugging Face dataset mirror

`hf-mirror.yml` copies the site build's data exports (`site/dist/api/*.parquet` and
`site/dist/api/registry.sqlite`) to a Hugging Face dataset, under `data/`, with a generated
dataset card (`README.md`, CC BY 4.0, link back to the repository and commit). Git remains the
source of truth; the dataset is a read-only mirror, overwritten on every build.

To enable it:

1. Create the dataset repository on Hugging Face, for example `NAME/findings`.
2. Create a Hugging Face access token with write access to that repository only (a fine-grained
   token).
3. In GitHub, Settings > Secrets and variables > Actions:
   - secret `HF_TOKEN`: the token;
   - variable `HF_DATASET`: the repository id, for example `NAME/findings`;
   - variable `HF_MIRROR`: `true`.

The workflow has `contents: read` only, never runs for pull requests, checks out no code, and
reads only the artifact of the `main` Site run. The token is passed through an environment
variable and never printed. If a build has no exports, the workflow does nothing. To stop the
mirror, set `HF_MIRROR` to anything else or delete it.
