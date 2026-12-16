/** Small client-side behaviour: theme, copy buttons, header search, list filters. No framework. */

const BASE = import.meta.env.BASE_URL.endsWith('/') ? import.meta.env.BASE_URL : import.meta.env.BASE_URL + '/';

import { initEarth, initGlyphs } from './imagery';

const reduceMotion = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Types the second hero line once, then leaves a blinking cursor. */
function initTyping() {
  const el = document.querySelector<HTMLElement>('[data-type]');
  if (!el || reduceMotion()) return;
  const text = el.dataset.type || el.textContent || '';
  el.textContent = '';
  let i = 0;
  const step = () => {
    el.textContent = text.slice(0, ++i);
    if (i < text.length) window.setTimeout(step, 55 + Math.random() * 60);
  };
  window.setTimeout(step, 450);
}

/** Output / original toggles for ASCII renderings of finding images. */
function initToggles() {
  document.querySelectorAll<HTMLElement>('[data-toggle-root]').forEach((root) => {
    root.querySelectorAll<HTMLButtonElement>('[data-view]').forEach((b) =>
      b.addEventListener('click', () => {
        const v = b.dataset.view!;
        root.dataset.show = v;
        root.querySelectorAll<HTMLButtonElement>('[data-view]').forEach((o) => {
          o.setAttribute('aria-pressed', String(o === b));
          o.classList.toggle('on', o === b);
        });
      }),
    );
  });
}

async function writeClipboard(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    ta.remove();
    return ok;
  }
}

function initCopy() {
  document.addEventListener('click', async (e) => {
    const btn = (e.target as HTMLElement).closest<HTMLButtonElement>('[data-copy]');
    if (!btn) return;
    const src = document.querySelector(btn.dataset.copy!);
    if (!src) return;
    const text = src instanceof HTMLTextAreaElement || src instanceof HTMLInputElement ? src.value : (src.textContent ?? '');
    const ok = await writeClipboard(text.trim() + '\n');
    const span = btn.querySelector('span');
    if (span) span.textContent = ok ? btn.dataset.done || 'Copied' : 'Press Ctrl+C';
    btn.dataset.copied = String(ok);
    window.setTimeout(() => {
      if (span) span.textContent = btn.dataset.label || 'Copy';
      delete btn.dataset.copied;
    }, 2200);
  });
}

// ------------------------------------------------------------------ search

interface Entry {
  kind: 'finding' | 'challenge';
  id: string;
  title: string;
  url: string;
  meta: string;
  hay: string;
}

let index: Entry[] | undefined;
let loading: Promise<Entry[]> | undefined;

function loadIndex(): Promise<Entry[]> {
  if (index) return Promise.resolve(index);
  loading ??= Promise.all([
    fetch(BASE + 'api/findings.json').then((r) => r.json()),
    fetch(BASE + 'api/challenges.json')
      .then((r) => r.json())
      .catch(() => ({ challenges: [] })),
  ]).then(([f, c]) => {
    const out: Entry[] = [];
    for (const x of f.findings ?? []) {
      const agents = (x.agents ?? []).map((a: { name: string; model: string }) => `${a.name} ${a.model}`).join(' ');
      out.push({
        kind: 'finding',
        id: x.id,
        title: x.title,
        url: x.url,
        meta: `${x.domain_name ?? x.domain} · ${x.disputed ? 'disputed' : x.status}`,
        hay: [x.id, x.title, x.claim, x.summary, x.domain, x.field, agents, ...(x.tags ?? []), ...(x.authors ?? []).map((a: { name: string }) => a.name)]
          .join(' ')
          .toLowerCase(),
      });
    }
    for (const x of c.challenges ?? []) {
      out.push({
        kind: 'challenge',
        id: x.id,
        title: x.title,
        url: x.url,
        meta: `challenge · ${x.domain_name ?? x.domain} · ${x.difficulty}`,
        hay: [x.id, x.title, x.summary, x.domain].join(' ').toLowerCase(),
      });
    }
    index = out;
    return out;
  });
  return loading;
}

const escapeHtml = (s: string) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

