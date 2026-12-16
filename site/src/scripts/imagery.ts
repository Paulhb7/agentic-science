/**
 * Client imagery. Original code, MIT.
 *  - Earth: dithered colour cells (pre-rendered at build time as JSON) drawn on a canvas, with a slow shimmer.
 *  - Classic glyphs: monospace glyphs sampled from a photo, coloured from it and brightened, drawn over the
 *    darkened photo; dense in bright areas, a sparse scatter of x . X in dark areas; slow reshuffle.
 */

const reduce = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

function whenVisible(el: Element, fn: (visible: boolean) => void) {
  new IntersectionObserver((es) => es.forEach((e) => fn(e.isIntersecting)), { rootMargin: '200px' }).observe(el);
}

// ------------------------------------------------------------------ Earth (dither)

interface Cells {
  cols: number;
  rows: number;
  palette: string[];
  cells: string;
}

export function initEarth() {
  const canvas = document.querySelector<HTMLCanvasElement>('canvas[data-earth]');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  fetch(canvas.dataset.earth!)
    .then((r) => r.json())
    .then((d: Cells) => {
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      let cell = 6;
      const lit: number[] = [];
      for (let k = 0; k < d.cells.length; k++) if (d.cells[k] !== '.') lit.push(k);
      const boost = new Float32Array(d.cells.length);
      const size = () => {
        const h = canvas.clientHeight || 600;
        cell = Math.max(3, Math.floor(h / d.rows));
        canvas.width = Math.round(d.cols * cell * dpr);
        canvas.height = Math.round(d.rows * cell * dpr);
        canvas.style.width = `${d.cols * cell}px`;
        draw();
      };
      const draw = () => {
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, d.cols * cell, d.rows * cell);
        const gap = cell >= 5 ? 1 : 0.6;
        for (const k of lit) {
          const i = k % d.cols;
          const j = (k / d.cols) | 0;
          ctx.globalAlpha = Math.min(1, 0.78 + boost[k]);
          ctx.fillStyle = boost[k] > 0.35 ? '#ffffff' : d.palette[Number(d.cells[k])];
          ctx.fillRect(i * cell, j * cell, cell - gap, cell - gap);
        }
        ctx.globalAlpha = 1;
      };
      size();
      window.addEventListener('resize', size);
      if (reduce()) return;
      let visible = true;
      whenVisible(canvas, (v) => (visible = v));
      let last = 0;
      const tick = (t: number) => {
        requestAnimationFrame(tick);
        if (!visible || document.hidden || t - last < 120) return;
        last = t;
        // shimmer: a few cells light up and decay; a slow sweep brightens a band across the disc
        for (let n = 0; n < 40; n++) boost[lit[(Math.random() * lit.length) | 0]] = 0.25 + Math.random() * 0.35;
        const band = ((t / 9000) % 1.4) - 0.2;
        for (const k of lit) {
          const y = ((k / d.cols) | 0) / d.rows;
          const b = Math.max(0, 0.18 - Math.abs(y - band)) * 1.2;
          boost[k] = Math.max(boost[k] * 0.82, b);
        }
        draw();
      };
      requestAnimationFrame(tick);
    })
    .catch(() => undefined);
}

// ------------------------------------------------------------------ Classic glyphs

const DENSE = '@#0S%8&';
const MID = 'XxsoS0';
const SPARSE = 'x.X.:x.';

interface Glyph {
  i: number;
  j: number;
  ch: string;
  color: string;
  tier: number;
}

