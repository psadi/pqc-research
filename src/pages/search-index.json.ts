import { readFileSync } from 'node:fs';

export const prerender = true;

interface Item {
  page: string;
  title: string;
  url: string;
  excerpt: string;
}

const BASE = '/pqs-research';

function slugifyFactory() {
  const seen = new Map<string, number>();
  return (text: string) => {
    const base = text.toLowerCase().trim().replace(/[*_`~]/g, '').replace(/[^\w\s-]/g, '').replace(/\s+/g, '-');
    const n = seen.get(base) ?? 0;
    seen.set(base, n + 1);
    return n === 0 ? base : `${base}-${n}`;
  };
}

function clean(text: string): string {
  return text
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/<[^>]+>/g, ' ')
    .replace(/[*_`~#>]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

function indexFile(page: string, route: string, relPath: string, fallbackTitle: string): Item[] {
  let raw = '';
  // The bundled endpoint's import.meta.url does not point at src/pages, so
  // resolve candidate paths from the project root (cwd during build) first.
  const base = relPath.split('/').pop() ?? relPath;
  const candidates = [
    `${process.cwd()}/src/pages/${base}`,
    `${process.cwd()}/${base}`,
    `${process.cwd()}/${relPath.replace(/^\.\.\/\.\.\//, '').replace(/^\.\//, '')}`,
  ];
  try {
    raw = readFileSync(new URL(relPath, import.meta.url), 'utf-8');
  } catch {
    const found = candidates.find((c) => {
      try { readFileSync(c, 'utf-8'); return true; } catch { return false; }
    });
    if (!found) return [{ page, title: fallbackTitle, url: `${BASE}${route}`, excerpt: '' }];
    raw = readFileSync(found, 'utf-8');
  }
  const lines = raw.split('\n');
  const slugify = slugifyFactory();
  const items: Item[] = [];
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^(#{1,3})\s+(.+?)\s*$/);
    if (!m) continue;
    const depth = m[1].length;
    const title = clean(m[2]);
    const slug = slugify(clean(m[2]));
    if (depth === 1 && items.length > 0) continue;
    let excerpt = '';
    for (let j = i + 1; j < lines.length && j < i + 6; j++) {
      const l = lines[j].trim();
      if (!l || l.startsWith('#') || l.startsWith('---')) continue;
      excerpt = clean(l).slice(0, 170);
      break;
    }
    items.push({ page, title, url: `${BASE}${route}#${slug}`, excerpt });
  }
  return items;
}

const videos: Item[] = [
  { page: 'Watch - Videos', title: 'Fireship - Did AI just crack the 49 year old math that secures the internet?', url: `${BASE}/guide/#watch---videos-on-the-december-2026-rsa-scare-annotated`, excerpt: 'Retelling of how the December 2026 RSA rumour spread. What Anthropic was sitting on. YouTube, 2 Dec 2026.' },
  { page: 'Watch - Videos', title: 'Quantum Computers vs RSA 2048 - Who Actually Wins?', url: `${BASE}/guide/#watch---videos-on-the-december-2026-rsa-scare-annotated`, excerpt: 'Three meanings of AI broke encryption, Shor algorithm, hardware limits, ML-KEM and ML-DSA.' },
  { page: 'Watch - Videos', title: 'Did AI Just Crack RSA-2048? Factoring records RSA-250 RSA-260 RSA-896', url: `${BASE}/guide/#watch---videos-on-the-december-2026-rsa-scare-annotated`, excerpt: 'Factoring records explained, why RSA-2048 is tens of billions of times harder.' },
  { page: 'Watch - Videos', title: 'NSA Encryption Warning - What the AI Labs Found Explained', url: `${BASE}/guide/#watch---videos-on-the-december-2026-rsa-scare-annotated`, excerpt: 'Plain-language walkthrough of the NSA/CISA and Anthropic/OpenAI statements.' },
  { page: 'Watch - Videos', title: 'Anastasia Marchenkova - Quantum Computing One Weird Trick to Break RSA', url: `${BASE}/guide/#watch---videos-on-the-december-2026-rsa-scare-annotated`, excerpt: 'Foundations: Shor algorithm, logical vs physical qubits, mitigation. Background explainer.' },
];

export async function GET() {
  const items: Item[] = [
    ...indexFile('Home', '/', './index.mdx', 'Post-Quantum Cryptography - home'),
    ...indexFile('Industry Guide', '/guide/', './guide.mdx', 'Post-Quantum Cryptography - industry guide'),
    ...indexFile('Evidence Analysis', '/analysis/', '../../post-quantum-cryptography-analysis.md', 'Evidence analysis - has RSA been broken?'),
    ...indexFile('References', '/references/', './references.mdx', 'References - full bibliography [S1] to [S28]'),
    ...videos,
  ];
  return new Response(JSON.stringify(items), {
    headers: { 'content-type': 'application/json' },
  });
}