function highlight(text: string, terms: string[]) {
  let out = escapeHtml(text);
  for (const t of terms) {
    if (t.length < 2) continue;
    out = out.replace(new RegExp(`(${t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'ig'), '<mark>$1</mark>');
  }
  return out;
}

function initSearch() {
  const box = document.querySelector<HTMLDivElement>('.search');
  const input = document.querySelector<HTMLInputElement>('#q');
  const panel = document.querySelector<HTMLDivElement>('#search-results');
  if (!box || !input || !panel) return;
  let sel = -1;

  const close = () => {
    panel.classList.remove('open');
    input.setAttribute('aria-expanded', 'false');
    sel = -1;
  };
  const render = async () => {
    const q = input.value.trim().toLowerCase();
    if (!q) {
      close();
      return;
    }
    const terms = q.split(/\s+/).filter(Boolean);
    let items: Entry[] = [];
    try {
      items = (await loadIndex()).filter((e) => terms.every((t) => e.hay.includes(t))).slice(0, 12);
    } catch {
      panel.innerHTML = '<div class="empty-r">Search is unavailable offline.</div>';
    }
    if (input.value.trim().toLowerCase() !== q) return;
    panel.innerHTML = items.length
      ? items
          .map(
            (e, i) =>
              `<a href="${escapeHtml(e.url)}" role="option" id="sr-${i}"><div class="t">${highlight(e.title, terms)}</div><div class="m">${escapeHtml(e.meta)}</div></a>`,
          )
          .join('')
      : `<div class="empty-r">No match for “${escapeHtml(q)}”. <a href="${BASE}submit/">Submit it</a>.</div>`;
    panel.classList.add('open');
    input.setAttribute('aria-expanded', 'true');
    sel = -1;
  };

  const toggle = box.querySelector<HTMLButtonElement>('.search-toggle');
  toggle?.addEventListener('click', () => {
    if (box.classList.contains('active') && !input.value) {
      box.classList.remove('active');
      close();
    } else {
      box.classList.add('active');
      input.focus();
    }
  });
  input.addEventListener('focus', () => {
    box.classList.add('active');
    void loadIndex().catch(() => undefined);
    if (input.value.trim()) void render();
  });
  input.addEventListener('input', () => void render());
  input.addEventListener('blur', () =>
    window.setTimeout(() => {
      if (!box.contains(document.activeElement) && !panel.matches(':hover')) {
        close();
        if (!input.value) box.classList.remove('active');
      }
    }, 150),
  );
  input.addEventListener('keydown', (e) => {
    const links = [...panel.querySelectorAll<HTMLAnchorElement>('a[role=option]')];
    if (e.key === 'Escape') {
      input.value = '';
      close();
      input.blur();
    } else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!links.length) return;
      e.preventDefault();
      sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length;
      links.forEach((l, i) => l.setAttribute('aria-selected', String(i === sel)));
      links[sel].scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') {
      const target = links[sel] ?? links[0];
      if (target) {
        e.preventDefault();
        location.href = target.href;
      }
    }
  });
  document.addEventListener('keydown', (e) => {
    const t = e.target as HTMLElement;
    if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(t.tagName) && !t.isContentEditable) {
      e.preventDefault();
      box.classList.add('active');
      input.focus();
    }
  });
}

// ------------------------------------------------------------------ filters

/**
 * A `[data-filter-root]` contains controls and items:
 *  - `<input data-filter-text>`: free text matched against item `data-search`
 *  - `<select data-filter="key">` or buttons `[data-filter="key"][data-value]`: exact match on item `data-key`
 *  - items: `[data-item]` (or children of `[data-items]`)
 *  - `[data-filter-count]`, `[data-filter-empty]`
 */
function initFilters() {
  document.querySelectorAll<HTMLElement>('[data-filter-root]').forEach((root) => {
    const items = [...root.querySelectorAll<HTMLElement>('[data-items] > *')];
    const text = root.querySelector<HTMLInputElement>('[data-filter-text]');
    const count = root.querySelector<HTMLElement>('[data-filter-count]');
    const empty = root.querySelector<HTMLElement>('[data-filter-empty]');
    const state: Record<string, string> = {};
    const limit = Number(root.dataset.limit || 0);

    const apply = () => {
      const terms = (text?.value ?? '').trim().toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      const filtered = terms.length > 0 || Object.values(state).some(Boolean);
      for (const el of items) {
        const ok =
          Object.entries(state).every(([k, v]) => !v || el.dataset[k] === v) &&
          terms.every((t) => (el.dataset.search ?? '').includes(t));
        const visible = ok && (filtered || !limit || shown < limit);
        el.hidden = !visible;
        if (visible) shown++;
      }
      if (count) count.textContent = String(shown);
      if (empty) empty.hidden = shown > 0;
    };

    root.querySelectorAll<HTMLSelectElement>('select[data-filter]').forEach((s) =>
      s.addEventListener('change', () => {
        state[s.dataset.filter!] = s.value;
        apply();
      }),
    );
    root.querySelectorAll<HTMLButtonElement>('button[data-filter]').forEach((b) =>
      b.addEventListener('click', () => {
        const key = b.dataset.filter!;
        state[key] = b.dataset.value ?? '';
        root
          .querySelectorAll<HTMLButtonElement>(`button[data-filter="${key}"]`)
          .forEach((o) => o.setAttribute('aria-pressed', String(o === b)));
        apply();
      }),
    );
    text?.addEventListener('input', apply);
    apply();
  });
}

export function initSite() {
  initEarth();
  initGlyphs();
  initTyping();
  initToggles();
  initCopy();
  initSearch();
  initFilters();
}