function buildGlyphs(img: HTMLImageElement, cols: number, rows: number, seed: number, contain: boolean, box: HTMLElement): Glyph[] {
  const c = document.createElement('canvas');
  c.width = cols;
  c.height = rows;
  const x = c.getContext('2d', { willReadFrequently: true })!;
  // fit the photo into the grid exactly like the <img> (object-fit cover or contain);
  // cells are taller than wide, so compare aspect ratios in pixels, not cells
  const ir = img.naturalWidth / img.naturalHeight;
  const br = box.clientWidth / box.clientHeight;
  x.fillStyle = '#000';
  x.fillRect(0, 0, cols, rows);
  // region of the grid covered by the photo (letterbox bars excluded from the statistics)
  let r0 = 0;
  let r1 = rows;
  let c0 = 0;
  let c1 = cols;
  if (contain) {
    const w = ir > br ? cols : cols * (ir / br);
    const h = ir > br ? rows * (br / ir) : rows;
    x.drawImage(img, (cols - w) / 2, (rows - h) / 2, w, h);
    c0 = Math.ceil((cols - w) / 2);
    c1 = Math.floor((cols + w) / 2);
    r0 = Math.ceil((rows - h) / 2);
    r1 = Math.floor((rows + h) / 2);
  } else {
    let sw = img.naturalWidth;
    let sh = img.naturalHeight;
    if (ir > br) sw = sh * br;
    else sh = sw / br;
    x.drawImage(img, (img.naturalWidth - sw) / 2, (img.naturalHeight - sh) / 2, sw, sh, 0, 0, cols, rows);
  }
  const px = x.getImageData(0, 0, cols, rows).data;
  // light-background figures (plots, charts) are inverted so content, not paper, carries the glyphs
  const inside = (k: number) => {
    const i = k % cols;
    const j = (k / cols) | 0;
    return i >= c0 && i < c1 && j >= r0 && j < r1;
  };
  let mean = 0;
  let n = 0;
  for (let k = 0; k < cols * rows; k++)
    if (inside(k)) {
      mean += px[k * 4] + px[k * 4 + 1] + px[k * 4 + 2];
      n++;
    }
  mean /= Math.max(1, n) * 765;
  const inverted = mean > 0.55;
  box.classList.toggle('inverted', inverted);
  if (inverted) for (let k = 0; k < cols * rows; k++) if (inside(k)) for (let c = 0; c < 3; c++) px[k * 4 + c] = 255 - px[k * 4 + c];
  const darkFrame = !inverted && mean < 0.3;
  // levels: stretch luminance between the 3rd and 99.5th percentiles (dark astronomy frames)
  const lum = new Float32Array(cols * rows);
  for (let k = 0; k < lum.length; k++) lum[k] = (0.2126 * px[k * 4] + 0.7152 * px[k * 4 + 1] + 0.0722 * px[k * 4 + 2]) / 255;
  const sorted = Array.from(lum).filter((_, k) => inside(k)).sort((a, b) => a - b);
  // dark astronomy frames: put the sky background (median) at black so only sources carry dense glyphs
  const lo = sorted[Math.floor(sorted.length * (darkFrame ? 0.55 : 0.03))];
  const hi = Math.max(lo + 0.08, sorted[Math.floor(sorted.length * 0.995)]);
  let s = seed;
  const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const out: Glyph[] = [];
  for (let j = 0; j < rows; j++)
    for (let i = 0; i < cols; i++) {
      const k = j * cols + i;
      const v = Math.min(1, Math.max(0, (lum[k] - lo) / (hi - lo)));
      let tier = 0;
      if (v > 0.62) tier = 3;
      else if (v > 0.36) tier = 2;
      else if (rnd() < 0.1 + v * 0.55) tier = 1;
      if (!tier) continue;
      // colour sampled from the photo, stretched and brightened toward white
      const f = 1 / Math.max(0.12, hi);
      let r = px[k * 4] * f;
      let g = px[k * 4 + 1] * f;
      let b = px[k * 4 + 2] * f;
      const m = Math.max(r, g, b, 1);
      const lift = tier === 1 ? 210 / m : 245 / m;
      r = Math.min(255, r * lift * 0.75 + 255 * 0.25);
      g = Math.min(255, g * lift * 0.75 + 255 * 0.25);
      b = Math.min(255, b * lift * 0.75 + 255 * 0.25);
      const set = tier === 3 ? DENSE : tier === 2 ? MID : SPARSE;
      out.push({ i, j, tier, ch: set[(rnd() * set.length) | 0], color: `rgb(${r | 0},${g | 0},${b | 0})` });
    }
  return out;
}

function setupGlyph(box: HTMLElement) {
  const img = box.querySelector('img');
  const canvas = box.querySelector('canvas');
  if (!img || !canvas) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  let glyphs: Glyph[] = [];
  let cw = 9;
  let ch = 12;
  let hover = -1;
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const font = getComputedStyle(document.body).getPropertyValue('--mono') || 'monospace';
  const build = () => {
    const w = box.clientWidth;
    const h = box.clientHeight;
    if (!w || !h || !img.naturalWidth) return;
    cw = parseFloat(box.dataset.cell || getComputedStyle(box).getPropertyValue('--glyph-cell')) || 9;
    ch = Math.round(cw * 1.3);
    const cols = Math.max(4, Math.floor(w / cw));
    const rows = Math.max(3, Math.floor(h / ch));
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    glyphs = buildGlyphs(img, cols, rows, (img.src.length * 7919) >>> 0, box.classList.contains('contain'), box);
    draw(0);
  };
  const draw = (t: number) => {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.font = `${Math.round(cw * 1.18)}px ${font}`;
    ctx.textBaseline = 'top';
    for (const g of glyphs) {
      let a = g.tier === 1 ? 0.7 : 0.95;
      if (hover >= 0) {
        const d = Math.abs(g.i + g.j * 0.6 - hover);
        if (d < 6) a = 1;
      }
      ctx.globalAlpha = a;
      ctx.fillStyle = hover >= 0 && Math.abs(g.i + g.j * 0.6 - hover) < 2 ? '#fff' : g.color;
      ctx.fillText(g.ch, g.i * cw, g.j * ch);
    }
    ctx.globalAlpha = 1;
    void t;
  };
  const start = () => {
    build();
    if (reduce()) return;
    let visible = false;
    whenVisible(box, (v) => (visible = v));
    let last = 0;
    let hoverStart = 0;
    box.addEventListener('pointerenter', () => (hoverStart = performance.now()));
    box.addEventListener('pointerleave', () => (hoverStart = 0));
    const tick = (t: number) => {
      requestAnimationFrame(tick);
      if (!visible || document.hidden) return;
      if (hoverStart) {
        // shimmer: a bright diagonal sweep while hovered
        const span = (box.clientWidth / cw) * 1.6 + 12;
        hover = (((t - hoverStart) / 14) % span) - 6;
      } else hover = -1;
      if (t - last < (hoverStart ? 40 : 220)) return;
      last = t;
      // slow reshuffle of a few glyphs within their density tier
      for (let n = 0; n < Math.max(2, glyphs.length / 60); n++) {
        const g = glyphs[(Math.random() * glyphs.length) | 0];
        if (!g) break;
        const set = g.tier === 3 ? DENSE : g.tier === 2 ? MID : SPARSE;
        g.ch = set[(Math.random() * set.length) | 0];
      }
      draw(t);
    };
    requestAnimationFrame(tick);
  };
  if (img.complete && img.naturalWidth) start();
  else img.addEventListener('load', start, { once: true });
  let pending = 0;
  window.addEventListener('resize', () => {
    cancelAnimationFrame(pending);
    pending = requestAnimationFrame(build);
  });
}

export function initGlyphs() {
  document.querySelectorAll<HTMLElement>('[data-glyph]').forEach((box) => {
    let done = false;
    whenVisible(box, (v) => {
      if (v && !done) {
        done = true;
        setupGlyph(box);
      }
    });
  });
}
