// Prepare the public-domain source photos used by the site's dithered visuals.
// Usage: node scripts/prepare-visuals.mjs <dir-with-downloaded-originals>
// Originals come from https://images.nasa.gov (see public/CREDITS.md); outputs go to src/visuals/.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const src = process.argv[2];
if (!src) throw new Error('usage: node scripts/prepare-visuals.mjs <dir>');
const out = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../src/visuals');
const jobs = [
  // Artemis II crescent Earth: crop the Earth and black out the lunar limb in the corner.
  {
    from: 'art002e009286.jpg', to: 'earth.webp',
    run: (s) => s.extract({ left: 1150, top: 240, width: 420, height: 670 }).composite([{
      input: Buffer.from('<svg width="420" height="670"><polygon points="0,470 100,670 0,670" fill="#000"/></svg>'),
    }]),
  },
  { from: 'PIA13901.jpg', to: 'astronomy.webp', run: (s) => s.resize(480, 480) },
  { from: 'GSFC_20171208_Archive_e002160.jpg', to: 'earth-observation.webp', run: (s) => s.extract({ left: 300, top: 600, width: 1200, height: 1200 }).resize(480, 480) },
  { from: 'iss053e002408.jpg', to: 'climate-environment.webp', run: (s) => s.extract({ left: 0, top: 0, width: 851, height: 600 }).resize(480, 338) },
  { from: 'GSFC_20171208_Archive_e000759.jpg', to: 'physics.webp', run: (s) => s.resize(480, 461) },
  { from: 'GSFC_20171208_Archive_e001593.jpg', to: 'social-sciences-humanities.webp', run: (s) => s.extract({ left: 200, top: 40, width: 240, height: 280 }).resize(360, 420) },
];
for (const j of jobs) {
  await j.run(sharp(path.join(src, j.from))).webp({ quality: 88 }).toFile(path.join(out, j.to));
  console.log(j.to);
}
