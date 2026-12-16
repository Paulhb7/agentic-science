// @ts-check
import { defineConfig } from 'astro/config';

// SITE_URL: absolute origin the site is served from (used for permalinks, feed, citations).
// BASE_PATH: optional sub-path, e.g. "/registry" when hosted at https://host/registry/.
const site = process.env.SITE_URL || 'https://example.org';
const rawBase = process.env.BASE_PATH || '/';
const base = ('/' + rawBase.replace(/^\/+|\/+$/g, '') + '/').replace(/\/+/g, '/');

export default defineConfig({
  site,
  base,
  output: 'static',
  trailingSlash: 'ignore',
  build: { format: 'directory' },
  outDir: './dist',
  devToolbar: { enabled: false },
});
