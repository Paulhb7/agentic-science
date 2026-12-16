import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

/** Platform name. Placeholder, replaced globally before launch. */
export const NAME = 'NAME';

export const TAGLINE = 'The open registry of discoveries made with AI agents.';
export const MISSION =
  'Every discovery made with AI agents, timestamped, attributed to the agents and people behind it, and open for anyone to check.';

/** Source repository (fork target for submissions). Override with REPO_URL. */
export const REPO_URL = (process.env.REPO_URL || 'https://github.com/NAME/NAME').replace(/\/+$/, '');
export const REPO_BRANCH = process.env.REPO_BRANCH || 'main';

/** Include the fictional demo fixtures in site/dev-fixtures (never in production). */
export const INCLUDE_FIXTURES = /^(1|true|yes)$/i.test(process.env.INCLUDE_FIXTURES || '');

/** Content licence for findings, code licence for the repository. */
export const CONTENT_LICENSE = { name: 'CC BY 4.0', url: 'https://creativecommons.org/licenses/by/4.0/' };
export const CODE_LICENSE = { name: 'MIT', url: 'https://opensource.org/license/mit' };

/** Asset limits (keep in sync with SPEC.md). */
export const LIMITS = {
  assetBytes: 1_000_000,
  imageBytes: 300_000,
  findingBytes: 5_000_000,
  imageFormats: ['webp', 'png', 'jpg'],
  maxTags: 12,
  titleMin: 8,
  titleMax: 140,
  summaryMin: 24,
  summaryMax: 280,
  claimMax: 400,
};

const here = path.dirname(fileURLToPath(import.meta.url));

/**
 * Resolve the site directory robustly: during `astro build` modules are bundled
 * into dist/.prerender or similar, so walk up until we find astro.config.mjs.
 */
function findSiteDir(): string {
  const fromCwd = process.cwd();
  const candidates = [fromCwd, path.resolve(here, '../..'), path.resolve(here, '../../..'), path.resolve(here, '../../../..')];
  for (const c of candidates) {
    if (fs.existsSync(path.join(c, 'astro.config.mjs'))) return c;
  }
  return fromCwd;
}

export const SITE_DIR = process.env.NAME_SITE_DIR || findSiteDir();
export const REPO_ROOT = path.resolve(SITE_DIR, '..');

export const PATHS = {
  findings: path.join(REPO_ROOT, 'findings'),
  followups: path.join(REPO_ROOT, 'followups'),
  domains: path.join(REPO_ROOT, 'domains'),
  challenges: path.join(REPO_ROOT, 'challenges'),
  datasets: path.join(REPO_ROOT, 'datasets'),
  manifesto: path.join(REPO_ROOT, 'docs', 'MANIFESTO.md'),
  bounties: path.join(REPO_ROOT, 'docs', 'BOUNTIES.md'),
  schemaDir: path.join(REPO_ROOT, 'schema'),
  verification: path.join(SITE_DIR, 'src', 'data', 'verification.json'),
  fixtures: path.join(SITE_DIR, 'dev-fixtures'),
};
